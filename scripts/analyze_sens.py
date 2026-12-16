#!/usr/bin/env python3.11
import json,sys,numpy as np,collections
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])
H='/path/to/bv0/'; r2=np.random.default_rng(11)
def load(dr):
    rows=[json.loads(l) for l in open(H+dr+'/raw.jsonl')]; return [r for r in rows if r['ok']]
def rejmap(rows,design,eff=1.0):
    g=collections.defaultdict(list)
    for r in rows:
        if r['design']==design and abs(r['effect']-eff)<1e-9: g[r['kernel']].append(r)
    out={}
    for k,l in g.items():
        l.sort(key=lambda r:r['round']); XA=np.array([r['A'] for r in l]); XB=np.array([r['B'] for r in l])
        v=mwu_rej(XA,XB)[0].astype(float)
        for r,x in zip(l,v): out[(r['round'],k)]=x
    return out
def boot(x,n=5000): 
    b=[x[r2.integers(0,len(x),len(x))].mean() for _ in range(n)]; return x.mean()*100,np.percentile(b,2.5)*100,np.percentile(b,97.5)*100
print('== (A) interaction per kernel and without K5 (rerun B1i; MWU; (SEQ_1proc-SEQ_nproc)-(INT1r_1proc-INT1r), pts)')
for reg in ('shared','excl'):
    rows=load(f'b1i_{reg}'); M={d:rejmap(rows,d) for d in ('SEQ_1proc','SEQ_nproc','INT1r','INT1r_1proc')}
    ks=sorted({k for (_,k) in M['INT1r']}); rds=sorted({r for (r,_) in M['INT1r']})
    def inter(kset):
        return np.array([np.mean([(M['SEQ_1proc'][(r,k)]-M['SEQ_nproc'][(r,k)])-(M['INT1r_1proc'][(r,k)]-M['INT1r'][(r,k)]) for k in kset]) for r in rds])
    for k in ks: m,lo,hi=boot(inter([k])); print(f'  {reg:6s} {k:10s} {m:+6.1f} [{lo:+6.1f},{hi:+6.1f}]')
    ks2=[k for k in ks if k!='K5_memcpy']; m,lo,hi=boot(inter(ks2)); print(f'  {reg:6s} without K5 {m:+6.1f} [{lo:+6.1f},{hi:+6.1f}]')
    for d in ('SEQ_1proc','SEQ_nproc','INT1r','INT1r_1proc'): print(f'    FPR without K5, {d}: {np.mean([M[d][(r,k)] for r in rds for k in ks2])*100:.1f}%')
print('== (B) sign of A/A rejections on INT1r (B slower than A?) per dataset and kernel: rejections / B-slower')
for dr in ('b1d_shared','b1d_excl','b1d_w_shared','b1i_shared','b1i_excl','b1h_jshared','b1h_jexcl'):
    rows=load(dr); g=collections.defaultdict(list)
    for r in rows:
        if r['design']=='INT1r' and abs(r['effect']-1.0)<1e-9: g[r['kernel']].append(r)
    parts=[]
    for k,l in sorted(g.items()):
        l.sort(key=lambda r:r['round']); XA=np.array([r['A'] for r in l]); XB=np.array([r['B'] for r in l]); rej=mwu_rej(XA,XB)[0]; slow=(XB.mean(1)>XA.mean(1))
        parts.append(f'{k[:2]}:{int(rej.sum())}/{int((rej&slow).sum())}')
        # overall sign balance of mean difference
    allsl=np.mean([ (np.array([r["B"] for r in l]).mean(1)>np.array([r["A"] for r in l]).mean(1)).mean() for l in g.values()])
    print(f'  {dr:13s} '+' '.join(parts)+f' | share of rounds with B slower (all comps) {allsl:.2f}')
