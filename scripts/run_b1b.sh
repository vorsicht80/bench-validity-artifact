#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; echo host $(hostname) load $(cat /proc/loadavg) regime $1 N $2; lscpu | grep -E "Model name"; date
export PATH=/opt/rh/gcc-toolset-14/root/usr/bin:$PATH
python3.11 collect_b1b.py $1 $2 $3 > b1b_$1.log 2>&1; echo rc=$? >> b1b_$1.log; tail -20 b1b_$1.log
