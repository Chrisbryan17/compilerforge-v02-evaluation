"""Exact bounded-depth reachability oracle on small dataflow kernels.
Enumerates every legal rewrite trace of length <=2, deduplicating exact states.
Not a global optimum or a matched-budget comparator for main workload.
"""
from ir import *
def exact_depth2(start):
    best=cost(start);seen={start};front=[start];counts=[]
    for d in range(2):
        next=[]
        for p in front:
            for _,_,_,n in iter_actions(p):
                if n not in seen and progsz(n)<=progsz(start)+8:
                    seen.add(n);next.append(n);best=min(best,cost(n))
        counts.append(len(next));front=next
    return best,counts,len(seen)
if __name__=='__main__':
    import json
    cases=[]
    for a,b,c in [(V(0),V(1),V(2)),(V(1),V(2),V(3))]:
        for outer,inner in [('add','mul'),('bor','band'),('bxor','band'),('band','bor')]:
            e=B(outer,B(inner,a,b),B(inner,a,c));start=(e,e,V(3))
            optimum,counts,n=exact_depth2(start);cases.append({'input':start,'initial':cost(start),'optimal_cost_depth2':optimum,'layer_counts':counts,'unique_states':n})
    print(json.dumps(cases,indent=2))
