#!/usr/bin/env python3.11
import json,sys,numpy as np
from scipy import stats
rows=[json.loads(l) for l in open(sys.argv[1]+'/raw.jsonl')]
for d in ('SEQ','INT'):
    rr=[r for r in rows if r['design']==d and r['ok']]
    delta=np.array([(np.median(r['B'])-np.median(r['A']))/np.median(r['A']) for r in rr])  # >0: B slower than A
    sig=np.array([stats.mannwhitneyu(r['A'],r['B'],method='auto').pvalue<0.05 for r in rr])
    print(d,'mean rel(B-A) %.4f median %.4f  frac B slower %.3f  frac B slower among significant %.3f (n_sig=%d)'%(delta.mean(),np.median(delta),(delta>0).mean(),(delta[sig]>0).mean() if sig.any() else float('nan'),sig.sum()))
    # per-round mean shift across benchmarks (is the shift common to the whole suite?)
    byr={}
    for r,x in zip(rr,delta): byr.setdefault(r['round'],[]).append(x)
    rm=np.array([np.mean(v) for v in byr.values()]); within=np.array([np.std(v) for v in byr.values()])
    print('   per-round mean shift: mean %.4f sd %.4f ; within-round sd across benchmarks mean %.4f ; frac rounds with B slower %.3f'%(rm.mean(),rm.std(),within.mean(),(rm>0).mean()))
    # relation to load change (SEQ: load at round start only) -> correlation of per-round shift with load1
    ld=np.array([float(rr[[i for i,r in enumerate(rr) if r['round']==k][0]]['load'][0]) for k in byr])
    print('   corr(per-round mean shift, load1 at start) = %.3f'%np.corrcoef(rm,ld)[0,1])
# within-process sample CoV (noise inside a side) for SEQ vs INT
for d in ('SEQ','INT'):
    cov=[np.std(r[s])/np.mean(r[s]) for r in rows if r['design']==d and r['ok'] for s in ('A','B')]
    print(d,'within-side CoV median %.4f p90 %.4f'%(np.median(cov),np.percentile(cov,90)))
