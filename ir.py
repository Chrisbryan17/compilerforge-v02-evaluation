"""Pure typed BitVec IR with multi-root SSA DAG cost. All nodes have same declared width."""
import random
from collections import Counter
from functools import lru_cache
V=lambda i:('v',i)
C=lambda n:('c',n)
B=lambda op,a,b:(op,a,b)
S=lambda c,a,b:('sel',c,a,b)
N=lambda a:('not',a)
OPS=('add','mul','band','bor','bxor')
OP_COST={'add':1,'mul':4,'band':1,'bor':1,'bxor':1,'not':1,'sel':2}
RULES=[]
def add(name,left,right):RULES.append((name,left,right))
a,b,c='a','b','c'
for op in OPS:
    add(op+'Comm',B(op,a,b),B(op,b,a))
    add(op+'AssocL',B(op,a,B(op,b,c)),B(op,B(op,a,b),c))
    add(op+'AssocR',B(op,B(op,a,b),c),B(op,a,B(op,b,c)))
for outer,inner in [('add','mul'),('bor','band'),('band','bor'),('bxor','band')]:
    for k,l in [(0,0),(0,1),(1,0),(1,1)]:
        left=[b,b];right=[c,c];left[k]=a;right[l]=a
        rhs=B(inner,a,B(outer,b,c))
        add(outer+inner+'Factor'+str(k)+str(l),B(outer,B(inner,*left),B(inner,*right)),rhs)
    add(outer+inner+'DistL',B(inner,a,B(outer,b,c)),B(outer,B(inner,a,b),B(inner,a,c)))
    add(outer+inner+'DistR',B(inner,B(outer,a,b),c),B(outer,B(inner,a,c),B(inner,b,c)))
for op in ('add','bor','bxor'):
    add(op+'Zero',B(op,a,C(0)),a)
add('mulOne',B('mul',a,C(1)),a)
for op in ('mul','band'):
    add(op+'Zero',B(op,a,C(0)),C(0))
for op in ('band','bor'):
    add(op+'Idem',B(op,a,a),a)
add('xorSelf',B('bxor',a,a),C(0))
add('xorCancel',B('bxor',B('bxor',a,b),b),a)
add('notNot',N(N(a)),a)
add('selectSame',S(a,b,b),b)
add('selectZero',S(C(0),a,b),b)
add('selectOne',S(C(1),a,b),a)
RULE_NAMES=[r[0] for r in RULES]

def match(p,e,m):
    if isinstance(p,str):
        if p in m:return m[p]==e
        m[p]=e;return True
    if len(p)!=len(e) or p[0]!=e[0]:return False
    if len(p)==2 and p[0] in ('v','c'):return p==e
    return all(match(x,y,m) for x,y in zip(p[1:],e[1:]))
def subst(p,m):
    if isinstance(p,str):return m[p]
    if len(p)==2 and p[0] in ('v','c'):return p
    return (p[0],*(subst(x,m) for x in p[1:]))
@lru_cache(maxsize=60000)
def local(e):
    if e[0] in ('v','c'):return ()
    out=[]
    for name,p,q in RULES:
        m={}
        if match(p,e,m):
            n=subst(q,m)
            if n!=e:out.append((name,n))
    return tuple(out)
@lru_cache(maxsize=35000)
def expr_actions(e):
    out=[((),r,n) for r,n in local(e)]
    if e[0] not in ('v','c'):
        for i,x in enumerate(e[1:],1):
            for path,r,n in expr_actions(x):
                out.append(((i,)+path,r,e[:i]+(n,)+e[i+1:]))
    return tuple(out)
@lru_cache(maxsize=35000)
def actions(prog):
    out=[]
    for i,e in enumerate(prog):
        for path,r,n in expr_actions(e):
            out.append((i,path,r,prog[:i]+(n,)+prog[i+1:]))
    return tuple(out)
@lru_cache(maxsize=35000)
def nodes(prog):
    seen=set()
    def visit(e):
        if e[0] in ('v','c') or e in seen:return
        seen.add(e)
        for x in e[1:]:visit(x)
    for e in prog:visit(e)
    return frozenset(seen)
@lru_cache(maxsize=35000)
def cost(prog):return sum(OP_COST[e[0]] for e in nodes(prog))
@lru_cache(maxsize=80000)
def rawsize(e):return 0 if e[0] in ('c','v') else 1+sum(rawsize(x) for x in e[1:])
def progsz(prog):return sum(rawsize(e) for e in prog)
@lru_cache(maxsize=60000)
def canon(e):
    if e[0] in ('v','c'):return e
    if e[0] in OPS:
        op=e[0];items=[]
        def flatten(x):
            if x[0]==op:
                for y in x[1:]:flatten(y)
            else:items.append(canon(x))
        flatten(e)
        return (op,*sorted(items,key=repr))
    return (e[0],*(canon(x) for x in e[1:]))
@lru_cache(maxsize=30000)
def shape(prog):
    ns=nodes(prog);direct=0;ac=Counter();simp=0
    for e in ns:
        ac[canon(e)]+=1
        if e[0] in OPS:
            if e[1]==e[2]:simp+=1
            if any(x[0]=='c' and x[1] in (0,1) for x in e[1:]):simp+=1
            if e[1][0]==e[2][0] and e[1][0] in OPS and set(e[1][1:])&set(e[2][1:]):direct+=1
        elif e[0]=='sel' and e[2]==e[3]:simp+=1
    return (direct,simp,sum(n-1 for n in ac.values()),progsz(prog)-len(ns),len(ns))
def generate(seed,n,families=(0,1,2,3)):
    rng=random.Random(seed);out=[]
    for k in range(n):
        family=families[k%len(families)]
        vs=[V(i) for i in range(4)]
        rng.shuffle(vs);a,b,c,d=vs
        if family==0:op,inn='add','mul'
        elif family==1:op,inn='bor','band'
        elif family==2:op,inn='bxor','band'
        else:op,inn='band','bor'
        def comm(o,x,y):return B(o,x,y) if rng.randrange(2) else B(o,y,x)
        def term(f,x):return comm(inn,f,x)
        # 3 outputs with latent shared factor and different commutation/bracketing.
        t0=term(a,b);t1=term(a,c);t2=term(a,d);t3=term(c,d)
        p=comm(op,t0,comm(op,t1,t2))
        q=comm(op,comm(op,t0,t1),t3)
        r=comm(op,t0,comm(op,t1,t3))
        # independent variation: select, cancelling term, neutral arithmetic, bitwise wrappers.
        if rng.random()<.7:p=S(d,p,p) if rng.randrange(2) else comm('add',p,C(0))
        if rng.random()<.65:q=B('bxor',B('bxor',q,a),a)
        if rng.random()<.6:r=N(N(r))
        if rng.random()<.4:p=comm('add',p,term(b,C(rng.randint(2,15))))
        if rng.random()<.4:q=comm('bor',q,C(rng.randint(2,15)))
        out.append((p,q,r))
    return out

def iter_expr_actions(e):
    for r,n in local(e):yield (),r,n
    if e[0] not in ('v','c'):
        for i,x in enumerate(e[1:],1):
            for path,r,n in iter_expr_actions(x):
                yield (i,)+path,r,e[:i]+(n,)+e[i+1:]
def iter_actions(prog):
    for i,e in enumerate(prog):
        for path,r,n in iter_expr_actions(e):
            yield i,path,r,prog[:i]+(n,)+prog[i+1:]
def unique_bank(seed,n,families,exclude=()):
    seen=set(exclude);out=[];counter=0
    while len(out)<n:
        for p in generate(seed+counter*1000003,n,families):
            if p not in seen:seen.add(p);out.append(p)
            if len(out)==n:break
        counter+=1
    return out
