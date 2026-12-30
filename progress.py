"""Novelty/reuse progress features based on shared infrastructure analogy.
Exact syntactic AC signatures and local patterns only; no future edge expansion."""
from ir import *
@lru_cache(maxsize=30000)
def extra(prog):
    ns=nodes(prog);groups={};ready=0;factor=0;zero=0;outergap=0;rootreuse=0
    for e in ns:
        groups.setdefault(canon(e),[]).append(e)
        tag=e[0]
        if tag in OPS:
            x,y=e[1:]
            if (tag,y,x) in ns and x!=y:ready+=OP_COST[tag]
            if x[0]==tag and (tag,x[1],(tag,x[2],y)) in ns:ready+=OP_COST[tag]
            if y[0]==tag and (tag,(tag,x,y[1]),y[2]) in ns:ready+=OP_COST[tag]
            if (tag,x[0]) in [('add','mul'),('bor','band'),('band','bor'),('bxor','band')] and x[0]==y[0] and set(x[1:])&set(y[1:]):factor+=OP_COST[x[0]]
            if y==C(0) and tag in ('add','bor','bxor','mul','band'):zero+=OP_COST[tag]
            if tag=='mul' and y==C(1):zero+=4
            if x==y and tag in ('band','bor','bxor'):zero+=1
            if tag in ('add','bor','band','bxor'):
                leaves=[]
                def gather(t):
                    if t[0]==tag:
                        gather(t[1]);gather(t[2])
                    else:leaves.append(t)
                gather(e)
                inner={'add':'mul','bor':'band','band':'bor','bxor':'band'}[tag]
                counts=Counter(k for t in leaves if t[0]==inner for k in set(t[1:]))
                outergap+=sum(v-1 for v in counts.values() if v>1)*OP_COST[inner]
        if tag=='sel' and e[2]==e[3]:zero+=2
        if tag=='not' and e[1][0]=='not':zero+=2
    potential=sum((len(g)-1)*OP_COST[g[0][0]] for g in groups.values() if len(g)>1)
    for p in prog:
        rootreuse+=sum(p==e for e in prog)-1
    return (ready/4,factor/4,zero/4,outergap/8,potential/4,rootreuse/4)
