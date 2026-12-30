"""Final dev selection/freeze. Never accesses blind workload generation."""
from search_v2 import *
from pathlib import Path
import hashlib,json,itertools
root=Path(__file__).resolve().parent
train,dev=make_banks()
base=np.pad(np.load('baseline.npy'),(0,6))
choices=[]
for a,b,c in itertools.product([0,.5,1],[0,.5],[0,.5]):
    w=base.copy();w[-6]=a;w[-5]=b;w[-4]=c
    choices.append((score(dev,w),a,b,c,w))
choices.sort(key=lambda x:x[:4])
np.save('baseline2.npy',choices[0][-1])
# Either independent round-1 checkpoint (padded) or round-2 checkpoint, chosen only by dev.
picked=[]
for s in (91,92):
    a=np.pad(np.load(f'policy-{s}.npy'),(0,6))
    b=np.load(f'policy2-{s+10}.npy')
    selected=min([a,b],key=lambda w:score(dev,w))
    name=f'frozen-{s}.npy';np.save(name,selected);picked.append(name)
summ={'cost':float(np.mean([search(p,mode="cost")[0] for p in dev])),
      'heuristic':float(np.mean([search(p,mode="heuristic")[0] for p in dev])),
      'grid':score(dev,base),'grid2':choices[0][0],
      'seed91':score(dev,np.load(picked[0])),'seed92':score(dev,np.load(picked[1]))}
print(summ,flush=True)
files=['Semantics.lean','ir.py','verify.py','native.py','certificates.py','make_lean.py','search.py','search_v2.py','progress.py','train.py','train_v2.py','freeze.py','evaluate.py','env.py','run_policy.py','oracle.py','test_env.py','audit_receipt.py','baseline.npy','baseline2.npy',*picked]
f={'gate':'both frozen policies must improve average abstract cost versus every deterministic comparator on both IID and shifted banks; GCC native comparison separately reports same-flag code-size proxy and compile/search time; all Lean/native parity must pass',
   'train':[12100,96,[0,1,2]],'dev':[12101,48,[0,1,2]],'heldout':[32101,96,[0,1,2]],'shifted':[32102,96,[3]],
   'budget':[EXPANSIONS,EDGES,8],'dev_scores':summ,'checkpoint_names':picked,
   'seed_selection_note':'independent seed families 91/101 and 92/102, dev-selected checkpoint only',
   'baseline':min(['cost','heuristic','grid','grid2'],key=lambda label:summ[label]),
   'files':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}}
assert not (root/'blind-results.json').exists()
(root/'freeze.json').write_text(json.dumps(f,indent=2)+'\n')
