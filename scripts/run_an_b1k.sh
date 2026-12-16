#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; sed 's#b1d_#b1k_#g; s#REGS=\[.shared.,.excl.\]#REGS=["shared"]#' analyze_b1d.py > analyze_b1k.py; python3.11 analyze_b1k.py > b1k_analysis.txt 2> b1k_analysis.err; python3.11 analyze_diffci.py > b1k_diffci.txt 2>> b1k_analysis.err; echo rc=$? >> b1k_analysis.txt
