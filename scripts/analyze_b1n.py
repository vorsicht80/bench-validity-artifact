#!/usr/bin/env python3.11
import json,sys,numpy as np,collections
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])
H='/path/to/bv0/'; K=['K1_sum','K2_sort','K4_string','K5_memcpy']; DES=['SEQ_1proc','SEQ_nproc','INT1r','INT1r_1proc']; CON=['unpinned','samenode','onecore','crossnode']
rng2=np.random.default_rng(5)
rows=[json.loads(l) for l in open(H+'b1n_excl/raw.jsonl')]; bad=[r for r in rows if not r['ok']]
print(f'rows {len(rows)} invalid {len(bad)} rounds {len({r["round"] for r in rows})} host {rows[0]["host"]} load1 {min(float(r["load"][0]) for r in rows):.0f}-{max(float(r["load"][0]) for r in rows):.0f}')
rows=[r for r in rows if r['ok']]; g=collections.defaultdict(list)
for r in rows: g[(r['design'],r['cond'],r['kernel'])].append(r)
rej={}; 
for key,l in g.items():
    l.sort(key=lambda r:r['round']); XA=np.array([r['A'] for r in l]); XB=np.array([r['B'] for r in l]); rd=[r['round'] for r in l]
    rej[key]={'mwu':dict(zip(rd,mwu_rej(XA,XB)[0].astype(float))),'pair':dict(zip(rd,wil_rej(XA,XB)[0].astype(float))) if key[0].startswith('INT1r') else None}
def perround(des,con,t):
    by=collections.defaultdict(list)
    for k in K:
        for rd,x in rej[(des,con,k)][t].items(): by[rd].append(x)
    return {rd:np.mean(v) for rd,v in by.items()}
def ci(a,b,n=5000):
    rds=sorted(set(a)&set(b)); x=np.array([a[r]-b[r] for r in rds]); bs=[x[rng2.integers(0,len(x),len(x))].mean() for _ in range(n)]
    return x.mean()*100,np.percentile(bs,2.5)*100,np.percentile(bs,97.5)*100
P={}
print('== pooled A/A FPR (%) per design and condition (MWU; paired Wilcoxon for INT1r*); per-round bootstrap CI')
for des in DES:
    for con in CON:
        for t in (['mwu','pair'] if des.startswith('INT1r') else ['mwu']):
            pr=perround(des,con,t); v=np.array(list(pr.values())); rds=np.array(list(pr.keys()))
            bs=[v[rng2.integers(0,len(v),len(v))].mean() for _ in range(3000)]; P[(des,con,t)]=pr
            print(f'  {des:12s} {con:9s} {t:4s} {v.mean()*100:5.1f} [{np.percentile(bs,2.5)*100:5.1f},{np.percentile(bs,97.5)*100:5.1f}] | '+' '.join(f"{k[:2]}:{np.mean(list(rej[(des,con,k)][t].values()))*100:.0f}" for k in K))
print('== differences vs samenode / unpinned (MWU, points, round-paired 95% CI)')
for des in DES:
    for a,b in (('unpinned','samenode'),('onecore','samenode'),('crossnode','samenode')):
        m,lo,hi=ci(P[(des,a,'mwu')],P[(des,b,'mwu')]); print(f'  {des:12s} {a:9s} - {b:9s} {m:+6.1f} [{lo:+6.1f},{hi:+6.1f}]')
print('== readings')
f=lambda d,c,t='mwu': np.mean(list(P[(d,c,t)].values()))*100
print(f' N1 SEQ_1proc unpinned {f("SEQ_1proc","unpinned"):.1f}, samenode {f("SEQ_1proc","samenode"):.1f}, onecore {f("SEQ_1proc","onecore"):.1f}; both >=10 pts lower than unpinned: {f("SEQ_1proc","unpinned")-f("SEQ_1proc","samenode")>=10 and f("SEQ_1proc","unpinned")-f("SEQ_1proc","onecore")>=10}')
print(f' N2 INT1r_1proc samenode {f("INT1r_1proc","samenode"):.1f} onecore {f("INT1r_1proc","onecore"):.1f} (both <=8: {f("INT1r_1proc","samenode")<=8 and f("INT1r_1proc","onecore")<=8})')
print(' N3 crossnode - samenode per design: '+' '.join(f'{d}:{f(d,"crossnode")-f(d,"samenode"):+.1f}' for d in DES)+f' -> any >=10: {any(f(d,"crossnode")-f(d,"samenode")>=10 for d in DES)}')
print(' N4 unpinned vs B1i excl (40.6/5.6/4.4/22.5): '+' '.join(f'{d}:{f(d,"unpinned"):.1f}' for d in DES))
