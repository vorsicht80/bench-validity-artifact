#!/usr/bin/env python3.11
import json,glob,numpy as np
H='/path/to/bv0/'
an=json.load(open(H+'b1_analysis_v2_main.json')); an.update(json.load(open(H+'b1_analysis_b1b_excl.json')))
rows=[]
for reg in ['R1_shared_cpu01','R2_shared_cpu03','R3_exclusive','B1b_shared','B1b_excl']:
    for f in sorted(glob.glob(f'{H}b1_{reg}/*__*.json')):
        d=json.load(open(f)); x=np.array(d['samples'],float)
        if len(x)<1200: continue
        name=d['pkg']+'/'+d['bench']; v=an.get(reg,{}).get(name)
        if not v: continue
        ma=np.convolve(x,np.ones(21)/21,mode='valid'); r=x[10:-10]-ma; r=r-r.mean(); P=np.abs(np.fft.rfft(r))**2; P=P[1:]
        rows.append((reg,name,P[-1]/P.sum(),P[len(P)*4//5:].sum()/P.sum(),v['INT1']['mwu_0'],v['INT1r']['mwu_0']))
nyq=np.array([r[2] for r in rows]); thr=np.percentile(nyq,90)
print('residual (detrended) spectrum: Nyquist power fraction; INT1 FPR; 90th percentile of nyquist fraction = %.4f'%thr)
for r in sorted(rows,key=lambda r:-r[4])[:10]: print('%s %s nyq_resid=%.4f top20%%band=%.3f INT1=%.2f INT1r=%.2f'%r)
hi=[r for r in rows if r[4]>0.30]; print('traces INT1 FPR>0.30:',len(hi),'; residual Nyquist fraction in top decile:',sum(r[2]>=thr for r in hi),'of',len(hi))
print('corr(INT1 FPR, residual nyquist fraction) over %d traces: %.3f ; Spearman-like rank corr: %.3f'%(len(rows),np.corrcoef([r[4] for r in rows],nyq)[0,1],np.corrcoef(np.argsort(np.argsort([r[4] for r in rows])),np.argsort(np.argsort(nyq)))[0,1]))
