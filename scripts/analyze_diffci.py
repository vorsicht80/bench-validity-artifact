#!/usr/bin/env python3.11
# Round-paired cluster bootstrap CI for the step differences (A/A, effect 1.00), pooled over kernels.
import json,sys,numpy as np,collections
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])
H='/path/to/bv0/'
SETS=[a.split(':') for a in (sys.argv_orig if False else open(H+'diffci_sets.txt').read().split())]  # label:dir
rng2=np.random.default_rng(7)
def rej(rows,design,test):
    g=collections.defaultdict(list)
    for r in rows:
        if r['design']==design and abs(r['effect']-1.0)<1e-9 and r['ok']: g[r['kernel']].append(r)
    out={}
    for k,l in g.items():
        l.sort(key=lambda r:r['round']); XA=np.array([r['A'] for r in l]); XB=np.array([r['B'] for r in l])
        v=mwu_rej(XA,XB)[0] if test=='mwu' else wil_rej(XA,XB)[0]
        for r,x in zip(l,v): out[(r['round'],k)]=float(x)
    return out
def perround(d):
    by=collections.defaultdict(list)
    for (rd,k),x in d.items(): by[rd].append(x)
    return {rd:np.mean(v) for rd,v in by.items()}
def ci(a,b,n=5000):
    rds=sorted(set(a)&set(b)); x=np.array([a[r]-b[r] for r in rds]); bs=[x[rng2.integers(0,len(x),len(x))].mean() for _ in range(n)]
    return x.mean()*100,np.percentile(bs,2.5)*100,np.percentile(bs,97.5)*100,len(rds)
for label,dr in SETS:
    rows=[json.loads(l) for l in open(H+dr+'/raw.jsonl')]
    des={r['design'] for r in rows}
    C={}
    for d in sorted(des):
        C[(d,'mwu')]=perround(rej(rows,d,'mwu'))
        if d.startswith('INT1r'): C[(d,'pair')]=perround(rej(rows,d,'pair'))
    print(f'== {label} ({dr}) designs {sorted(des)}')
    def p(name,a,b):
        if a in C and b in C: m,lo,hi,n=ci(C[a],C[b]); print(f'  {name:42s} {m:+6.1f} pts [{lo:+6.1f}, {hi:+6.1f}]  rounds={n}')
    p('process (SEQ_1proc - SEQ_nproc), MWU',('SEQ_1proc','mwu'),('SEQ_nproc','mwu'))
    p('order   (SEQ_nproc - INT1r), MWU',('SEQ_nproc','mwu'),('INT1r','mwu'))
    p('pairing (INT1r paired - INT1r MWU)',('INT1r','pair'),('INT1r','mwu'))
    if ('INT1r_1proc','mwu') in C:
        p('process at INT1r (INT1r_1proc - INT1r), MWU',('INT1r_1proc','mwu'),('INT1r','mwu'))
        p('order at 1proc (SEQ_1proc - INT1r_1proc), MWU',('SEQ_1proc','mwu'),('INT1r_1proc','mwu'))
        a=C[('SEQ_1proc','mwu')];b=C[('SEQ_nproc','mwu')];c=C[('INT1r_1proc','mwu')];d=C[('INT1r','mwu')]
        rds=sorted(set(a)&set(b)&set(c)&set(d)); x=np.array([(a[r]-b[r])-(c[r]-d[r]) for r in rds]); bs=[x[rng2.integers(0,len(x),len(x))].mean() for _ in range(5000)]
        print(f'  {"interaction (proc effect seq - proc effect int)":42s} {x.mean()*100:+6.1f} pts [{np.percentile(bs,2.5)*100:+6.1f}, {np.percentile(bs,97.5)*100:+6.1f}]  rounds={len(rds)}')
        p('pairing at 1proc (INT1r_1proc paired - MWU)',('INT1r_1proc','pair'),('INT1r_1proc','mwu'))
