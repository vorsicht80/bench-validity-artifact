import json,sys,numpy as np,collections
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])
H='/path/to/bv0/'; r2=np.random.default_rng(17); K=['K1_sum','K2_sort','K4_string','K5_memcpy']
for reg in ('shared','excl'):
    rows=[json.loads(l) for l in open(f'{H}b1p_{reg}/raw.jsonl')]; rows=[r for r in rows if r['ok']]; rej={}
    for d in ('SEQ_1proc','SEQ_1proc_fix','SEQ_nproc','SEQ_nproc_fix'):
        g=collections.defaultdict(list)
        for r in rows:
            if r['design']==d: g[r['kernel']].append(r)
        for k,l in g.items():
            l.sort(key=lambda r:r['round']); v=mwu_rej(np.array([r['A'] for r in l]),np.array([r['B'] for r in l]))[0].astype(float)
            for r,x in zip(l,v): rej[(d,r['round'],k)]=x
    rds=sorted({r['round'] for r in rows}); P=lambda d: np.array([np.mean([rej[(d,rd,k)] for k in K]) for rd in rds])
    x=(P('SEQ_1proc')-P('SEQ_nproc'))-(P('SEQ_1proc_fix')-P('SEQ_nproc_fix')); b=[x[r2.integers(0,len(x),len(x))].mean() for _ in range(5000)]
    print(f'{reg}: calibration x process interaction {x.mean()*100:+.1f} [{np.percentile(b,2.5)*100:+.1f},{np.percentile(b,97.5)*100:+.1f}]')
print('== A/A sign check, INT1r rejected comparisons (MWU), added data sets')
tot=[0,0]
for dr in ('b1c_shared','b1c_excl','b1k_shared','b1m_h_cpu04','b1m_h_cpu05','b1m_h_cpu07','b1m_h_cpu08'):
    rows=[json.loads(l) for l in open(H+dr+'/raw.jsonl')]; rows=[r for r in rows if r['ok'] and r['design']=='INT1r' and abs(r['effect']-1)<1e-9]
    g=collections.defaultdict(list)
    for r in rows: g[r['kernel']].append(r)
    nrej=0; nslow=0; allslow=[]
    for k,l in g.items():
        l.sort(key=lambda r:r['round']); XA=np.array([r['A'] for r in l]); XB=np.array([r['B'] for r in l]); rj=mwu_rej(XA,XB)[0]; sl=XB.mean(1)>XA.mean(1)
        nrej+=int(rj.sum()); nslow+=int((rj&sl).sum()); allslow+=list(sl)
    tot[0]+=nrej; tot[1]+=nslow; print(f'  {dr:14s} rejected {nrej}, B slower in {nslow}; B slower in {np.mean(allslow)*100:.0f}% of all comparisons')
print('  total rejected',tot[0],'B slower',tot[1])
