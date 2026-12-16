#!/usr/bin/env python3.11
import json,glob,sys,numpy as np
from scipy import stats
from scipy.stats import norm
import os; TAG=os.environ.get('TAG','fast'); H='/path/to/bv0/'; REG=sys.argv[1:] or ['R1_shared_cpu01','R2_shared_cpu03','R3_exclusive']
rng=np.random.default_rng(20261214); CHK={}; CHKW={}; N=10; G=300; W=2000; PILOT=600; MAXLAG=400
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

def mwu_rej(XA,XB,alpha=0.05):
    # vectorized Mann-Whitney U, normal approx with tie + continuity correction (scipy 'asymptotic' formula); returns boolean rejection and p-values
    W_,n1=XA.shape; n2=XB.shape[1]; Z=np.concatenate([XA,XB],axis=1); R=stats.rankdata(Z,axis=1); U1=R[:,:n1].sum(1)-n1*(n1+1)/2
    N=n1+n2; srt=np.sort(Z,axis=1); newrun=np.concatenate([np.ones((W_,1),bool),srt[:,1:]!=srt[:,:-1]],axis=1)
    tie=np.zeros(W_)
    for i in range(W_):
        _,c=np.unique(Z[i],return_counts=True); tie[i]=(c**3-c).sum()
    mu=n1*n2/2; var=n1*n2/12*((N+1)-tie/(N*(N-1))); sd=np.sqrt(np.maximum(var,1e-300))
    U=np.maximum(U1,n1*n2-U1); z=(U-mu-0.5)/sd; p=2*norm.sf(np.maximum(z,0)); p=np.where(var<=0,1.0,np.minimum(p,1.0))
    return p<alpha,p

_EX={}
def _exact_counts(n):
    if n in _EX: return _EX[n]
    mx=n*(n+1)//2; c=np.zeros(mx+1); c[0]=1
    for r in range(1,n+1):
        c2=c.copy(); c2[r:]+=c[:mx+1-r]; c=c2
    _EX[n]=c/c.sum(); return _EX[n]
def wil_rej(XA,XB,alpha=0.05):
    d=XB-XA; out=np.zeros(len(d),bool); pv=np.ones(len(d))
    for i,row in enumerate(d):
        r=row[row!=0]; n=len(r)
        if n==0: continue
        ad=np.abs(r); rk=stats.rankdata(ad); Wp=rk[r>0].sum(); u,cnt=np.unique(ad,return_counts=True)
        if len(u)==n:   # no ties among |d|, zeros dropped: exact (scipy auto uses exact only if no zeros either)
            if (row==0).any():
                mu=n*(n+1)/4; var=n*(n+1)*(2*n+1)/24; z=(abs(Wp-mu)-0.5)/np.sqrt(var); p=2*norm.sf(max(z,0))
            else:
                cdf=np.cumsum(_exact_counts(n)); Wi=int(round(Wp)); p=min(1.0,2*min(cdf[Wi],1-(cdf[Wi-1] if Wi>0 else 0)))
        else:
            mu=n*(n+1)/4; var=n*(n+1)*(2*n+1)/24-((cnt**3-cnt).sum())/48; z=(abs(Wp-mu)-0.5)/np.sqrt(max(var,1e-300)); p=2*norm.sf(max(z,0))
        pv[i]=min(p,1.0)
    return pv<alpha,pv

def randlayout(des,W_):
    k=1 if des=='INT1r' else 2; npair=N//k   # number of A/B block pairs
    base=np.arange(2*N).reshape(npair,2,k)    # [pair][slot][within-block]
    sw=rng.integers(0,2,(W_,npair))           # which slot goes to A
    Aw=np.take_along_axis(np.broadcast_to(base,(W_,npair,2,k)),sw[:,:,None,None],axis=2)[:,:,0,:].reshape(W_,N)
    Bw=np.take_along_axis(np.broadcast_to(base,(W_,npair,2,k)),(1-sw)[:,:,None,None],axis=2)[:,:,0,:].reshape(W_,N)
    return Aw,Bw
DES=['INT1','INT2','INT5','CONTIG10','SEQ_gap','INT1r','INT2r']; EFF=[0,0.01,0.02,0.05]
cnt={'INT1r':[0,0],'INT2r':[0,0]}; cell_neg={'INT1r':0,'INT2r':0}; cells={'INT1r':0,'INT2r':0}
for reg in REG:
    fs=sorted(glob.glob(f'{H}b1_{reg}/*__*.json'))
    for f in fs:
        d=json.load(open(f)); x=np.array(d['samples'])
        if len(x)<1200: continue
        rho=acf(x[:PILOT],MAXLAG)
        for des in ('INT1r','INT2r'):
            Aw,Bw=randlayout(des,60); rs=[predict(rho,Aw[i],Bw[i])[1] for i in range(60)]
            neg=sum(r<=0 for r in rs); cnt[des][0]+=neg; cnt[des][1]+=60; cells[des]+=1; cell_neg[des]+=int(neg>0)
print('layouts with non-positive inflation factor: ',cnt,' cells with >=1 such layout:',cell_neg,' cells:',cells)
