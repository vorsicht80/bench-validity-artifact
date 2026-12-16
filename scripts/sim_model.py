#!/usr/bin/env python3.11
import json,glob,sys,numpy as np
from scipy.signal import lfilter
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])   # acf, layout, randlayout, predict, mwu_rej, wil_rej, norm, stats, N, G, MAXLAG, rng
H='/path/to/bv0/'
def predict_paired(rho,A,B):
    def R(a,b): d=np.abs(a-b); return np.where(d<=MAXLAG,rho[np.minimum(d,MAXLAG)],0.0)
    n=len(A); C=R(B[:,None],B[None,:])-R(B[:,None],A[None,:])-R(A[:,None],B[None,:])+R(A[:,None],A[None,:])
    vm=C.sum()/n**2; vd=np.mean(np.diag(C)); r=n*vm/vd
    return 2*(1-norm.cdf(1.96/np.sqrt(r))) if r>0 else 0.0
def welch_rej(XA,XB):
    m1,m2=XA.mean(1),XB.mean(1); v1,v2=XA.var(1,ddof=1),XB.var(1,ddof=1); n=XA.shape[1]; se=np.sqrt((v1+v2)/n); t=(m1-m2)/np.maximum(se,1e-300)
    dfw=(v1/n+v2/n)**2/((v1/n)**2/(n-1)+(v2/n)**2/(n-1)+1e-300); from scipy.stats import t as T; p=2*T.sf(np.abs(t),dfw); return p<0.05
DES=['INT1','INT1r','INT2','INT2r','INT5','CONTIG10','SEQ_gap']; Wn=20000; L=2_000_000
def gen(proc,param,heavy):
    r=np.random.default_rng(11)
    if proc=='AR1':
        e=r.standard_t(3,L)/np.sqrt(3.0) if heavy else r.standard_normal(L)
        x=lfilter([1.0],[1.0,-param],e) if param>0 else e; x=x/x.std(); rho=lambda h: param**h
    else:   # period-2 share 'param' + white noise
        e=r.standard_t(3,L)/np.sqrt(3.0) if heavy else r.standard_normal(L); s=np.sqrt(param); x=s*np.where(np.arange(L)%2==0,1.0,-1.0)+np.sqrt(1-param)*e; rho=lambda h: param*np.cos(np.pi*h)
        # note: period-2 share param; white part contributes only at lag 0
        rho0=rho
        rho=lambda h: 1.0 if h==0 else param*np.cos(np.pi*h)
    return x,np.array([rho(h) for h in range(MAXLAG+1)])
res=[]; cells={'mwu':[0,0],'welch':[0,0],'paired':[0,0]}
procs=[('AR1',p,False) for p in (0,0.3,0.6,0.8,0.9,0.97)]; hv=[('AR1',p,True) for p in (0,0.3,0.6,0.8,0.9,0.97)]; p2=[('P2',p,False) for p in (0.1,0.5,0.9)]
for proc,param,heavy in procs+hv+p2:
    x,rho=gen(proc,param,heavy); tag=f"{proc}{'-t3' if heavy else ''}({param})"
    for des in DES:
        if des.endswith('r'): Aw,Bw=randlayout(des,60); span=2*N; pr=np.mean([predict(rho,Aw[i],Bw[i])[0] for i in range(60)]); prp=np.mean([predict_paired(rho,Aw[i],Bw[i]) for i in range(60)]) if des=='INT1r' else None
        else: A,B=layout(des); span=B.max()+1; pr=predict(rho,A,B)[0]; prp=predict_paired(rho,A,B) if des=='INT1' else None
        starts=rng.integers(0,L-span,Wn)
        if des.endswith('r'): Aw,Bw=randlayout(des,Wn); XA=x[starts[:,None]+Aw]; XB=x[starts[:,None]+Bw]
        else: XA=x[starts[:,None]+A[None,:]]; XB=x[starts[:,None]+B[None,:]]
        e_m=mwu_rej(XA,XB)[0].mean(); e_w=welch_rej(XA,XB).mean(); e_p=wil_rej(XA,XB)[0].mean() if prp is not None else None
        res.append((tag,des,pr,e_m,e_w,prp,e_p))
        grp='gauss' if (proc=='AR1' and not heavy) else ('heavy' if heavy else 'p2')
        print(f'{tag:16s} {des:9s} pred {pr:.3f} | MWU {e_m:.3f} Welch {e_w:.3f}'+(f' | paired pred {prp:.3f} Wilcoxon {e_p:.3f}' if prp is not None else ''),flush=True)
def summ(name,sel):
    rr=[r for r in res if sel(r)]
    for lab,idx_e,idx_p in (('MWU',3,2),('Welch',4,2)):
        e=np.array([r[idx_e] for r in rr]); p=np.array([r[idx_p] for r in rr]); print(f'  {name:6s} {lab:6s} cells {len(rr)} within10pt {np.mean(np.abs(e-p)<=0.10):.2f} MAE {np.mean(np.abs(e-p)):.3f}')
    rp=[r for r in rr if r[5] is not None]
    if rp: e=np.array([r[6] for r in rp]); p=np.array([r[5] for r in rp]); print(f'  {name:6s} paired Wilcoxon cells {len(rp)} within10pt {np.mean(np.abs(e-p)<=0.10):.2f} MAE {np.mean(np.abs(e-p)):.3f}')
print('== summary')
summ('gauss',lambda r: r[0].startswith('AR1(')); summ('heavy',lambda r: '-t3' in r[0]); summ('p2',lambda r: r[0].startswith('P2'))
# Part 2: real traces, paired predictions
an=json.load(open(H+'b1_analysis_v2_main.json')); an.update(json.load(open(H+'b1_analysis_b1b_excl.json'))); ok=0; tot=0; errs=[]
for reg in ['R1_shared_cpu01','R2_shared_cpu03','R3_exclusive','B1b_shared','B1b_excl']:
    for f in sorted(glob.glob(f'{H}b1_{reg}/*__*.json')):
        d=json.load(open(f)); xx=np.array(d['samples'],float); name=d['pkg']+'/'+d['bench']; v=an.get(reg,{}).get(name)
        if len(xx)<1200 or not v: continue
        rho=acf(xx[:PILOT],MAXLAG); A,B=layout('INT1'); p1=predict_paired(rho,A,B); Aw,Bw=randlayout('INT1r',30); p2_=np.mean([predict_paired(rho,Aw[i],Bw[i]) for i in range(30)])
        for lab,p,e in (('INT1',p1,v['INT1']['pair_0']),('INT1r',p2_,v['INT1r']['pair_0'])): tot+=1; ok+=abs(p-e)<=0.10; errs.append((reg,name,lab,p,e))
print('== real traces: paired-test predictor, cells within 10 pts: %d/%d = %.3f'%(ok,tot,ok/tot))
bad=sorted(errs,key=lambda t:-abs(t[3]-t[4]))[:6]
for t in bad: print('  worst',t[0],t[1],t[2],'pred %.3f replay %.3f'%(t[3],t[4]))
