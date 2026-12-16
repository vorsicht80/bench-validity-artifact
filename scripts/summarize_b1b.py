import json,sys,numpy as np
tag=sys.argv[1]; d=json.load(open(f'/path/to/bv0/b1_analysis_{tag}.json'))
DES=['INT1','INT2','INT5','CONTIG10','SEQ_gap']
for reg,bm in d.items():
    print('==',reg)
    for h in ('gbench','jmh','pyperf'):
        ks={k:v for k,v in bm.items() if k.startswith(h+'/')}
        if not ks: continue
        c=0;o=0; row=[]
        for des in DES:
            e=np.array([v[des]['mwu_0'] for v in ks.values()]); p=np.array([v[des]['pred'] for v in ks.values()]); w=np.abs(e-p)<=.10; c+=len(e); o+=w.sum(); row.append(f'{des} {np.median(e):.3f}')
        ordered=all(np.median([v[a]['mwu_0'] for v in ks.values()])<=np.median([v[b]['mwu_0'] for v in ks.values()])+0.01 for a,b in zip(DES[:-1],DES[1:]))
        pf=np.array([v['INT1']['pair_0'] for v in ks.values()]); p2=np.array([v['INT1']['pair_0.02'] for v in ks.values()])
        print(f' {h}: median tau {np.median([v["tau"] for v in ks.values()]):.1f} | median MWU FPR: '+' '.join(row)+f' | ordering holds (+-1pt): {ordered} | model within10pt {o}/{c}={o/c:.2f} | INT1 paired FPR median {np.median(pf):.3f}, power@2% median {np.median(p2):.2f}')
        for k,v in ks.items(): print('    ',k.split('/')[1],'tau %.1f'%v['tau'],' '.join(f"{des}:{v[des]['mwu_0']:.2f}/{v[des]['pred']:.2f}" for des in DES),'| INT1 paired %.3f'%v['INT1']['pair_0'])
