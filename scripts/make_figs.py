#!/usr/bin/env python3.11
import json,re,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H='/path/to/bv0/'; OUT='/path/to/output/'
plt.rcParams.update({'pdf.fonttype':42,'ps.fonttype':42,'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
C={'INT':'#1b6ca8','CONTIG':'#d98324','SEQ':'#b3302a','SIM':'#5a5a5a'}
an=json.load(open(H+'b1_analysis_v2_main.json')); an.update(json.load(open(H+'b1_analysis_b1b_excl.json')))
DES=['INT1','INT1r','INT2','INT2r','INT5','CONTIG10','SEQ_gap']
# Fig 1: predicted vs observed
fig,ax=plt.subplots(1,2,figsize=(6.8,3.2))
x=np.linspace(0,1,50)
for a in ax: a.fill_between(x,np.clip(x-0.10,0,1),np.clip(x+0.10,0,1),color='#e6e6e6',lw=0); a.plot(x,x,color='k',lw=0.6)
for des in DES:
    k='INT' if des.startswith('INT') else ('CONTIG' if des.startswith('CONTIG') else 'SEQ')
    e=[v[des]['mwu_0'] for bm in an.values() for v in bm.values()]; p=[v[des]['pred'] for bm in an.values() for v in bm.values()]
    ax[0].scatter(p,e,s=6,alpha=0.55,color=C[k],lw=0,label=k if des in ('INT1','CONTIG10','SEQ_gap') else None)
ax[0].set_xlabel('predicted FPR'); ax[0].set_ylabel('observed (replay) FPR'); ax[0].set_title('96 real traces, Mann–Whitney',fontsize=8); ax[0].legend(frameon=False,loc='upper center',bbox_to_anchor=(0.5,-0.22),ncol=3,fontsize=7)
rows=[]
for l in open(H+'SIM_MODEL_RESULT_raw.txt'):
    m=re.match(r'(\S+)\s+(\S+)\s+pred ([\d.]+) \| MWU ([\d.]+) Welch ([\d.]+)',l)
    if m: rows.append((m.group(1),float(m.group(3)),float(m.group(4))))
for lab,sel,col,mk in (('Gaussian AR(1)',lambda t:t.startswith('AR1('),'#1b6ca8','o'),('Student-t(3) AR(1)',lambda t:'-t3' in t,'#d98324','s'),('period-2',lambda t:t.startswith('P2'),'#b3302a','^')):
    rr=[r for r in rows if sel(r[0])]; ax[1].scatter([r[1] for r in rr],[r[2] for r in rr],s=8,color=col,marker=mk,lw=0,alpha=0.8,label=lab)
ax[1].set_xlabel('predicted FPR (true ACF)'); ax[1].set_ylabel('observed FPR'); ax[1].set_title('synthetic processes, Mann–Whitney',fontsize=8); ax[1].legend(frameon=False,loc='upper center',bbox_to_anchor=(0.5,-0.22),ncol=3,fontsize=7)
for a in ax: a.set_xlim(0,1); a.set_ylim(0,1); a.set_aspect('equal')
plt.tight_layout(); plt.savefig(OUT+'fig_pred_obs.pdf'); plt.close()
# Fig 2: decomposition (same test), values and 95% CI from B1d
lab=['SEQ-1proc\n(MWU)','SEQ-nproc\n(MWU)','INT1r\n(MWU)','INT1r\n(paired)']
sh=[56.2,36.9,1.9,3.7]; shci=[(47.5,65.0),(28.7,44.4),(0.0,3.7),(1.3,6.9)]; ex=[35.6,10.0,7.5,8.1]; exci=[(31.2,40.6),(5.6,14.4),(3.7,11.9),(3.7,13.1)]
fig,a=plt.subplots(figsize=(3.4,2.6)); w=0.38; xs=np.arange(4)
for off,vals,ci,lbl,col in ((-w/2,sh,shci,'shared node','#1b6ca8'),(w/2,ex,exci,'exclusive node','#d98324')):
    a.bar(xs+off,vals,width=w,color=col,label=lbl); a.errorbar(xs+off,vals,yerr=[[v-c[0] for v,c in zip(vals,ci)],[c[1]-v for v,c in zip(vals,ci)]],fmt='none',ecolor='k',lw=0.8,capsize=2)
    for i,v in enumerate(vals): a.text(xs[i]+off,ci[i][1]+1.2,f'{v:.0f}' if v>=10 else f'{v:.1f}',ha='center',fontsize=7)
a.set_xticks(xs); a.set_xticklabels(['SEQ-1proc\n(MWU)','SEQ-nproc\n(MWU)','INT1r\n(MWU)','INT1r\n(paired)'],fontsize=7.5); a.axhline(5,color='k',lw=0.6,ls=':')
a.set_ylabel('live A/A false-positive rate (%)',fontsize=8); a.legend(frameon=False,fontsize=7.5,loc='upper right'); a.set_ylim(0,72); a.tick_params(axis='y',labelsize=7.5)
plt.tight_layout(); plt.savefig(OUT+'fig_decomp.pdf'); plt.close()
# Fig 3: block size dose-response (medians per regime)
regs=[('Go, shared A',[0.9,3.0,10.4,25.2,59.6]),('Go, shared B',[1.3,2.1,9.0,25.2,59.0]),('Other, shared',[1.9,2.1,8.6,18.9,39.1]),('Other, exclusive',[1.5,2.1,5.7,12.3,19.6]),('Go, exclusive',[4.4,4.1,5.1,6.9,7.8])]
fig,ax=plt.subplots(figsize=(3.4,2.6)); xs=['INT1','INT2','INT5','CONTIG10','SEQ']
pal=['#b3302a','#d98324','#8a6bb0','#1b6ca8','#5a8a3a']; mk=['o','s','^','D','v']
for (n,v),c,m in zip(regs,pal,mk): ax.plot(range(5),v,marker=m,ms=3,lw=1,color=c,label=n)
ax.axhline(5,color='k',lw=0.5,ls=':'); ax.set_xticks(range(5)); ax.set_xticklabels(xs,rotation=20); ax.set_ylabel('median FPR (%)'); ax.set_xlabel('collection design (coarser →)'); ax.legend(frameon=False,fontsize=6.5)
plt.tight_layout(); plt.savefig(OUT+'fig_block.pdf'); plt.close(); print('figs done')
