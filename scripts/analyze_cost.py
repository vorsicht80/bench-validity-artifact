import json,collections,numpy as np
H='/path/to/bv0/'
out=[]
for reg in ('shared','excl'):
    rows=[json.loads(l) for l in open(f'{H}b1i_{reg}/raw.jsonl')]
    g=collections.defaultdict(dict)
    for r in rows: g[(r['design'],r['effect'],r['round'])]=r['secs']   # same secs for 4 kernel rows of a combo
    for d in ['SEQ_1proc','SEQ_nproc','INT1r','INT1r_1proc']:
        v=np.array([x for (dd,e,rd),x in g.items() if dd==d and e==1.0])
        print(f'{reg:7s} {d:12s} median {np.median(v):6.2f} s  IQR [{np.percentile(v,25):.2f},{np.percentile(v,75):.2f}]  n={len(v)}')
