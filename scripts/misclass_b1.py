#!/usr/bin/env python3.11
import json,glob,sys,re,numpy as np
src=open('/path/to/bv0/sim_model.py').read()
H='/path/to/bv0/'
an=json.load(open(H+'b1_analysis_v2_main.json')); an.update(json.load(open(H+'b1_analysis_b1b_excl.json')))
DES=['INT1','INT1r','INT2','INT2r','INT5','CONTIG10','SEQ_gap']
def conf(e,p,thr):
    e=np.array(e); p=np.array(p); un=e>thr; pu=p>thr
    tp=(un&pu).sum(); fn=(un&~pu).sum(); fp=(~un&pu).sum(); tn=(~un&~pu).sum()
    return tp,fn,fp,tn,(fn/(tp+fn) if tp+fn else float('nan')),(fp/(fp+tn) if fp+tn else float('nan'))
e=[];p=[]
for reg,bm in an.items():
    for name,v in bm.items():
        for d in DES: e.append(v[d]['mwu_0']); p.append(v[d]['pred'])
print('REAL TRACES, Mann-Whitney, %d cells; MAE %.3f'%(len(e),np.mean(np.abs(np.array(e)-np.array(p)))))
for thr in (0.08,0.10,0.15):
    tp,fn,fp,tn,fsr,far=conf(e,p,thr); print(f'  threshold {thr:.2f}: unsafe cells {tp+fn}, TP {tp} FN {fn} FP {fp} TN {tn} | false-safe rate {fsr:.3f} false-alarm rate {far:.3f}')
by={}
for reg,bm in an.items():
    for name,v in bm.items():
        for d in DES: by.setdefault(d,([],[]))[0].append(v[d]['mwu_0']); by[d][1].append(v[d]['pred'])
for d,(ee,pp) in by.items():
    tp,fn,fp,tn,fsr,far=conf(ee,pp,0.10); print(f'    {d:9s} unsafe {tp+fn:3d}/{len(ee)} false-safe {fsr:.2f} false-alarm {far:.2f} MAE {np.mean(np.abs(np.array(ee)-np.array(pp))):.3f}')
# synthetic grid from SIM_MODEL_RESULT_raw.txt
rows=[]
for l in open(H+'SIM_MODEL_RESULT_raw.txt'):
    m=re.match(r'(\S+)\s+(\S+)\s+pred ([\d.]+) \| MWU ([\d.]+) Welch ([\d.]+)(?: \| paired pred ([\d.]+) Wilcoxon ([\d.]+))?',l)
    if m: rows.append(m.groups())
for grp,sel in (('gauss',lambda t:t.startswith('AR1(')),('t3',lambda t:'-t3' in t),('period2',lambda t:t.startswith('P2'))):
    rr=[r for r in rows if sel(r[0])]; ee=[float(r[3]) for r in rr]; pp=[float(r[2]) for r in rr]
    tp,fn,fp,tn,fsr,far=conf(ee,pp,0.10); print(f'SYNTHETIC {grp:8s} MWU cells {len(rr)} unsafe {tp+fn} false-safe {fsr:.2f} false-alarm {far:.2f} MAE {np.mean(np.abs(np.array(ee)-np.array(pp))):.3f}')
