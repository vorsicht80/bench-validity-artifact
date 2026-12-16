#!/usr/bin/env python3.11
# B1i: 2x2 (order x process) factorial + pairing, one harness (gate build of the same kernels).
import os,sys,subprocess,json,random,time,select,fcntl
H=os.path.expanduser('~/systems_pivot/bv0'); B=f'{H}/hbuild'; regime=sys.argv[1]; ROUNDS=int(sys.argv[2])
OUT=f'{H}/b1n_{regime}'; os.makedirs(OUT,exist_ok=True)
env=dict(os.environ); env['LD_LIBRARY_PATH']=f'{B}/gb_inst/lib64:{B}/gb_inst/lib:/opt/rh/gcc-toolset-14/root/usr/lib64:'+env.get('LD_LIBRARY_PATH','')
K=['K1_sum','K2_sort','K4_string','K5_memcpy']; NIT={'K1_sum':11000,'K2_sort':230,'K4_string':4100,'K5_memcpy':1730}
EFF=[1.00]; CONDS=['unpinned','samenode','onecore','crossnode']; DESIGNS=['SEQ_1proc','SEQ_nproc','INT1r','INT1r_1proc']
def binary(side,eff):
    if side=='A': return f'{B}/gbg_1.00'
    return f'{B}/gbg_1.00_copy' if eff==1.00 else f'{B}/gbg_{eff:.2f}'
def prefix(side,cond):
    if cond=='unpinned': return []
    if cond=='samenode': return ['numactl','--cpunodebind=0','--membind=0']
    if cond=='onecore': return ['taskset','-c','0','numactl','--membind=0']
    n=0 if side=='A' else 1
    return ['numactl',f'--cpunodebind={n}',f'--membind={n}']
def cmd(bin_,k,reps,side='A',cond='unpinned'): return prefix(side,cond)+[bin_,f'--benchmark_filter=^{k}$',f'--benchmark_min_time={NIT[k]}x',f'--benchmark_repetitions={reps}','--benchmark_report_aggregates_only=false','--benchmark_format=json']
def parse(out): return [b['real_time'] for b in json.loads(out)['benchmarks'] if b.get('run_type')=='iteration']
def sample(bin_,k,reps=1,side='A',cond='unpinned'):
    r=subprocess.run(cmd(bin_,k,reps,side,cond),capture_output=True,text=True,env=env); return parse(r.stdout)
def mkpipe():
    a,b=os.pipe(); r=fcntl.fcntl(a,fcntl.F_DUPFD_CLOEXEC,100); w=fcntl.fcntl(b,fcntl.F_DUPFD_CLOEXEC,100); os.close(a); os.close(b); return r,w
class Gated:
    def __init__(s,bin_,k,side='A',cond='unpinned'):
        sr,sw=mkpipe(); gr,gw=mkpipe(); e=dict(env); e['BV_GATE']='1'
        s.p=subprocess.Popen(cmd(bin_,k,10,side,cond),stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=e,close_fds=False,preexec_fn=lambda:(os.dup2(sw,3),os.dup2(gr,4),os.set_inheritable(3,True),os.set_inheritable(4,True)))
        os.close(sw); os.close(gr); s.sr=sr; s.gw=gw; s.alive=True; s.wait_ready()
    def wait_ready(s):
        d=os.read(s.sr,2)
        if d==b'': s.alive=False
    def step(s):
        os.write(s.gw,b'g'); s.wait_ready()
    def finish(s):
        out=s.p.stdout.read().decode(); s.p.wait(); os.close(s.sr); os.close(s.gw); return parse(out)
rows=open(OUT+'/raw.jsonl','a'); print('host',os.uname().nodename,flush=True)
for rnd in range(ROUNDS):
    rng=random.Random(20261215+rnd); combos=[(d,e,c) for d in DESIGNS for e in EFF for c in CONDS]; rng.shuffle(combos); t_round=time.time()
    for design,eff,cond in combos:
        load=open('/proc/loadavg').read().split()[:3]; t0=time.time(); res={k:{'A':[],'B':[]} for k in K}
        if design=='SEQ_1proc':
            for side in ('A','B'):
                for k in K: res[k][side]=sample(binary(side,eff),k,10,side,cond)
        elif design=='SEQ_nproc':
            for side in ('A','B'):
                for k in K:
                    for _ in range(10): res[k][side]+=sample(binary(side,eff),k,1,side,cond)
        elif design=='INT1r':
            for _ in range(10):
                for k in K:
                    order=['A','B'] if rng.random()<0.5 else ['B','A']
                    for side in order: res[k][side]+=sample(binary(side,eff),k,1,side,cond)
        else:
            P={(side,k):Gated(binary(side,eff),k,side,cond) for side in ('A','B') for k in K}
            for _ in range(10):
                for k in K:
                    order=['A','B'] if rng.random()<0.5 else ['B','A']
                    for side in order: P[(side,k)].step()
            for (side,k),g in P.items(): res[k][side]=g.finish()
        for k in K: rows.write(json.dumps({'round':rnd,'design':design,'cond':cond,'effect':eff,'kernel':k,'A':res[k]['A'],'B':res[k]['B'],'ok':len(res[k]['A'])==10 and len(res[k]['B'])==10,'load':load,'host':os.uname().nodename,'secs':time.time()-t0})+'\n')
        rows.flush()
    print(f'round {rnd} done {time.time()-t_round:.0f}s load={open("/proc/loadavg").read().split()[:3]}',flush=True)
