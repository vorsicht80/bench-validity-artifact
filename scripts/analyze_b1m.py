#!/usr/bin/env python3.11
import json,numpy as np
for h in ('04','05','07','08'):
    rows=[json.loads(l) for l in open(f'/path/to/bv0/b1m_h_cpu{h}/raw.jsonl')]
    v=[float(r['load'][0]) for r in rows]; print(f'cpu{h}: rows {len(rows)} invalid {sum(not r["ok"] for r in rows)} load1 {min(v):.1f}-{max(v):.1f} median {np.median(v):.1f}')
