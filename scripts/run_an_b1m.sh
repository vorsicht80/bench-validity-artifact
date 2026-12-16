#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; python3.11 analyze_b1m.py > b1m_analysis.txt 2> b1m_analysis.err; python3.11 analyze_diffci.py > b1m_diffci.txt 2>> b1m_analysis.err
for h in 04 05 07 08; do sed "s#b1d_#b1m_h_cpu${h}#; s#_shared'#'#; s#REGS=\[.shared.,.excl.\]#REGS=['']#" analyze_b1d.py > /dev/null; done; echo rc=$? >> b1m_analysis.txt
