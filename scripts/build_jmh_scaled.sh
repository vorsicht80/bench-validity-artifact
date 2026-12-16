#!/bin/bash
ulimit -c 0; cd ~/systems_pivot/bv0; D=$PWD/harness_dl; B=$PWD/hbuild; J=$HOME/.local/jdk-21-temurin/bin; CP=$D/jmh/jmh-core-1.37.jar:$D/jmh/jopt-simple-5.0.4.jar:$D/jmh/commons-math3-3.6.1.jar
rm -rf $B/jmh_classes_scaled; mkdir -p $B/jmh_classes_scaled; $J/javac -cp $CP:$D/jmh/jmh-generator-annprocess-1.37.jar -processorpath $D/jmh/jmh-generator-annprocess-1.37.jar:$CP -d $B/jmh_classes_scaled h_jmh/Kernels.java 2>&1 | head -5
$J/java -cp $B/jmh_classes_scaled:$CP org.openjdk.jmh.Main -l 2>&1 | tail -4
