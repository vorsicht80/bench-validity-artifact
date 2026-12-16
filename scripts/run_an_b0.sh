#!/bin/bash
cd ~/systems_pivot/bv0; python3.11 analyze_b0.py $1 > $1_analysis.txt 2>&1; echo rc=$? >> $1_analysis.txt
