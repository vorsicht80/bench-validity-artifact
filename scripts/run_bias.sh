#!/bin/bash
cd ~/systems_pivot/bv0; python3.11 bias_b1.py > bias_b1.txt 2>&1; echo rc=$? >> bias_b1.txt
