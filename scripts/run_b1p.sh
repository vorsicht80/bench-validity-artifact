#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; echo host $(hostname) load $(cat /proc/loadavg) regime $1 rounds $2; lscpu | grep "Model name"; date
python3.11 run_b1p.py $1 $2 > b1p_$1.log 2>&1; echo rc=$? >> b1p_$1.log; tail -2 b1p_$1.log
