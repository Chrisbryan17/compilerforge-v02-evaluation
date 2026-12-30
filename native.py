"""Independent GCC classical optimizer comparison and native parity harness.
No optimizer module imported. Same C backend and cost proxy for all modes."""
import ctypes as ct, subprocess, time, re
from pathlib import Path
import numpy as np
from verify import compile_registers,run
def emit(programs,widths):
    lines=['#include <stdint.h>','#include <stddef.h>']
    for n,(p,w) in enumerate(zip(programs,widths)):
        code,roots=compile_registers(p,w);mask=(1<<w)-1
        lines.append(f'__attribute__((noinline)) void kernel{n}(const uint32_t *in, uint32_t *out) {{')
        for i,(op,*args) in enumerate(code):
            if op=='input':v=f'in[{args[0]}]&{mask}u'
            elif op=='literal':v=f'{args[0]&mask}u'
            elif op=='not':v=f'~r{args[0]}'
            elif op=='sel':v=f'r{args[0]} ? r{args[1]} : r{args[2]}'
            else:v=f'r{args[0]} '+{'add':'+','mul':'*','band':'&','bor':'|','bxor':'^'}[op]+f' r{args[1]}'
            lines.append(f' uint32_t r{i}=({v})&{mask}u;')
        for i,j in enumerate(roots):lines.append(f' out[{i}]=r{j};')
        lines.append('}')
    lines.append('typedef void (*kernel_fn)(const uint32_t*,uint32_t*);')
    lines.append('static kernel_fn kernels[]={'+','.join(f'kernel{i}' for i in range(len(programs)))+'};')
    lines.append('void eval_batch(size_t k, size_t n, const uint32_t *in, uint32_t *out){for(size_t i=0;i<n;i++)kernels[k](in+4*i,out+3*i);}')
    return '\n'.join(lines)+'\n'
def compile_native(folder,name,programs,widths,opt="-O2"):
    folder=Path(folder);folder.mkdir(exist_ok=True,parents=True)
    c=folder/(name+'.c');o=folder/(name+'.o');so=folder/(name+'.so')
    c.write_text(emit(programs,widths));start=time.perf_counter()
    flags=['gcc','-std=c11',opt,'-fPIC','-fno-asynchronous-unwind-tables','-fno-stack-protector']
    subprocess.run(flags+['-c',str(c),'-o',str(o)],check=True)
    secs=time.perf_counter()-start
    subprocess.run(['gcc','-shared',str(o),'-o',str(so)],check=True)
    sizes={}
    for line in subprocess.check_output(['nm','-S','--defined-only',str(o)],text=True).splitlines():
        m=re.match(r'^\S+\s+(\S+)\s+T\s+kernel(\d+)$',line)
        if m:sizes[int(m[2])]=int(m[1],16)
    assert len(sizes)==len(programs)
    dis=subprocess.check_output(['objdump','-d',str(o)],text=True)
    (folder/(name+'.asm')).write_text(dis)
    lib=ct.CDLL(str(so.resolve()));fn=lib.eval_batch;fn.argtypes=[ct.c_size_t,ct.c_size_t,ct.c_void_p,ct.c_void_p];fn.restype=None
    def execute(k,inputs):
        x=np.ascontiguousarray(inputs,dtype=np.uint32);out=np.zeros((len(x),3),dtype=np.uint32)
        fn(k,len(x),x.ctypes.data,out.ctypes.data);return out
    return {'compile_seconds':secs,'code_bytes':[sizes[i] for i in range(len(programs))],'run':execute}
