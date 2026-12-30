"""Bounded episodic deterministic policy CEM; no blind access."""
import json,time
from search import *
train,dev=make_banks()
t=time.time()
base=min(grid(),key=lambda w:score(dev,w))
np.save('baseline.npy',base)
base_score=score(dev,base)
print('initial',float(np.mean([cost(p) for p in dev])),'cost',float(np.mean([search(p)[0] for p in dev])),'heuristic',float(np.mean([search(p,mode='heuristic')[0] for p in dev])),'grid',base_score,'secs',time.time()-t,flush=True)
def go(seed):
    rng=np.random.default_rng(seed);mu=base.copy()
    sig=np.array([.15,.06,.25,.25,.3,.15,.12,.1,.2,.2,.15,.1]+[.10]*len(RULES))
    best=(base_score,base.copy())
    for epoch in range(10):
        b=[train[int(i)] for i in rng.choice(len(train),36,replace=False)]
        pop=[mu.copy(),base.copy()]+[mu+rng.normal(size=D)*sig for _ in range(8)]
        ranked=sorted([(score(b,w),i,w) for i,w in enumerate(pop)],key=lambda x:x[:2])
        elite=np.stack([r[2] for r in ranked[:3]])
        mu=.3*mu+.7*elite.mean(0);sig=np.maximum(.035,.8*sig+.2*elite.std(0))
        for w in (mu,ranked[0][2]):
            s=score(dev,w)
            if s<best[0]:best=(s,w.copy());np.save(f'policy-{seed}.npy',w)
        print(seed,epoch,'train',ranked[0][0],'dev',best[0],'secs',round(time.time()-t,1),flush=True)
    np.save(f'policy-{seed}.npy',best[1])
for seed in (91,92):go(seed)
