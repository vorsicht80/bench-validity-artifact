#!/usr/bin/env python3.11
import os,sys,subprocess,json,time,tempfile
H=os.path.expanduser('~/systems_pivot/bv0'); regime=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 1200
only=sys.argv[3].split(',') if len(sys.argv)>3 else None
OUT=f'{H}/b1_{regime}'; os.makedirs(OUT,exist_ok=True); B=f'{H}/hbuild'; J=os.path.expanduser('~/.local/jdk-21-temurin/bin/java')
JC=f'{H}/harness_dl/jmh'; CP=f'{B}/jmh_classes:{JC}/jmh-core-1.37.jar:{JC}/jopt-simple-5.0.4.jar:{JC}/commons-math3-3.6.1.jar'
env=dict(os.environ); env['LD_LIBRARY_PATH']=f'{B}/gb_inst/lib64:{B}/gb_inst/lib:/opt/rh/gcc-toolset-14/root/usr/lib64:'+env.get('LD_LIBRARY_PATH','')
meta={'host':os.uname().nodename,'regime':regime,'start':time.time(),'load_start':open('/proc/loadavg').read().split()[:3],'N':N}
K=['k1_sum','k2_sort','k3_hash','k4_string','k5_memcpy','k6_chase']
def run(h,k):
    if h=='gbench':
        kk=k.replace('k','K',1); kk={'K1_sum':'K1_sum','K2_sort':'K2_sort','K3_hash':'K3_hash','K4_string':'K4_string','K5_memcpy':'K5_memcpy','K6_chase':'K6_chase'}[kk]
        r=subprocess.run([f'{B}/gb_kernels',f'--benchmark_filter=^{kk}$','--benchmark_min_time=0.1s',f'--benchmark_repetitions={N}','--benchmark_report_aggregates_only=false','--benchmark_format=json'],capture_output=True,text=True,env=env)
        d=json.loads(r.stdout); return [b['real_time'] for b in d['benchmarks'] if b.get('run_type')=='iteration']
    if h=='jmh':
        tmp=tempfile.mktemp(suffix='.json'); r=subprocess.run([J,'-cp',CP,'org.openjdk.jmh.Main','-f','1','-wi','10','-w','1s','-i',str(N),'-r','100ms','-bm','avgt','-tu','ns','-rf','json','-rff',tmp,f'^bv.Kernels.{k}$'],capture_output=True,text=True)
        d=json.load(open(tmp)); os.remove(tmp); return d[0]['primaryMetric']['rawData'][0]
    if h=='pyperf':
        tmp=tempfile.mktemp(suffix='.json'); e=dict(os.environ); e['PYTHONPATH']=f'{H}/harness_dl/pyperf'; e['PYPERF_KERNEL']=k
        r=subprocess.run(['python3.11',f'{H}/h_pyperf/kernels.py','--inherit-environ','PYTHONPATH,PYPERF_KERNEL','--processes','1','--values',str(N),'--warmups','1','-o',tmp],capture_output=True,text=True,env=e)
        if r.returncode: print('pyperf fail',k,r.stderr[-300:],flush=True); return []
        d=json.load(open(tmp)); os.remove(tmp); vals=[v for run in d['benchmarks'][0]['runs'] for v in run.get('values',[])]
        return [v*1e9 for v in vals[-N:]]
for h in ('gbench','jmh','pyperf'):
    for k in K:
        if only and f'{h}:{k}' not in only: continue
        t0=time.time()
        try: v=run(h,k)
        except Exception as ex: print('FAIL',h,k,repr(ex)[:200],flush=True); v=[]
        json.dump({'pkg':h,'bench':k,'samples':v,'secs':time.time()-t0,'load':open('/proc/loadavg').read().split()[:3]},open(f'{OUT}/{h}__{k}.json','w'))
        print(regime,h,k,len(v),f'{time.time()-t0:.0f}s','median %.1f'%(sorted(v)[len(v)//2] if v else -1),flush=True)
meta['end']=time.time(); json.dump(meta,open(f'{OUT}/meta.json','w'))
