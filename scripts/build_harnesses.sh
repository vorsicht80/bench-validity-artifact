#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; D=$PWD/harness_dl; B=$PWD/hbuild; mkdir -p $B; echo host $(hostname) $(date)
export PATH=/opt/rh/gcc-toolset-14/root/usr/bin:$PATH; export LD_LIBRARY_PATH=/opt/rh/gcc-toolset-14/root/usr/lib64:/opt/rh/gcc-toolset-14/root/usr/lib:$LD_LIBRARY_PATH
# Google Benchmark
mkdir -p $B/gb_src && tar xzf $D/gbench/benchmark-v1.10.0.tar.gz -C $B/gb_src --strip-components=1 --no-same-owner
mkdir -p $B/gb_build && ( cd $B/gb_build && cmake ../gb_src -DCMAKE_BUILD_TYPE=Release -DBENCHMARK_ENABLE_TESTING=OFF -DBENCHMARK_ENABLE_GTEST_TESTS=OFF -DCMAKE_INSTALL_PREFIX=$B/gb_inst > cmake.log 2>&1 && make -j4 > make.log 2>&1 && make install > inst.log 2>&1 ); echo gb rc=$?
g++ -O2 -std=c++17 -pthread -I$B/gb_inst/include h_gbench/kernels.cc -L$B/gb_inst/lib64 -L$B/gb_inst/lib -lbenchmark -o $B/gb_kernels 2>&1 | head -5; ls -la $B/gb_kernels
# JMH
J=/usr/lib/jvm/java-21-openjdk-21.0.13.0.9-2.1.el8_10.x86_64/bin; CP=$D/jmh/jmh-core-1.37.jar:$D/jmh/jopt-simple-5.0.4.jar:$D/jmh/commons-math3-3.6.1.jar
mkdir -p $B/jmh_classes && $J/javac -cp $CP:$D/jmh/jmh-generator-annprocess-1.37.jar -processorpath $D/jmh/jmh-generator-annprocess-1.37.jar:$CP -d $B/jmh_classes h_jmh/Kernels.java 2>&1 | head -5; ls $B/jmh_classes/META-INF 2>/dev/null
$J/java -version 2>&1 | head -1
