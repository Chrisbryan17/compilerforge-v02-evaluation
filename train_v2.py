"""Bounded episodic deterministic policy CEM; no blind access."""
import json,time
from search_v2 import *
train,dev=make_banks()
t=time.time()
base=np.pad(np.load('baseline.npy'),(0,6))
base_score=score(dev,base)
print('round2 base',base_score,flush=True)
def go(seed):
    rng=np.random.default_rng(seed);mu=np.pad(np.load(f"policy-{seed-10}.npy"),(0,6))
    sig=np.array([.15,.06,.25,.25,.3,.15,.12,.1,.2,.2,.15,.1]+[.06]*len(RULES)+[.3,.3,.3,.2,.2,.1])
    best=(score(dev,mu),mu.copy())
    for epoch in range(6):
        b=[train[int(i)] for i in rng.choice(len(train),28,replace=False)]
        pop=[mu.copy(),base.copy()]+[mu+rng.normal(size=D)*sig for _ in range(4)]
        ranked=sorted([(score(b,w),i,w) for i,w in enumerate(pop)],key=lambda x:x[:2])
        elite=np.stack([r[2] for r in ranked[:3]])
        mu=.3*mu+.7*elite.mean(0);sig=np.maximum(.035,.8*sig+.2*elite.std(0))
        for w in (mu,ranked[0][2]):
            s=score(dev,w)
            if s<best[0]:best=(s,w.copy());np.save(f'policy2-{seed}.npy',w)
        print(seed,epoch,'train',ranked[0][0],'dev',best[0],'secs',round(time.time()-t,1),flush=True)
    np.save(f'policy2-{seed}.npy',best[1])
for seed in (101,102):go(seed)
