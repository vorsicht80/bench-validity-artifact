#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; B=$PWD/hbuild; export PATH=/opt/rh/gcc-toolset-14/root/usr/bin:$PATH; export LD_LIBRARY_PATH=/opt/rh/gcc-toolset-14/root/usr/lib64:/opt/rh/gcc-toolset-14/root/usr/lib:$LD_LIBRARY_PATH
for s in 1.00 1.01 1.02 1.05; do g++ -O2 -std=c++17 -pthread -DSCALE=$s -I$B/gb_inst/include h_gbench/kernels.cc -L$B/gb_inst/lib64 -L$B/gb_inst/lib -lbenchmark -o $B/gbs_$s || echo FAIL $s; done; cp $B/gbs_1.00 $B/gbs_1.00_copy; sha256sum $B/gbs_1.00 $B/gbs_1.00_copy | cut -c1-70; ls -la $B/gbs_*
