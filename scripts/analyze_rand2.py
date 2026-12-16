#!/usr/bin/env python3.11
import json,sys,numpy as np,collections,itertools
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])
H='/path/to/bv0/'; rng2=np.random.default_rng(3)
S=np.array(list(itertools.product([-1,1],repeat=10)),dtype=float)   # 1024 x 10
def rand_rej(XA,XB):
    d=XB-XA; T=np.abs(d.mean(1)); P=np.abs(d@S.T)/10.0
    p=(P>=T[:,None]-1e-12).mean(1); return p<=0.05
SETS=[('main_shared','b1d_shared',['INT1r']),('main_excl','b1d_excl',['INT1r']),('cpu2','b1d_w_shared',['INT1r']),('rerun_shared','b1i_shared',['INT1r','INT1r_1proc']),('rerun_excl','b1i_excl',['INT1r','INT1r_1proc']),('jmh_shared','b1h_jshared',['INT1r']),('jmh_excl','b1h_jexcl',['INT1r']),('L4_shared','b1c_shared',['INT1r']),('L5_excl','b1c_excl',['INT1r']),('L10_shared','b1k_shared',['INT1r']),('L11','b1m_h_cpu04',['INT1r']),('L12','b1m_h_cpu05',['INT1r']),('L13','b1m_h_cpu07',['INT1r']),('L14','b1m_h_cpu08',['INT1r'])]
def boot(v,rd,n=3000):
    ur=np.unique(rd); idx={u:np.where(rd==u)[0] for u in ur}; bs=[np.mean(np.concatenate([v[idx[u]] for u in rng2.choice(ur,len(ur))])) for _ in range(n)]
    return np.mean(v),np.percentile(bs,2.5),np.percentile(bs,97.5)
for label,dr,designs in SETS:
    rows=[json.loads(l) for l in open(H+dr+'/raw.jsonl')]; rows=[r for r in rows if r['ok']]
    print(f'== {label} ({dr}) rows {len(rows)}')
    for des in designs:
        g=collections.defaultdict(list)
        for r in rows:
            if r['design']==des: g[(r['effect'],r['kernel'])].append(r)
        res={}
        for key,l in g.items():
            l.sort(key=lambda r:r['round']); XA=np.array([r['A'] for r in l]); XB=np.array([r['B'] for r in l])
            res[key]={'rand':rand_rej(XA,XB),'wil':wil_rej(XA,XB)[0],'mwu':mwu_rej(XA,XB)[0],'rd':np.array([r['round'] for r in l]),'eff':float(np.median(XB.mean(1)/XA.mean(1)))-1}
        ks=sorted({k for (_,k) in res})
        for t in ('rand','wil','mwu'):
            v=np.concatenate([res[(1.0,k)][t] for k in ks]).astype(float); rd=np.concatenate([res[(1.0,k)]['rd'] for k in ks]); m,lo,hi=boot(v,rd)
            print(f'  {des:12s} A/A {t:4s} FPR {m:.3f} [{lo:.3f},{hi:.3f}] | '+' '.join(f"{k[:2]}:{np.mean(res[(1.0,k)][t]):.2f}" for k in ks))
        effs=sorted({e for (e,_) in res if abs(e-1.0)>1e-9})
        for e in effs:
            for t in ('rand','wil'):
                print(f'  {des:12s} S={e:.2f} {t:4s} power '+' '.join(f"{k[:2]}:{np.mean(res[(e,k)][t]):.2f}({res[(e,k)]['eff']*100:+.1f}%)" for k in ks))
