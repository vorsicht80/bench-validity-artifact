#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; python3.11 analyze_b1d.py > b1d_analysis.txt 2> b1d_analysis.err; echo rc=$? >> b1d_analysis.txt
