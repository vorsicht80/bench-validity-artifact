#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; python3.11 analyze_sens.py > sens_out.txt 2> sens_out.err; echo rc=$? >> sens_out.txt
