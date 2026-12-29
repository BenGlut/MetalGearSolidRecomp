#!/bin/bash
# sample_top.sh <sample.txt>: the main thread's branches that hold 8 % of the samples or more, and the busiest functions.
sed -n '/Main Thread/,/Thread_[0-9]*: overlay\|Thread_[0-9]*: psx-dbg-io/p' "$1" | awk '{ if (match($0, /[0-9]+ /)) { n = substr($0, RSTART, RLENGTH) + 0; if (!all) all = n; if (n >= all * 0.08) { line = $0; sub(/  \(in [^)]*\)/, "", line); sub(/ *\+ [0-9,]+ *.*$/, "", line); print substr(line, 1, 200) } } }' | head -60
sed -n '/Sort by top of stack/,/Binary Images/p' "$1" | head -28 | cut -c1-160
