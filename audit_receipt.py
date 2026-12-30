"""Independent persisted-result audit: no optimizer, search or trainer imports."""
from pathlib import Path
import hashlib,json,ctypes as ct
import numpy as np
from verify import run,cost,tupleize
root=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
f=json.loads((root/'freeze.json').read_text())
for p,h in f['files'].items():assert sha(p)==h,p
r=json.loads((root/'blind-results.json').read_text());native=json.loads((root/'native-results.json').read_text())
funcs={}
for label in ('original',f['baseline'],'seed91','seed92'):
    for opt in ('-O2','-Os'):
        lib=ct.CDLL(str(root/'native-output'/(label+opt+'.so')))
        fn=lib.eval_batch;fn.argtypes=[ct.c_size_t,ct.c_size_t,ct.c_void_p,ct.c_void_p];fn.restype=None
        funcs[label,opt]=(lib,fn)
seen=set();traces=steps=checks=mutants=0;native_checks=0;means={};idx=0
rng=np.random.default_rng(654321)
for bank,data in r.items():
    assert len(data['rows'])==96
    totals={}
    for row in data['rows']:
        start=row['input'];w=row['width']
        assert hashlib.sha256(repr(tupleize(start)).encode()).hexdigest()==row['id']
        assert row['id'] not in seen;seen.add(row['id'])
        assert cost(start,w)==row['initial']
        x=rng.integers(0,2**w,(64,4),dtype=np.uint32);expected=run(start,w,x)
        for label,runrow in row['runs'].items():
            traces+=1;assert runrow['expanded']<=16 and runrow['edges']<=240 and len(runrow['trace'])<=runrow['expanded']
            p=start
            for i,path,rul,n in runrow['trace']:
                assert 0<=i<3 and p[:i]==n[:i] and p[i+1:]==n[i+1:]
                a,b=p[i],n[i]
                for j in path:
                    assert a[0]==b[0] and a[:j]==b[:j] and a[j+1:]==b[j+1:]
                    a,b=a[j],b[j]
                assert np.array_equal(run(n,w,x),expected);checks+=len(x);steps+=1;p=n
            assert cost(p,w)==runrow['cost']<=row['initial']
            assert np.array_equal(run(p,w,x),expected)
            mut=[['bxor',p[0],['c',1]],*p[1:]]
            assert not np.array_equal(run(mut,w,x),expected);mutants+=1
            totals.setdefault(label,[]).append(runrow['cost'])
        for _,fn in funcs.values():
            out=np.zeros((len(x),3),np.uint32);fn(idx,len(x),x.ctypes.data,out.ctypes.data)
            assert np.array_equal(out,expected);native_checks+=len(x)
        idx+=1
    means[bank]={l:float(np.mean(v)) for l,v in totals.items()}
    for l,v in means[bank].items():assert v==data['summary'][l]['mean_cost']
print(json.dumps({'frozen_hashes':len(f['files']),'unique_blind_workloads':len(seen),'traces':traces,'steps':steps,
                  'independent_intermediate_vm_input_checks':checks,'mutants_rejected':mutants,
                  'independent_fresh_native_input_checks':native_checks,'means':means,
                  'freeze_sha256':sha('freeze.json'),'blind_sha256':sha('blind-results.json'),
                  'native_results_sha256':sha('native-results.json'),'Lean_cert_sha256':sha('BlindCertificates.lean')},indent=2))
