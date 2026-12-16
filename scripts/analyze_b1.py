#!/usr/bin/env python3.11
import json,glob,sys,numpy as np
from scipy import stats
from scipy.stats import norm
H='/path/to/bv0/'; REG=sys.argv[1:] or ['R1_shared_cpu01','R2_shared_cpu03','R3_exclusive']
rng=np.random.default_rng(20261214); N=10; G=300; W=2000; PILOT=600; MAXLAG=400
def acf(x,L):
    x=np.asarray(x,float); x=x-x.mean(); v=(x*x).mean(); n=len(x); r=np.zeros(L+1)
    for h in range(L+1): r[h]=(x[:n-h]*x[h:]).mean()/v if v>0 else 0
    return r
def layout(design):
    if design=='SEQ_gap': return np.arange(N), np.arange(N)+N+G
    k={'INT1':1,'INT2':2,'INT5':5,'CONTIG10':10}[design]; A=[];B=[]; pos=0; side=0
    while len(A)<N or len(B)<N:
        for _ in range(k):
            (A if side==0 else B).append(pos); pos+=1
        side^=1
    return np.array(A[:N]),np.array(B[:N])
def predict(rho,A,B):
    idx=lambda a,b: rho[np.minimum(np.abs(a[:,None]-b[None,:]),MAXLAG+1).clip(max=MAXLAG)] * (np.abs(a[:,None]-b[None,:])<=MAXLAG)
    RA,RB,RAB=idx(A,A),idx(B,B),idx(A,B)
    Q=RA.sum()+RB.sum()-2*RAB.sum(); off=(RA.sum()-np.trace(RA)+RB.sum()-np.trace(RB))/(2*N*(N-1)); r=Q/(2*N*(1-off))
    return 2*(1-norm.cdf(1.96/np.sqrt(r))) if r>0 else 0.0, r
DES=['INT1','INT2','INT5','CONTIG10','SEQ_gap']; EFF=[0,0.01,0.02,0.05]
out={}
for reg in REG:
    fs=sorted(glob.glob(f'{H}b1_{reg}/*__*.json')); out[reg]={}
    for f in fs:
        d=json.load(open(f)); x=np.array(d['samples']); name=d['pkg']+'/'+d['bench']
        if len(x)<1200: continue
        rho=acf(x[:PILOT],MAXLAG); tau=1+2*sum(rho[1:][:np.argmax(rho[1:]<=0)] if (rho[1:]<=0).any() else rho[1:])  # integral to first zero crossing
        res={'tau':tau}
        for des in DES:
            A,B=layout(des); span=B.max()+1; pr,rr=predict(rho,A,B); res[des]={'pred':pr,'r':rr}
            starts=rng.integers(PILOT,1200-span+1,W); rej={e:[0,0] for e in EFF}
            for e in EFF:
                for s in starts:
                    a=x[s+A]; b=x[s+B]*(1+e)
                    rej[e][0]+= stats.mannwhitneyu(a,b,method='auto').pvalue<0.05
                    if des in ('INT1','INT2'):
                        k=1 if des=='INT1' else 2
                        pa=a.reshape(-1,k).mean(1) if des=='INT2' else a; pb=b.reshape(-1,k).mean(1) if des=='INT2' else b
                        try: rej[e][1]+= stats.wilcoxon(pa,pb).pvalue<0.05
                        except ValueError: pass
            res[des].update({f'mwu_{e}':rej[e][0]/W for e in EFF}); 
            if des in ('INT1','INT2'): res[des].update({f'pair_{e}':rej[e][1]/W for e in EFF})
        out[reg][name]=res
json.dump(out,open(H+'b1_analysis.json','w'))
# summaries
cells=0;ok=0; per={}
for reg,bm in out.items():
    print('==',reg,'benchmarks',len(bm),'median tau (samples) %.1f'%np.median([v['tau'] for v in bm.values()]))
    for des in DES:
        emp=np.array([v[des]['mwu_0'] for v in bm.values()]); pr=np.array([v[des]['pred'] for v in bm.values()])
        within=(np.abs(emp-pr)<=0.10); cells+=len(emp); ok+=within.sum(); per.setdefault(reg,[0,0]); per[reg][0]+=len(emp); per[reg][1]+=within.sum()
        print(f'  {des:9s} replay MWU FPR median {np.median(emp):.3f} [min {emp.min():.3f} max {emp.max():.3f}] pooled {emp.mean():.3f} | predicted median {np.median(pr):.3f} | MAE {np.mean(np.abs(emp-pr)):.3f} | within10pt {within.mean():.2f}')
    for des in ('INT1','INT2'):
        pf=np.array([v[des]['pair_0'] for v in bm.values()]); p2=np.array([v[des]['pair_0.02'] for v in bm.values()]); m2=np.array([v[des]['mwu_0.02'] for v in bm.values()])
        print(f'  {des} paired Wilcoxon FPR median {np.median(pf):.3f} (in [3,7]%: {np.mean((pf>=.03)&(pf<=.07)):.2f}); power@2% paired median {np.median(p2):.2f} (>=80%: {np.mean(p2>=.8):.2f}) vs MWU power@2% median {np.median(m2):.2f}')
    for e in (0.01,0.02,0.05): print(f'  power at {e*100:.0f}%: ' + ' '.join(f'{des}={np.median([v[des][f"mwu_{e}"] for v in bm.values()]):.2f}' for des in DES))
print('PREREG model rule: cells within 10 pts = %d/%d = %.3f (threshold 0.70)'%(ok,cells,ok/cells))
for reg,(c,o) in per.items(): print('  ',reg,'%.3f'%(o/c))
exs=[v['SEQ_gap']['mwu_0'] for v in out.get('R3_exclusive',{}).values()]
if exs: print('PREREG (c) exclusive SEQ_gap pooled FPR %.3f (<=0.10 => narrower)'%np.mean(exs))
