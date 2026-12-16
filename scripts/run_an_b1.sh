#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; python3.11 analyze_b1.py > b1_analysis.txt 2> b1_analysis.err; echo rc=$? >> b1_analysis.txt
