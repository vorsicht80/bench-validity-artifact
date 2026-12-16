#!/usr/bin/env python3.11
import json,glob,numpy as np
H='/path/to/bv0/'; rng=np.random.default_rng(7); N=10; W=2000
an=json.load(open(H+'b1_analysis_v2_main.json')); an.update(json.load(open(H+'b1_analysis_b1b_excl.json')))
rows=[]
for reg in ['R1_shared_cpu01','R2_shared_cpu03','R3_exclusive','B1b_shared','B1b_excl']:
    for f in sorted(glob.glob(f'{H}b1_{reg}/*__*.json')):
        d=json.load(open(f)); x=np.array(d['samples'],float)
        if len(x)<1200: continue
        name=d['pkg']+'/'+d['bench']; v=an.get(reg,{}).get(name)
        if not v: continue
        starts=rng.integers(600,1200-2*N+1,W); base=starts[:,None]+np.arange(N)[None,:]*2
        A=x[base]; B=x[base+1]                    # INT1: A first, B second in every pair
        d1=(B-A).mean(1)/x[600:].mean(); sw=rng.integers(0,2,(W,N)); A2=np.where(sw==0,x[base],x[base+1]); B2=np.where(sw==0,x[base+1],x[base]); d2=(B2-A2).mean(1)/x[600:].mean()
        sd1=d1.std(); rows.append((reg,name,d1.mean(),sd1,abs(d1.mean())/sd1 if sd1>0 else 0,d2.mean(),d2.std(),v['INT1']['mwu_0'],v['INT1r']['mwu_0']))
print('INT1 mean relative A-B offset (B minus A, deterministic order) vs its window-to-window sd (bias/sd), and the same for INT1r')
for r in sorted(rows,key=lambda r:-r[7])[:10]: print('%s %s INT1 bias %.5f sd %.5f ratio %.2f | INT1r bias %.5f sd %.5f | INT1 FPR %.2f INT1r FPR %.2f'%r[:9][0:1]+r[1:2]+r[2:5]+r[5:9] if False else '%s %s INT1 bias %+.5f sd %.5f ratio %.2f | INT1r bias %+.5f sd %.5f | FPR INT1 %.2f INT1r %.2f'%(r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8]))
print('corr(INT1 FPR, |bias|/sd) over %d traces: %.3f'%(len(rows),np.corrcoef([r[7] for r in rows],[r[4] for r in rows])[0,1]))
hi=[r for r in rows if r[7]>0.30]; print('traces INT1 FPR>0.30:',[(r[1],round(r[4],2)) for r in hi]); print('median |bias|/sd all traces %.2f; max INT1r |bias|/sd %.2f'%(np.median([r[4] for r in rows]),max(abs(r[5])/r[6] for r in rows if r[6]>0)))
