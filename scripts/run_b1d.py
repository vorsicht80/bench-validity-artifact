#!/usr/bin/env python3.11
import os,sys,subprocess,json,random,time
H=os.path.expanduser('~/systems_pivot/bv0'); B=f'{H}/hbuild'; regime=sys.argv[1]; ROUNDS=int(sys.argv[2])
OUT=f'{H}/b1d_{regime}'; os.makedirs(OUT,exist_ok=True)
env=dict(os.environ); env['LD_LIBRARY_PATH']=f'{B}/gb_inst/lib64:{B}/gb_inst/lib:/opt/rh/gcc-toolset-14/root/usr/lib64:'+env.get('LD_LIBRARY_PATH','')
K=['K1_sum','K2_sort','K4_string','K5_memcpy']; EFF=[1.00,1.02,1.05]; DESIGNS=['SEQ_1proc','SEQ_nproc','INT1r']
def binary(side,eff):
    if side=='A': return f'{B}/gbs_1.00'
    return f'{B}/gbs_1.00_copy' if eff==1.00 else f'{B}/gbs_{eff:.2f}'
def sample(bin_,k,reps=1):
    r=subprocess.run([bin_,f'--benchmark_filter=^{k}$','--benchmark_min_time=0.1s',f'--benchmark_repetitions={reps}','--benchmark_report_aggregates_only=false','--benchmark_format=json'],capture_output=True,text=True,env=env)
    return [b['real_time'] for b in json.loads(r.stdout)['benchmarks'] if b.get('run_type')=='iteration']
rows=open(OUT+'/raw.jsonl','a'); print('host',os.uname().nodename,flush=True)
for rnd in range(ROUNDS):
    rng=random.Random(20261214+rnd); combos=[(d,e) for d in DESIGNS for e in EFF]; rng.shuffle(combos); t_round=time.time()
    for design,eff in combos:
        load=open('/proc/loadavg').read().split()[:3]; t0=time.time(); res={k:{'A':[],'B':[]} for k in K}
        if design=='SEQ_1proc':
            for side in ('A','B'):
                for k in K: res[k][side]=sample(binary(side,eff),k,10)
        elif design=='SEQ_nproc':
            for side in ('A','B'):
                for k in K:
                    for _ in range(10): res[k][side]+=sample(binary(side,eff),k,1)
        else:
            for _ in range(10):
                for k in K:
                    order=['A','B'] if (design=='INT1' or rng.random()<0.5) else ['B','A']
                    for side in order: res[k][side]+=sample(binary(side,eff),k,1)
        for k in K: rows.write(json.dumps({'round':rnd,'design':design,'effect':eff,'kernel':k,'A':res[k]['A'],'B':res[k]['B'],'ok':len(res[k]['A'])==10 and len(res[k]['B'])==10,'load':load,'host':os.uname().nodename,'secs':time.time()-t0})+'\n')
        rows.flush()
    print(f'round {rnd} done {time.time()-t_round:.0f}s load={open("/proc/loadavg").read().split()[:3]}',flush=True)
