#!/usr/bin/env python3.11
import json,sys,numpy as np
from scipy import stats
rng=np.random.default_rng(20261214)
rows=[json.loads(l) for l in open(sys.argv[1]+'/raw.jsonl')]
print('rows',len(rows),'invalid',sum(1 for r in rows if not r['ok']),'hosts',sorted({r['host'] for r in rows}))
def decide(r):
    a,b=np.array(r['A']),np.array(r['B'])
    p=stats.mannwhitneyu(a,b,alternative='two-sided',method='auto').pvalue; pt=stats.ttest_ind(a,b,equal_var=False).pvalue
    md=abs(np.median(a)-np.median(b))/np.median(a)
    return p<0.05, pt<0.05, (p<0.05 and md>=0.02), md
res={}
for d in ('SEQ','INT'):
    rr=[r for r in rows if r['design']==d and r['ok']]
    dec=np.array([decide(r) for r in rr]); rnds=np.array([r['round'] for r in rr])
    ur=np.unique(rnds)
    def fpr(idx_rounds,col):
        m=np.isin(rnds,idx_rounds)
        return dec[m][:,col].mean()
    out={}
    for col,nm in ((0,'MWU a=.05'),(1,'Welch a=.05'),(2,'MWU & |diff|>=2%')):
        pt=dec[:,col].mean(); bs=[fpr(rng.choice(ur,len(ur)),col) for _ in range(2000)]
        out[nm]=(pt,np.percentile(bs,2.5),np.percentile(bs,97.5))
    res[d]=out; print(d,'n=',len(rr),'rounds=',len(ur),{k:'%.3f [%.3f,%.3f]'%v for k,v in out.items()}, 'median |diff|=%.4f'%np.median(dec[:,3]))
    # per-benchmark FPR
    pb={}
    for r,x in zip(rr,dec): pb.setdefault((r['pkg'],r['bench']),[]).append(x[0])
    print('  per-benchmark MWU FPR (min/median/max): %.2f %.2f %.2f'%(min(np.mean(v) for v in pb.values()),np.median([np.mean(v) for v in pb.values()]),max(np.mean(v) for v in pb.values())))
    loads=sorted({round(float(r['load'][0])) for r in rr}); print('  load1 range',loads[0],loads[-1])
s=res['SEQ']['MWU a=.05'][0]; i=res['INT']['MWU a=.05'][0]
print('PREREG READING: SEQ FPR %.3f, INT FPR %.3f ->'%(s,i), 'KILL (a: SEQ<=8%)' if s<=0.08 else ('KILL (b: INT reduces <50%)' if i>s/2 else 'CONTINUE'))
