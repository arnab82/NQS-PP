#!/bin/bash
# refit_j1j2_pp.sh -- 4x4 J1-J2 J2 = 0.5 (alpha 8 x pair product) accuracy fit with every COMPLETE task per channel (t = 0.30 reached),
# channels averaged over their own tasks (user 2026-11-23: recheck every 3 h while tasks 9-16 run).
# Output: acc_j1j2_pp_x<nx>z<nz>/acc_summary.txt and one line appended to refit_j1j2_pp.log
cd "$(dirname "$0")"; C=cmp4_j1j2_pp
sel() { ch=$1; for k in $(seq 1 16); do f=$C/nqs_corr_${ch}_j1j2_t1_s$k.csv
  [ -f $f ] && python3 -c "import pandas as pd,sys; sys.exit(0 if pd.read_csv('$f',usecols=['time']).time.max()>0.299 else 1)" && echo $k; done; }
X=$(sel xtx); Z=$(sel ztz); nx=$(echo $X | wc -w | tr -d ' '); nz=$(echo $Z | wc -w | tr -d ' ')
d=sel_j1j2_pp_x${nx}z${nz}; rm -rf $d; mkdir $d
for k in $X; do ln -s ../$C/nqs_corr_xtx_j1j2_t1_s$k.csv $d/; done; for k in $Z; do ln -s ../$C/nqs_corr_ztz_j1j2_t1_s$k.csv $d/; done
SYS=j1j2 MPS=none NQSDIR=$PWD/$d ACCOUT=$PWD/acc_j1j2_pp_x${nx}z${nz} python3 accuracy_4x4.py > /dev/null 2>&1
L=$(grep "(π/2,0)" acc_j1j2_pp_x${nx}z${nz}/acc_summary.txt); M=$(grep "max |ω - exact|" acc_j1j2_pp_x${nx}z${nz}/acc_summary.txt)
echo "$(date '+%a %H:%M')  xx $nx ($((nx*2000))) zz $nz ($((nz*2000)))  |$L|$M" | tee -a refit_j1j2_pp.log
cat acc_j1j2_pp_x${nx}z${nz}/acc_summary.txt
