#!/usr/bin/env python3.11
import os,sys,subprocess,random,re,time,json,shutil
H=os.path.expanduser('~/systems_pivot/bv0'); G=os.path.expanduser('~/systems_pivot/g1_go')
env=dict(os.environ); env.update(GOROOT=G+'/go',PATH=G+'/go/bin:'+os.environ['PATH'],GOCACHE=G+'/gocache',GOTOOLCHAIN='local',GOFLAGS='-mod=mod',GOPATH=G+'/gopath')
ROUNDS=int(sys.argv[1]); OUT=H+'/'+sys.argv[2]; os.makedirs(OUT+'/bin',exist_ok=True)
PK=['strconv','sort','strings','bytes','math/big']; BEXC=re.compile(r'Parallel|Concurrent|Contended|Pool|Chan')
bench=[]
for p in PK:
    n=p.replace('/','_'); b=f'{OUT}/bin/{n}.test'
    if not os.path.exists(b):
        r=subprocess.run(f'cd {G}/go/src && go test -c -o {b} ./{p}',shell=True,env=env,capture_output=True,text=True)
        if r.returncode: print('BUILD FAIL',p,r.stderr[-300:]); sys.exit(1)
    shutil.copy(b,f'{OUT}/bin/{n}_A.test'); shutil.copy(b,f'{OUT}/bin/{n}_B.test')
    names=[x for x in subprocess.run([b,'-test.list','Benchmark.*'],capture_output=True,text=True).stdout.split() if x.startswith('Benchmark') and '/' not in x and not BEXC.search(x)]
    got=0
    for x in names:
        r=subprocess.run([b,f'-test.bench=^{x}$','-test.benchtime=100ms','-test.count=1','-test.cpu=1','-test.run=^$'],capture_output=True,text=True,env=env)
        if len([l for l in r.stdout.splitlines() if l.startswith('Benchmark')])==1:   # exactly one result line (no sub-benchmarks)
            bench.append((n,x)); got+=1
        if got==4: break
print('host',os.uname().nodename,'benchmarks',len(bench),flush=True); json.dump(bench,open(OUT+'/benchmarks.json','w'))
RX=re.compile(r'^Benchmark\S+\s+\d+\s+([\d.]+) ns/op')
def sample(pkg,name,ver,count=1):
    r=subprocess.run([f'{OUT}/bin/{pkg}_{ver}.test',f'-test.bench=^{name}$','-test.benchtime=100ms',f'-test.count={count}','-test.cpu=1','-test.run=^$'],capture_output=True,text=True,env=env)
    v=[float(m.group(1)) for l in r.stdout.splitlines() if (m:=RX.match(l))]
    return v
rng=random.Random(20261214); rows=open(OUT+'/raw.jsonl','a')
for rnd in range(ROUNDS):
    for design in ('SEQ','INT'):
        load=open('/proc/loadavg').read().split()[:3]; t0=time.time(); res={}; bad=0
        if design=='SEQ':
            for ver in ('A','B'):
                for pkg,name in bench:
                    v=sample(pkg,name,ver,10); res.setdefault((pkg,name),{})[ver]=v
        else:
            for pkg,name in bench: res[(pkg,name)]={'A':[],'B':[]}
            for k in range(10):
                for pkg,name in bench:
                    order=['A','B'] if rng.random()<0.5 else ['B','A']
                    for ver in order: res[(pkg,name)][ver]+=sample(pkg,name,ver,1)
        for (pkg,name),d in res.items():
            ok=len(d['A'])==10 and len(d['B'])==10
            if not ok: bad+=1
            rows.write(json.dumps({'round':rnd,'design':design,'pkg':pkg,'bench':name,'A':d['A'],'B':d['B'],'ok':ok,'load':load,'host':os.uname().nodename,'t0':t0,'secs':time.time()-t0})+'\n')
        rows.flush(); print(f'round {rnd} {design} load={load} secs={time.time()-t0:.0f} bad={bad}',flush=True)
