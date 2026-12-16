#!/usr/bin/env python3.11
import os,sys,subprocess,json,random,time,tempfile
H=os.path.expanduser('~/systems_pivot/bv0'); B=f'{H}/hbuild'; regime=sys.argv[1]; ROUNDS=int(sys.argv[2])
OUT=f'{H}/b1h_{regime}'; os.makedirs(OUT,exist_ok=True)
J=os.path.expanduser('~/.local/jdk-21-temurin/bin/java'); JC=f'{H}/harness_dl/jmh'
CP=f'{B}/jmh_classes_scaled:{JC}/jmh-core-1.37.jar:{JC}/jopt-simple-5.0.4.jar:{JC}/commons-math3-3.6.1.jar'
K=['k2_sort','k4_string','k5_memcpy']; EFF=[1.00,1.05]; DESIGNS=['SEQ_1proc','SEQ_nproc','INT1r']
def sample(scale,k,n):
    tmp=tempfile.mktemp(suffix='.json')
    r=subprocess.run([J,'-cp',CP,'org.openjdk.jmh.Main','-f','1','-wi','5','-w','200ms','-i',str(n),'-r','100ms','-bm','avgt','-tu','ns','-rf','json','-rff',tmp,'-jvmArgsAppend',f'-Dbv.scale={scale}',f'^bv.Kernels.{k}$'],capture_output=True,text=True)
    try: d=json.load(open(tmp)); os.remove(tmp); return d[0]['primaryMetric']['rawData'][0]
    except Exception as ex: print('SAMPLE FAIL',k,scale,r.stderr[-200:],flush=True); return []
def scale_of(side,eff): return 1.0 if side=='A' else eff
rows=open(OUT+'/raw.jsonl','a'); print('host',os.uname().nodename,flush=True)
for rnd in range(ROUNDS):
    rng=random.Random(20261215+rnd); combos=[(d,e) for d in DESIGNS for e in EFF]; rng.shuffle(combos); t_round=time.time()
    for design,eff in combos:
        load=open('/proc/loadavg').read().split()[:3]; t0=time.time(); res={k:{'A':[],'B':[]} for k in K}
        if design=='SEQ_1proc':
            for side in ('A','B'):
                for k in K: res[k][side]=sample(scale_of(side,eff),k,10)
        elif design=='SEQ_nproc':
            for side in ('A','B'):
                for k in K:
                    for _ in range(10): res[k][side]+=sample(scale_of(side,eff),k,1)
        else:
            for _ in range(10):
                for k in K:
                    order=['A','B'] if rng.random()<0.5 else ['B','A']
                    for side in order: res[k][side]+=sample(scale_of(side,eff),k,1)
        for k in K: rows.write(json.dumps({'round':rnd,'design':design,'effect':eff,'kernel':k,'A':res[k]['A'],'B':res[k]['B'],'ok':len(res[k]['A'])==10 and len(res[k]['B'])==10,'load':load,'host':os.uname().nodename,'secs':time.time()-t0})+'\n')
        rows.flush()
    print(f'round {rnd} done {time.time()-t_round:.0f}s load={open("/proc/loadavg").read().split()[:3]}',flush=True)
