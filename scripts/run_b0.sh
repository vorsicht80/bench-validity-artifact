#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; R=${1:-60}; O=${2:-out_full}; echo host $(hostname) load $(cat /proc/loadavg); lscpu | grep -E "Model name|^CPU\(s\)"; date
python3.11 run_b0.py $R $O > $O.log 2>&1; echo rc=$? >> $O.log; tail -3 $O.log
