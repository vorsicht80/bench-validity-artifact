import pyperf, random
def k1_sum(loops):
    v=list(range(1<<14)); t0=pyperf.perf_counter()
    for _ in range(loops): sum(v)
    return pyperf.perf_counter()-t0
def k2_sort(loops):
    r=random.Random(1); base=[r.randrange(1<<30) for _ in range(10000)]; t0=pyperf.perf_counter()
    for _ in range(loops): sorted(base)
    return pyperf.perf_counter()-t0
def k3_hash(loops):
    t0=pyperf.perf_counter()
    for _ in range(loops):
        m={}
        for i in range(10000): m[i*7]=i
        t=0
        for i in range(10000): t+=m[i*7]
    return pyperf.perf_counter()-t0
def k4_string(loops):
    t0=pyperf.perf_counter()
    for _ in range(loops):
        parts=[]
        for i in range(2000): parts.append(str(i))
        ','.join(parts)
    return pyperf.perf_counter()-t0
def k5_memcpy(loops):
    a=bytearray(1<<20); b=bytearray(1<<20); t0=pyperf.perf_counter()
    for _ in range(loops): b[:]=a
    return pyperf.perf_counter()-t0
def k6_chase(loops):
    n=1<<15; p=list(range(n)); random.Random(3).shuffle(p); nxt=[0]*n
    for i in range(n): nxt[p[i]]=p[(i+1)%n]
    t0=pyperf.perf_counter()
    for _ in range(loops):
        x=0
        for _ in range(20000): x=nxt[x]
    return pyperf.perf_counter()-t0
if __name__=='__main__':
    import os; k=os.environ['PYPERF_KERNEL']; r=pyperf.Runner(); r.bench_time_func(k,globals()[k],inner_loops=1)
