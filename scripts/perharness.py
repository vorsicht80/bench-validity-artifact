import json,numpy as np
H='/path/to/bv0/'
an=json.load(open(H+'b1_analysis_v2_main.json')); an.update(json.load(open(H+'b1_analysis_b1b_excl.json')))
DES=['INT1','INT2','INT5','CONTIG10','SEQ_gap']
for reg in ['B1b_shared','B1b_excl']:
    for h in ('gbench','jmh','pyperf'):
        ks={k:v for k,v in an[reg].items() if k.startswith(h+'/')}
        print(reg,h,len(ks),' '.join('%s %.1f'%(d,100*np.median([v[d]['mwu_0'] for v in ks.values()])) for d in DES),'| tau %.0f'%np.median([v['tau'] for v in ks.values()]),'| INT1r paired median %.1f max %.1f'%(100*np.median([v['INT1r']['pair_0'] for v in ks.values()]),100*max(v['INT1r']['pair_0'] for v in ks.values())))
