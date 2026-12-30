"""Second implementation: independent typed register compiler and vectorized executor."""
import numpy as np
def compile_registers(prog,width):
    if width not in (8,16):raise ValueError('width')
    code=[];memo={}
    def emit(e):
        if not isinstance(e,(tuple,list)) or not e:raise ValueError('expression')
        k=tupleize(e)
        if k in memo:return memo[k]
        tag=e[0]
        if tag in ('v','c'):
            if len(e)!=2 or type(e[1]) is not int or e[1]<0 or (tag=='v' and e[1]>=4):raise ValueError('leaf')
            instr=('input' if tag=='v' else 'literal',e[1])
        else:
            arity={'add':2,'mul':2,'band':2,'bor':2,'bxor':2,'not':1,'sel':3}.get(tag)
            if arity is None or len(e)!=arity+1:raise ValueError('opcode')
            instr=(tag,*(emit(t) for t in e[1:]))
        i=len(code);code.append(instr);memo[k]=i;return i
    roots=tuple(emit(e) for e in prog)
    if len(roots)!=3:raise ValueError('3 roots required')
    return code,roots
def tupleize(x):return tuple(tupleize(y) for y in x) if isinstance(x,(tuple,list)) else x
def run(prog,width,inputs):
    if inputs.dtype!=np.uint32 or inputs.ndim!=2 or inputs.shape[1]!=4 or np.any(inputs>=2**width):raise ValueError('typed input')
    code,roots=compile_registers(prog,width)
    mask=np.uint32((1<<width)-1);regs=[]
    for tag,*args in code:
        if tag=='input':v=inputs[:,args[0]]
        elif tag=='literal':v=np.full(len(inputs),args[0]&int(mask),dtype=np.uint32)
        else:
            a=regs[args[0]]
            if tag=='not':v=~a
            else:
                b=regs[args[1]]
                if tag=='add':v=a+b
                elif tag=='mul':v=a*b
                elif tag=='band':v=a&b
                elif tag=='bor':v=a|b
                elif tag=='bxor':v=a^b
                elif tag=='sel':v=np.where(a!=0,b,regs[args[2]])
                else:raise ValueError('opcode')
        regs.append(v&mask)
    return np.stack([regs[i] for i in roots],axis=1)
def cost(prog,width):
    code,_=compile_registers(prog,width)
    return sum({'input':0,'literal':0,'add':1,'mul':4,'band':1,'bor':1,'bxor':1,'not':1,'sel':2}[i[0]] for i in code)
