import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
from ir import *
from progress import extra
EXPANSIONS=16;EDGES=240
D=18+len(RULES)
def features(p,depth,r,initial,best,delta):
    direct,simp,ac,share,n=shape(p)
    f=np.zeros(D)
    f[:12]=[(initial-cost(p))/6,(best-cost(p))/6,direct/3,simp/3,ac/2,share/6,-n/10,-depth/6,delta/4,(direct+simp)*(initial-cost(p))/30,ac*share/12,-progsz(p)/30]
    if r:f[12+RULE_NAMES.index(r)]=1
    f[-6:]=extra(p)
    return f
def search(start,w=None,mode='cost',expansions=EXPANSIONS,edges_cap=EDGES):
    initial=cost(start);best=start;besttrace=[];sizecap=progsz(start)+8
    frontier={start:([],None,0,features(start,0,None,initial,initial,0))};seen=set();edges=0
    for t in range(expansions):
        if not frontier or edges>=edges_cap:break
        states=list(frontier)
        if mode=='cost':idx=min(range(len(states)),key=lambda i:(cost(states[i]),len(frontier[states[i]][0]),repr(states[i])))
        elif mode=='heuristic':idx=min(range(len(states)),key=lambda i:(cost(states[i])-2*shape(states[i])[0]-shape(states[i])[1]-shape(states[i])[2],len(frontier[states[i]][0]),repr(states[i])))
        else:
            mat=np.stack([frontier[p][3] for p in states])
            idx=int(np.argmax(mat@w))
        p=states[idx];tr,_,_,_=frontier.pop(p);seen.add(p)
        for act in iter_actions(p):
            if edges>=edges_cap:break
            edges+=1
            _,_,r,n=act
            if n in seen or n in frontier or progsz(n)>sizecap:continue
            nt=tr+[act]
            if cost(n)<cost(best):best=n;besttrace=nt
            frontier[n]=(nt,r,cost(p)-cost(n),features(n,len(nt),r,initial,initial,cost(p)-cost(n)))
    return cost(best),besttrace,len(seen),edges
def grid():
    # interpretable deterministic comparator; tuning on fixed dev only.
    import itertools
    for direct,simp,ac,share in itertools.product([0,1],[0,1],[0,1],[0,.5]):
        w=np.zeros(D);w[:12]=[4,0,direct,simp,ac,share,.25,.25,0,0,0,0]
        yield w
def make_banks():
    train=unique_bank(12100,96,(0,1,2))
    dev=unique_bank(12101,48,(0,1,2),train)
    return train,dev
def score(bank,w):return float(np.mean([search(p,w,'policy')[0] for p in bank]))
