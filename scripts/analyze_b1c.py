#!/usr/bin/env python3.11
import json,sys,numpy as np,collections
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])   # helpers: mwu_rej, wil_rej, norm, stats, np, rng
H='/path/to/bv0/'; REGS=['shared','excl']; K=['K1_sum','K2_sort','K4_string','K5_memcpy']; EFF=[1.00,1.01,1.02,1.05]; DES=['SEQ_suite','INT1','INT1r']
brng=np.random.default_rng(1)
data={}
for reg in REGS:
    try: rows=[json.loads(l) for l in open(f'{H}b1c_{reg}/raw.jsonl')]
    except FileNotFoundError: continue
    rows=[r for r in rows if r['ok']]; rounds=sorted({r['round'] for r in rows}); data[reg]=rows
    print(f'== regime {reg}: valid rows {len(rows)}, rounds {len(rounds)}, host {rows[0]["host"]}, load1 range {min(float(r["load"][0]) for r in rows):.0f}-{max(float(r["load"][0]) for r in rows):.0f}')
    g=collections.defaultdict(list)
    for r in rows: g[(r['design'],r['effect'],r['kernel'])].append(r)
    res={}
    for key,lst in g.items():
        lst.sort(key=lambda r:r['round']); XA=np.array([r['A'] for r in lst]); XB=np.array([r['B'] for r in lst]); rd=np.array([r['round'] for r in lst])
        mw,_=mwu_rej(XA,XB); pw=wil_rej(XA,XB)[0] if key[0]!='SEQ_suite' else None
        res[key]={'mwu':mw,'pair':pw,'rd':rd,'eff':float(np.median(XB.mean(1)/XA.mean(1)))-1}
    # FPR
    def boot(vals,rd,n=2000):
        ur=np.unique(rd); idx={u:np.where(rd==u)[0] for u in ur}; bs=[np.mean(np.concatenate([vals[idx[u]] for u in brng.choice(ur,len(ur))])) for _ in range(n)]
        return np.mean(vals),np.percentile(bs,2.5),np.percentile(bs,97.5)
    print(' FPR at effect 0 (A/A), pooled over kernels (cluster bootstrap over rounds):')
    for des in DES:
        for test in (['mwu','pair'] if des!='SEQ_suite' else ['mwu']):
            v=np.concatenate([res[(des,1.00,k)][test] for k in K]).astype(float); rd=np.concatenate([res[(des,1.00,k)]['rd'] for k in K]); m,lo,hi=boot(v,rd)
            per=' '.join(f"{k}:{np.mean(res[(des,1.00,k)][test]):.2f}" for k in K)
            print(f'   {des:9s} {test:4s} FPR {m:.3f} [{lo:.3f},{hi:.3f}] | per kernel {per}')
    print(' measured real effect (median over rounds of mean(B)/mean(A)-1), INT1r rows:')
    for e in EFF[1:]: print('   S=%.2f: '%e+' '.join(f"{k}:{res[('INT1r',e,k)]['eff']*100:+.1f}%" for k in K))
    print(' power (rejection rate) per kernel; primary test = MWU for SEQ_suite, paired Wilcoxon for INT1/INT1r:')
    for e in EFF[1:]:
        for des in DES:
            test='mwu' if des=='SEQ_suite' else 'pair'
            print(f'   S={e:.2f} {des:9s} '+' '.join(f"{k}:{np.mean(res[(des,e,k)][test]):.2f}" for k in K))
rep=json.load(open(H+'b1_analysis_v2_main.json')).get('B1b_shared',{})
print('== replay (B1b_shared traces, same gbench kernels) for comparison: MWU FPR SEQ_gap / INT1 / INT1r ; paired INT1 / INT1r')
for k,kk in zip(K,['k1_sum','k2_sort','k4_string','k5_memcpy']):
    v=rep.get('gbench/'+kk)
    if v: print('  ',k,'SEQ_gap %.2f INT1 %.2f INT1r %.2f | paired INT1 %.3f INT1r %.3f'%(v['SEQ_gap']['mwu_0'],v['INT1']['mwu_0'],v['INT1r']['mwu_0'],v['INT1']['pair_0'],v['INT1r']['pair_0']))
