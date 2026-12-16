#!/usr/bin/env python3.11
import json,sys,numpy as np,collections
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])   # helpers: mwu_rej, wil_rej, norm, stats, np, rng
H='/path/to/bv0/'; REGS=['shared','excl']; K=['K1_sum','K2_sort','K4_string','K5_memcpy']; EFF=[1.00,1.02,1.05]; DES=['SEQ_1proc','SEQ_nproc','INT1r']
brng=np.random.default_rng(1)
data={}; summ={}
for reg in REGS:
    try: rows=[json.loads(l) for l in open(f'{H}b1d_{reg}/raw.jsonl')]
    except FileNotFoundError: continue
    rows=[r for r in rows if r['ok']]; rounds=sorted({r['round'] for r in rows}); data[reg]=rows
    print(f'== regime {reg}: valid rows {len(rows)}, rounds {len(rounds)}, host {rows[0]["host"]}, load1 range {min(float(r["load"][0]) for r in rows):.0f}-{max(float(r["load"][0]) for r in rows):.0f}')
    g=collections.defaultdict(list)
    for r in rows: g[(r['design'],r['effect'],r['kernel'])].append(r)
    res={}
    for key,lst in g.items():
        lst.sort(key=lambda r:r['round']); XA=np.array([r['A'] for r in lst]); XB=np.array([r['B'] for r in lst]); rd=np.array([r['round'] for r in lst])
        mw,_=mwu_rej(XA,XB); pw=wil_rej(XA,XB)[0] if key[0]!='INT1r_dummy' and key[0]=='INT1r' else None
        res[key]={'mwu':mw,'pair':pw,'rd':rd,'eff':float(np.median(XB.mean(1)/XA.mean(1)))-1}
    # FPR
    def boot(vals,rd,n=2000):
        ur=np.unique(rd); idx={u:np.where(rd==u)[0] for u in ur}; bs=[np.mean(np.concatenate([vals[idx[u]] for u in brng.choice(ur,len(ur))])) for _ in range(n)]
        return np.mean(vals),np.percentile(bs,2.5),np.percentile(bs,97.5)
    print(' FPR at effect 0 (A/A), pooled over kernels (cluster bootstrap over rounds):')
    for des in DES:
        for test in (['mwu','pair'] if des=='INT1r' else ['mwu']):
            v=np.concatenate([res[(des,1.00,k)][test] for k in K]).astype(float); rd=np.concatenate([res[(des,1.00,k)]['rd'] for k in K]); m,lo,hi=boot(v,rd)
            per=' '.join(f"{k}:{np.mean(res[(des,1.00,k)][test]):.2f}" for k in K)
            print(f'   {des:9s} {test:4s} FPR {m:.3f} [{lo:.3f},{hi:.3f}] | per kernel {per}')
    print(' measured real effect (INT1r rows):')
    for e in EFF[1:]: print('   S=%.2f: '%e+' '.join(f"{k}:{res[('INT1r',e,k)]['eff']*100:+.1f}%" for k in K))
    summ[reg]={'fpr':{(des,t,k):float(np.mean(res[(des,1.00,k)][t])) for des in DES for t in (['mwu','pair'] if des=='INT1r' else ['mwu']) for k in K},'pool':{(des,t):float(np.mean(np.concatenate([res[(des,1.00,k)][t] for k in K]).astype(float))) for des in DES for t in (['mwu','pair'] if des=='INT1r' else ['mwu'])}}
    print(' power (rejection rate) per kernel; primary test = MWU for SEQ_suite, paired Wilcoxon for INT1/INT1r:')
    for e in EFF[1:]:
        for des in DES:
            test='pair' if des=='INT1r' else 'mwu'
            print(f'   S={e:.2f} {des:9s} '+' '.join(f"{k}:{np.mean(res[(des,e,k)][test]):.2f}" for k in K))

print('== PREREG readings (B1d)')
if 'shared' in summ:
    p=summ['shared']['pool']; a=p[('SEQ_nproc','mwu')]; i_p=p[('INT1r','pair')]; i_m=p[('INT1r','mwu')]
    print(' shared pooled FPR: SEQ_1proc %.3f SEQ_nproc %.3f INT1r paired %.3f INT1r MWU %.3f'%(p[('SEQ_1proc','mwu')],a,i_p,i_m))
    print(' (A) order matters at equal process level (SEQ_nproc - INT1r >= 10 pts): vs paired %.3f -> %s ; vs MWU %.3f -> %s'%(a-i_p,a-i_p>=0.10,a-i_m,a-i_m>=0.10))
    print(' (C) SEQ_nproc within 5 pts of INT1r: paired %s ; MWU %s'%(abs(a-i_p)<=0.05,abs(a-i_m)<=0.05))
if 'excl' in summ:
    f=summ['excl']['fpr']; print(' (B) process level matters at equal order (exclusive, SEQ_1proc - SEQ_nproc >= 10 pts for >= 1 kernel): '+' '.join('%s:%+.2f'%(k,f[('SEQ_1proc','mwu',k)]-f[('SEQ_nproc','mwu',k)]) for k in K)+' -> '+str(any(f[('SEQ_1proc','mwu',k)]-f[('SEQ_nproc','mwu',k)]>=0.10 for k in K)))
    p=summ['excl']['pool']; print(' exclusive pooled FPR: SEQ_1proc %.3f SEQ_nproc %.3f INT1r paired %.3f INT1r MWU %.3f'%(p[('SEQ_1proc','mwu')],p[('SEQ_nproc','mwu')],p[('INT1r','pair')],p[('INT1r','mwu')]))
