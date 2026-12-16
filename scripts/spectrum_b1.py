#!/usr/bin/env python3.11
import json,glob,numpy as np
H='/path/to/bv0/'
an=json.load(open(H+'b1_analysis_v2_main.json')); an2=json.load(open(H+'b1_analysis_b1b_excl.json')); an.update(an2)
rows=[]
for reg in ['R1_shared_cpu01','R2_shared_cpu03','R3_exclusive','B1b_shared','B1b_excl']:
    for f in sorted(glob.glob(f'{H}b1_{reg}/*__*.json')):
        d=json.load(open(f)); x=np.array(d['samples'],float)
        if len(x)<1200: continue
        name=d['pkg']+'/'+d['bench']; v=an.get(reg,{}).get(name)
        if not v: continue
        for label,seg in (('first600',x[:600]),('all1200',x)):
            y=seg-seg.mean(); P=np.abs(np.fft.rfft(y))**2; fr=np.fft.rfftfreq(len(y),1.0); P=P[1:]; fr=fr[1:]
            nyq=P[-1]/P.sum()                   # power fraction at the Nyquist frequency (period 2)
            near=P[fr>=0.4].sum()/P.sum()       # power fraction at periods 2..2.5
            k=np.argmax(P); rows.append((reg,name,label,fr[k] and 1/fr[k],P[k]/np.median(P),nyq,near,v['INT1']['mwu_0'],v['INT1r']['mwu_0']))
print('reg name segment dominant_period peak/median nyquist_frac frac(period<=2.5) INT1_FPR INT1r_FPR')
allr=[r for r in rows if r[2]=='all1200']
thr=np.percentile([r[5] for r in allr],90); thr2=np.percentile([r[6] for r in allr],90)
for r in sorted(allr,key=lambda r:-r[7])[:14]: print('%s %s dom_period=%.1f peak/med=%.1f nyq=%.4f near2=%.4f INT1=%.2f INT1r=%.2f'%(r[0],r[1],r[3],r[4],r[5],r[6],r[7],r[8]))
hi=[r for r in allr if r[7]>0.30]
print('traces with INT1 FPR > 0.30:',len(hi),'| nyquist_frac top-decile threshold %.4f; in top decile: %d of %d ; near2 top-decile threshold %.4f; in top decile: %d'%(thr,sum(r[5]>=thr for r in hi),len(hi),thr2,sum(r[6]>=thr2 for r in hi)))
print('corr(INT1 FPR, nyquist_frac) over %d traces: %.3f ; corr with near2: %.3f'%(len(allr),np.corrcoef([r[7] for r in allr],[r[5] for r in allr])[0,1],np.corrcoef([r[7] for r in allr],[r[6] for r in allr])[0,1]))
