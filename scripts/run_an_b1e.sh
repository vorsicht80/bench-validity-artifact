#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; python3.11 analyze_b1e.py > b1e_analysis.txt 2> b1e_analysis.err; echo rc=$? >> b1e_analysis.txt
