#include <benchmark/benchmark.h>
#include <vector>
#include <algorithm>
#include <unordered_map>
#include <string>
#include <cstring>
#include <random>
#include <numeric>
#include <unistd.h>
#include <cstdlib>
#ifndef SCALE
#define SCALE 1.0
#endif
static void gate(){ static int g=-1; if(g<0) g=getenv("BV_GATE")?1:0; if(!g) return; if(write(3,"R\n",2)!=2) _exit(3); char c; if(read(4,&c,1)!=1) _exit(4); }
static inline size_t SC(size_t n){ return (size_t)(n*(double)SCALE+0.5); }
static void K1_sum(benchmark::State& s){ gate(); std::vector<int> v(SC(1<<16)); std::iota(v.begin(),v.end(),0); for(auto _:s){ long t=0; for(int x:v)t+=x; benchmark::DoNotOptimize(t);} }
static void K2_sort(benchmark::State& s){ gate(); std::mt19937 g(1); std::vector<int> base(SC(10000)); for(auto&x:base)x=g(); for(auto _:s){ auto v=base; std::sort(v.begin(),v.end()); benchmark::DoNotOptimize(v.data()); } }
static void K3_hash(benchmark::State& s){ gate(); for(auto _:s){ std::unordered_map<int,int> m; for(int i=0;i<10000;i++)m[i*7]=i; long t=0; for(int i=0;i<10000;i++)t+=m[i*7]; benchmark::DoNotOptimize(t);} }
static void K4_string(benchmark::State& s){ gate(); for(auto _:s){ std::string r; for(size_t i=0;i<SC(2000);i++){ r+=std::to_string(i); r+=','; } benchmark::DoNotOptimize(r.data()); } }
static void K5_memcpy(benchmark::State& s){ gate(); std::vector<char> a(SC(1<<20),1),b(SC(1<<20)); for(auto _:s){ std::memcpy(b.data(),a.data(),a.size()); benchmark::DoNotOptimize(b.data()); benchmark::ClobberMemory(); } }
static void K6_chase(benchmark::State& s){ gate(); const int n=1<<17; std::vector<int> next(n); std::vector<int> p(n); std::iota(p.begin(),p.end(),0); std::mt19937 g(3); std::shuffle(p.begin(),p.end(),g); for(int i=0;i<n;i++)next[p[i]]=p[(i+1)%n]; for(auto _:s){ int x=0; for(int i=0;i<200000;i++)x=next[x]; benchmark::DoNotOptimize(x);} }
BENCHMARK(K1_sum); BENCHMARK(K2_sort); BENCHMARK(K3_hash); BENCHMARK(K4_string); BENCHMARK(K5_memcpy); BENCHMARK(K6_chase);
BENCHMARK_MAIN();
