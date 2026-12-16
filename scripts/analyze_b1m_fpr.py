import json,sys,numpy as np,collections
src=open('/path/to/bv0/analyze_b1_v2.py').read(); sys.argv=['x','R3_exclusive']
exec(src[:src.index("DES=['INT1'")])
for h in ('04','05','07','08'):
    rows=[json.loads(l) for l in open(f'/path/to/bv0/b1m_h_cpu{h}/raw.jsonl')]; rows=[r for r in rows if r['ok']]
    out=[]
    for d in ('SEQ_1proc','SEQ_nproc','INT1r'):
        g=collections.defaultdict(list)
        for r in rows:
            if r['design']==d and abs(r['effect']-1)<1e-9: g[r['kernel']].append(r)
        v=[]
        for k,l in g.items():
            l.sort(key=lambda r:r['round']); v.append(mwu_rej(np.array([r['A'] for r in l]),np.array([r['B'] for r in l]))[0])
        out.append(f'{d} {np.mean(v)*100:.1f}')
    print('cpu'+h,' | '.join(out))
