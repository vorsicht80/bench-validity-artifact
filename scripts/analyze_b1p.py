#!/usr/bin/env python3.11
import json,sys,numpy as np,collections
from scipy import stats as sst
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])
H='/path/to/bv0/'; r2=np.random.default_rng(13); DES=['SEQ_1proc','SEQ_1proc_fix','SEQ_nproc','SEQ_nproc_fix','INT1r']; K=['K1_sum','K2_sort','K4_string','K5_memcpy']
for reg in ('shared','excl'):
    rows=[json.loads(l) for l in open(f'{H}b1p_{reg}/raw.jsonl')]; bad=sum(not r['ok'] for r in rows); rows=[r for r in rows if r['ok']]
    print(f'== {reg}: rows {len(rows)+bad} invalid {bad} host {rows[0]["host"]} load1 {min(float(r["load"][0]) for r in rows):.0f}-{max(float(r["load"][0]) for r in rows):.0f}')
    rej={}; meta={}
    for d in DES:
        g=collections.defaultdict(list)
        for r in rows:
            if r['design']==d: g[r['kernel']].append(r)
        for k,l in g.items():
            l.sort(key=lambda r:r['round']); XA=np.array([r['A'] for r in l]); XB=np.array([r['B'] for r in l]); v=mwu_rej(XA,XB)[0].astype(float)
            for r,x in zip(l,v): rej[(d,r['round'],k)]=x
            if d=='SEQ_1proc':
                for r,x in zip(l,v): meta[(r['round'],k)]=(r['IA'][0],r['IB'][0],np.mean(r['B'])/np.mean(r['A'])-1,x)
    rds=sorted({r['round'] for r in rows})
    def pr(d): return np.array([np.mean([rej[(d,rd,k)] for k in K]) for rd in rds])
    P={d:pr(d) for d in DES}
    for d in DES: print(f'  {d:14s} FPR {P[d].mean()*100:5.1f}%  per kernel '+' '.join(f"{k[:2]}:{np.mean([rej[(d,rd,k)] for rd in rds])*100:.0f}" for k in K))
    def ci(x,n=5000):
        b=[x[r2.integers(0,len(x),len(x))].mean() for _ in range(n)]; return x.mean()*100,np.percentile(b,2.5)*100,np.percentile(b,97.5)*100
    for name,a,b in (('calibration effect (1proc - 1proc_fix)','SEQ_1proc','SEQ_1proc_fix'),('process effect, calibrated (1proc - nproc)','SEQ_1proc','SEQ_nproc'),('process effect, fixed (1proc_fix - nproc_fix)','SEQ_1proc_fix','SEQ_nproc_fix'),('calibration effect (nproc - nproc_fix)','SEQ_nproc','SEQ_nproc_fix'),('order effect, calibrated (nproc - INT1r)','SEQ_nproc','INT1r')):
        m,lo,hi=ci(P[a]-P[b]); print(f'  {name:48s} {m:+6.1f} [{lo:+6.1f},{hi:+6.1f}]')
    eq=[(v[3]) for v in meta.values() if v[0]==v[1]]; ne=[(v[3]) for v in meta.values() if v[0]!=v[1]]
    print(f'  mechanism: SEQ_1proc comparisons with equal counts {len(eq)} reject {np.mean(eq)*100 if eq else float("nan"):.1f}%; with different counts {len(ne)} reject {np.mean(ne)*100:.1f}%')
    x=np.array([np.log(v[1]/v[0]) for v in meta.values()]); y=np.array([v[2] for v in meta.values()])
    if x.std()>0: rho,p=sst.spearmanr(x,y); print(f'  Spearman log(iterB/iterA) vs rel. diff: {rho:+.2f} (p={p:.3g}), n={len(x)}')
    for k in K:
        xs=np.array([np.log(v[1]/v[0]) for (rd,kk),v in meta.items() if kk==k]); ys=np.array([v[2] for (rd,kk),v in meta.items() if kk==k])
        if xs.std()>0: rho,p=sst.spearmanr(xs,ys); print(f'    {k}: rho {rho:+.2f} p={p:.3g}; share of different counts {np.mean(xs!=0)*100:.0f}%')
        else: print(f'    {k}: counts always equal')
