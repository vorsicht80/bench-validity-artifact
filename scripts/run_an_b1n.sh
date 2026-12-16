#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; python3.11 analyze_b1n.py > b1n_analysis.txt 2> b1n_analysis.err; echo rc=$? >> b1n_analysis.txt
