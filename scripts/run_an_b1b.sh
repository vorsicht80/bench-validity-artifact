#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; export TAG=$1; shift; python3.11 analyze_b1_v2.py "$@" > b1_analysis_$TAG.txt 2> b1_analysis_$TAG.err; echo rc=$? >> b1_analysis_$TAG.txt
