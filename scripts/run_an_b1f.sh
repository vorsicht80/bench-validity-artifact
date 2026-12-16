#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; python3.11 analyze_b1_fast.py > b1_analysis_fast.txt 2> b1_analysis_fast.err; echo rc=$? >> b1_analysis_fast.txt
