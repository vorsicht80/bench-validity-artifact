#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; mkdir -p b1n_$1; numactl -H > b1n_$1/numa_map.txt; lscpu -e >> b1n_$1/numa_map.txt; echo host $(hostname) load $(cat /proc/loadavg) rounds $2; date
python3.11 run_b1n.py $1 $2 > b1n_$1.log 2>&1; echo rc=$? >> b1n_$1.log; tail -n 2 b1n_$1.log
