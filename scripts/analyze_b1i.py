#!/usr/bin/env python3.11
import json,sys,numpy as np,collections
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])
H='/path/to/bv0/'; K=['K1_sum','K2_sort','K4_string','K5_memcpy']; DES=['SEQ_1proc','SEQ_nproc','INT1r','INT1r_1proc']; brng=np.random.default_rng(1)
def boot(v,rd,n=2000):
    ur=np.unique(rd); idx={u:np.where(rd==u)[0] for u in ur}; bs=[np.mean(np.concatenate([v[idx[u]] for u in brng.choice(ur,len(ur))])) for _ in range(n)]
    return np.mean(v),np.percentile(bs,2.5),np.percentile(bs,97.5)
pool={}
for reg in ('shared','excl'):
    rows=[json.loads(l) for l in open(f'{H}b1i_{reg}/raw.jsonl')]; bad=[r for r in rows if not r['ok']]
    print(f'== {reg}: rows {len(rows)} invalid {len(bad)} rounds {len({r["round"] for r in rows})} host {rows[0]["host"]} load1 {min(float(r["load"][0]) for r in rows):.0f}-{max(float(r["load"][0]) for r in rows):.0f}')
    rows=[r for r in rows if r['ok']]; g=collections.defaultdict(list)
    for r in rows: g[(r['design'],r['effect'],r['kernel'])].append(r)
    res={}
    for key,l in g.items():
        l.sort(key=lambda r:r['round']); XA=np.array([r['A'] for r in l]); XB=np.array([r['B'] for r in l]); rd=np.array([r['round'] for r in l])
        res[key]={'mwu':mwu_rej(XA,XB)[0],'pair':wil_rej(XA,XB)[0] if key[0].startswith('INT1r') else None,'rd':rd,'eff':float(np.median(XB.mean(1)/XA.mean(1)))-1}
    for des in DES:
        for t in (['mwu','pair'] if des.startswith('INT1r') else ['mwu']):
            v=np.concatenate([res[(des,1.0,k)][t] for k in K]).astype(float); rd=np.concatenate([res[(des,1.0,k)]['rd'] for k in K]); m,lo,hi=boot(v,rd); pool[(reg,des,t)]=m
            print(f'  {des:12s} {t:4s} FPR {m:.3f} [{lo:.3f},{hi:.3f}] | '+' '.join(f"{k}:{np.mean(res[(des,1.0,k)][t]):.2f}" for k in K))
    print('  measured effect S=1.05 (INT1r):',' '.join(f"{k}:{res[('INT1r',1.05,k)]['eff']*100:+.1f}%" for k in K))
    for des in DES:
        t='pair' if des.startswith('INT1r') else 'mwu'
        print(f'  power S=1.05 {des:12s} '+' '.join(f"{k}:{np.mean(res[(des,1.05,k)][t]):.2f}" for k in K))
print('== readings')
for reg in ('shared','excl'):
    print(f' {reg}: I2 INT1r_1proc paired FPR {pool[(reg,"INT1r_1proc","pair")]:.3f} (<=0.08: {pool[(reg,"INT1r_1proc","pair")]<=0.08}); I3 MWU 1proc {pool[(reg,"INT1r_1proc","mwu")]:.3f} vs INT1r {pool[(reg,"INT1r","mwu")]:.3f} -> within +5pts: {pool[(reg,"INT1r_1proc","mwu")]<=pool[(reg,"INT1r","mwu")]+0.05}')
