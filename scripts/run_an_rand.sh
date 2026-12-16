#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; python3.11 analyze_rand.py > rand_out.txt 2> rand_out.err; echo rc=$? >> rand_out.txt
