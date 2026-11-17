#!/bin/bash
cd "$(dirname "$0")"
for a in "square 6 0 xtx" "square 6 0 ztz" "j1j2 6 0.5 xtx" "j1j2 6 0.5 ztz"; do
  set -- $a; THREADS=4 ./propagate.sh $1 $2 $3 $4 0.25 > W/log_${1}6_$4.txt 2>&1
done
echo ALLDONE > W/prop6_done
