from make_lean import lean
def step(e,path,r):
    if not path:return f'(by apply Rewrite.{r})'
    j=path[0];p=step(e[j],path[1:],r);op=e[0]
    if op=='not':return f'(Rewrite.notC {p})'
    if op=='sel':
        if j==1:return f'(Rewrite.selC {lean(e[2])} {lean(e[3])} {p})'
        if j==2:return f'(Rewrite.selT {lean(e[1])} {lean(e[3])} {p})'
        return f'(Rewrite.selF {lean(e[1])} {lean(e[2])} {p})'
    return f'(Rewrite.{op}{"L" if j==1 else "R"} {lean(e[3-j])} {p})'
def cert(start,trace):
    ps=[[] for _ in start];p=start
    for i,path,r,n in trace:
        ps[i].append(step(p[i],path,r));p=n
    ts=[]
    for i in range(len(start)):
        term=f'(Trace.refl {lean(p[i])})'
        for q in reversed(ps[i]):term=f'(Trace.step {q} {term})'
        ts.append(term)
    out='ProgramTrace.nil'
    for t in reversed(ts):out=f'(ProgramTrace.cons {t} {out})'
    l='['+', '.join(map(lean,start))+']';r='['+', '.join(map(lean,p))+']'
    return f'example : ProgramTrace {l} {r} := {out}'
