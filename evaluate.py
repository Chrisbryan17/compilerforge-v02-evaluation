"""Run only after frozen manifest exists. Preserve exact disjoint blind inputs."""
import hashlib,json,time,sys,subprocess,platform
from pathlib import Path
import numpy as np
from search_v2 import *
from verify import run,cost as independent_cost
from certificates import cert
from native import compile_native
root=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def fp(p):return hashlib.sha256(repr(p).encode()).hexdigest()
def main():
    f=json.loads((root/'freeze.json').read_text())
    for p,h in f['files'].items():assert digest(p)==h,p
    train,dev=make_banks()
    known=train+dev;seen=set(known)
    weights={'grid':np.pad(np.load('baseline.npy'),(0,6)),'grid2':np.load('baseline2.npy'),
             'seed91':np.load(f['checkpoint_names'][0]),'seed92':np.load(f['checkpoint_names'][1])}
    modes=['cost','heuristic','grid','grid2','seed91','seed92']
    allresults={};lean=(root/'Semantics.lean').read_text()+'\n';nativeprograms={l:[] for l in ['original',*modes]};widths=[]
    rng=np.random.default_rng(88411)
    for bank,key in [('heldout','heldout'),('shifted','shifted')]:
        seed,n,families=f[key];starts=unique_bank(seed,n,tuple(families),seen)
        assert not set(starts)&seen and len(set(starts))==len(starts);seen.update(starts)
        rows=[]
        for i,p in enumerate(starts):
            width=8 if i%2==0 else 16;widths.append(width);nativeprograms['original'].append(p)
            row={'id':fp(p),'width':width,'input':p,'initial':cost(p),'runs':{}}
            x=rng.integers(0,2**width,(128,4),dtype=np.uint32);expected=run(p,width,x)
            for label in modes:
                t=time.perf_counter()
                c,tr,ex,ed=search(p,weights.get(label),label if label in ('cost','heuristic') else 'policy')
                seconds=time.perf_counter()-t
                end=tr[-1][3] if tr else p
                assert independent_cost(end,width)==c<=cost(p) and ex<=EXPANSIONS and ed<=EDGES
                assert np.array_equal(run(end,width,x),expected)
                nativeprograms[label].append(end)
                row['runs'][label]={'cost':c,'trace':tr,'expanded':ex,'edges':ed,'search_seconds':seconds}
                lean+=f'\n-- {bank}:{i}:{label}\n'+cert(p,tr)+'\n'
            rows.append(row)
            if i%12==0:print(bank,i,[row['runs'][l]['cost'] for l in modes],flush=True)
        summary={}
        for label in modes:
            vals=np.array([r['runs'][label]['cost'] for r in rows])
            base=np.array([r['runs'][f['baseline']]['cost'] for r in rows]);gap=base-vals
            br=np.random.default_rng(9191);boot=gap[br.integers(0,len(gap),(5000,len(gap)))].mean(1)
            summary[label]={'mean_cost':float(vals.mean()),'gain_vs_baseline':float(gap.mean()),
                            'CI95':[float(v) for v in np.quantile(boot,[.025,.975])],
                            'win_tie_loss':[int(sum(gap>0)),int(sum(gap==0)),int(sum(gap<0))],
                            'expanded':sum(r['runs'][label]['expanded'] for r in rows),
                            'edges':sum(r['runs'][label]['edges'] for r in rows),
                            'search_seconds':sum(r['runs'][label]['search_seconds'] for r in rows)}
        allresults[bank]={'rows':rows,'summary':summary};print(bank,summary,flush=True)
    (root/'BlindCertificates.lean').write_text(lean)
    (root/'blind-results.json').write_text(json.dumps(allresults))
    # Same C codegen, GCC passes, architecture and ABI; established classical compiler has original DAGs.
    # Native compare original and both frozen policies under GCC -O2 and -Os.
    native_modes=['original',f['baseline'],'seed91','seed92']
    compiled={}
    for label in native_modes:
        for opt in ('-O2','-Os'):
            c=compile_native(root/'native-output',label+opt,nativeprograms[label],widths,opt)
            compiled[label,opt]=c
    native_report={};checks=0;exhaustive=0;mutations=0
    for k,p in enumerate(nativeprograms['original']):
        w=widths[k]
        x=rng.integers(0,2**w,(256,4),dtype=np.uint32);expected=run(p,w,x)
        for label in native_modes:
            for opt in ('-O2','-Os'):
                assert np.array_equal(compiled[label,opt]['run'](k,x),expected);checks+=len(x)
        mutant=(('bxor',p[0],('c',1)),*p[1:]);assert not np.array_equal(run(mutant,w,x),expected);mutations+=1
        if w==8 and k in (0,2,96,98):
            # Exhaust all 65536 combinations of inputs 0,1 with independent fixed remaining inputs.
            idx=np.arange(65536,dtype=np.uint32);x=np.stack([idx>>8,idx&255,np.full_like(idx,13),np.full_like(idx,91)],1)
            expected=run(p,w,x)
            for label in native_modes:
                for opt in ('-O2','-Os'):
                    assert np.array_equal(compiled[label,opt]['run'](k,x),expected);exhaustive+=len(x)
    for label in native_modes:
        sizes=np.minimum(compiled[label,'-O2']['code_bytes'],compiled[label,'-Os']['code_bytes'])
        orig=np.minimum(compiled['original','-O2']['code_bytes'],compiled['original','-Os']['code_bytes'])
        det=np.minimum(compiled[f['baseline'],'-O2']['code_bytes'],compiled[f['baseline'],'-Os']['code_bytes'])
        native_report[label]={'gcc_O2_mean_bytes':float(np.mean(compiled[label,'-O2']['code_bytes'])),
            'gcc_Os_mean_bytes':float(np.mean(compiled[label,'-Os']['code_bytes'])),
            'best_flag_mean_bytes':float(np.mean(sizes)),'byte_win_tie_loss_vs_original_best_flag':[int(sum(sizes<orig)),int(sum(sizes==orig)),int(sum(sizes>orig))],
            'byte_win_tie_loss_vs_deterministic_prepass':[int(sum(sizes<det)),int(sum(sizes==det)),int(sum(sizes>det))],
            'compile_seconds_O2':compiled[label,'-O2']['compile_seconds'],'compile_seconds_Os':compiled[label,'-Os']['compile_seconds'],
            'code_bytes_O2':compiled[label,'-O2']['code_bytes'],'code_bytes_Os':compiled[label,'-Os']['code_bytes']}
    r={'gcc_version':subprocess.check_output(['gcc','--version'],text=True).splitlines()[0],'architecture':platform.machine(),'native':native_report,'random_native_input_comparisons':checks,'exhaustive_native_input_comparisons':exhaustive,
       'negative_output_mutations_rejected':mutations,'native_sizes_are_code_bytes_not_latency':True}
    (root/'native-results.json').write_text(json.dumps(r,indent=2));print('native',[(k,v['best_flag_mean_bytes'],v['byte_win_tie_loss_vs_original_best_flag']) for k,v in native_report.items()],checks,exhaustive,flush=True)
if __name__=='__main__':main()
