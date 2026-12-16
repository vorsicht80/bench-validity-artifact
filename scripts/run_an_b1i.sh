#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; python3.11 analyze_b1i.py > b1i_analysis.txt 2> b1i_analysis.err; python3.11 analyze_diffci.py > b1i_diffci.txt 2>> b1i_analysis.err; echo rc=$? >> b1i_analysis.txt
