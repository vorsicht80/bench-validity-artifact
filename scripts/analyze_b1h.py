#!/usr/bin/env python3.11
import json,sys,numpy as np,collections
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])   # helpers: mwu_rej, wil_rej, norm, stats, np, rng
H='/path/to/bv0/'; REGS=['jshared','jexcl']; K=['k2_sort','k4_string','k5_memcpy']; EFF=[1.00,1.05]; DES=['SEQ_1proc','SEQ_nproc','INT1r']
brng=np.random.default_rng(1)
data={}; summ={}
for reg in REGS:
    try: rows=[json.loads(l) for l in open(f'{H}b1h_{reg}/raw.jsonl')]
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
    res_b=globals().setdefault('res_b',{}); res_b[reg]=res
    summ[reg]={'fpr':{(des,t,k):float(np.mean(res[(des,1.00,k)][t])) for des in DES for t in (['mwu','pair'] if des=='INT1r' else ['mwu']) for k in K},'pool':{(des,t):float(np.mean(np.concatenate([res[(des,1.00,k)][t] for k in K]).astype(float))) for des in DES for t in (['mwu','pair'] if des=='INT1r' else ['mwu'])}}
    print(' power (rejection rate) per kernel; primary test = MWU for SEQ_suite, paired Wilcoxon for INT1/INT1r:')
    for e in EFF[1:]:
        for des in DES:
            test='pair' if des=='INT1r' else 'mwu'
            print(f'   S={e:.2f} {des:9s} '+' '.join(f"{k}:{np.mean(res[(des,e,k)][test]):.2f}" for k in K))

print('== PREREG readings (B1h, JMH)')
sh=summ.get('jshared'); ex=summ.get('jexcl')
if sh:
    p=sh['pool']; print(' shared pooled: SEQ_1proc %.3f SEQ_nproc %.3f INT1r MWU %.3f INT1r paired %.3f'%(p[('SEQ_1proc','mwu')],p[('SEQ_nproc','mwu')],p[('INT1r','mwu')],p[('INT1r','pair')]))
    print(' (J1) shared SEQ_1proc > 20%%: %s ; (J2) order effect SEQ_nproc - INT1r(MWU) >= 10 pts: %s (%+.3f)'%(p[('SEQ_1proc','mwu')]>0.20,p[('SEQ_nproc','mwu')]-p[('INT1r','mwu')]>=0.10,p[('SEQ_nproc','mwu')]-p[('INT1r','mwu')]))
if ex:
    f=ex['fpr']; p=ex['pool']; print(' exclusive pooled: SEQ_1proc %.3f SEQ_nproc %.3f INT1r MWU %.3f INT1r paired %.3f'%(p[('SEQ_1proc','mwu')],p[('SEQ_nproc','mwu')],p[('INT1r','mwu')],p[('INT1r','pair')]))
    print(' (J3) exclusive process effect per kernel (SEQ_1proc - SEQ_nproc): '+' '.join('%s:%+.2f'%(k,f[('SEQ_1proc','mwu',k)]-f[('SEQ_nproc','mwu',k)]) for k in K)+' -> '+str(any(f[('SEQ_1proc','mwu',k)]-f[('SEQ_nproc','mwu',k)]>=0.10 for k in K)))
for nm,sm in (('shared',sh),('excl',ex)):
    if sm: print(' (J4) %s INT1r paired FPR <= 8%%: %s (%.3f)'%(nm,sm['pool'][('INT1r','pair')]<=0.08,sm['pool'][('INT1r','pair')]))
for reg in ('jshared','jexcl'):
    if reg in data:
        rr=[r for r in data[reg] if r['design']=='INT1r' and r['effect']==1.05]
        import collections
        print(' (J5) %s INT1r paired power at S=1.05 (measured effects): '%reg+' '.join('%s:%.2f (%+.1f%%)'%(k,np.mean(res_b[reg][('INT1r',1.05,k)]['pair']),res_b[reg][('INT1r',1.05,k)]['eff']*100) for k in K) if reg in res_b else '')
