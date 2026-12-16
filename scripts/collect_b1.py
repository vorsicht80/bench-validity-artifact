#!/usr/bin/env python3.11
import os,sys,subprocess,json,re,time
H=os.path.expanduser('~/systems_pivot/bv0'); G=os.path.expanduser('~/systems_pivot/g1_go')
regime=sys.argv[1]; OUT=f'{H}/b1_{regime}'; os.makedirs(OUT,exist_ok=True)
bench=json.load(open(f'{H}/out_full/benchmarks.json')); RX=re.compile(r'^Benchmark\S+\s+\d+\s+([\d.]+) ns/op')
meta={'host':os.uname().nodename,'regime':regime,'start':time.time(),'load_start':open('/proc/loadavg').read().split()[:3]}
for pkg,name in bench:
    t0=time.time(); r=subprocess.run([f'{H}/out_full/bin/{pkg}_A.test',f'-test.bench=^{name}$','-test.benchtime=100ms','-test.count=1200','-test.cpu=1','-test.run=^$'],capture_output=True,text=True)
    v=[float(m.group(1)) for l in r.stdout.splitlines() if (m:=RX.match(l))]
    json.dump({'pkg':pkg,'bench':name,'samples':v,'secs':time.time()-t0,'load':open('/proc/loadavg').read().split()[:3]},open(f'{OUT}/{pkg}__{name}.json','w'))
    print(regime,pkg,name,len(v),f'{time.time()-t0:.0f}s',flush=True)
meta['end']=time.time(); json.dump(meta,open(f'{OUT}/meta.json','w'))
