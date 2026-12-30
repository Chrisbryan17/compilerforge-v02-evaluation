"""Reproduce paired bootstrap code-byte intervals from frozen GCC receipts."""
import numpy as np,json
r=json.load(open('native-results.json'))['native']
v={k:np.minimum(x['code_bytes_O2'],x['code_bytes_Os']) for k,x in r.items()}
result={}
for p in ('seed91','seed92'):
    for b in ('original','grid2'):
        d=v[b]-v[p];rng=np.random.default_rng(84401)
        boot=d[rng.integers(0,len(d),(5000,len(d)))].mean(1)
        result[p+' vs '+b]={'mean_byte_gain':float(d.mean()),'CI95':[float(x) for x in np.quantile(boot,[.025,.975])]}
print(json.dumps(result,indent=2))
