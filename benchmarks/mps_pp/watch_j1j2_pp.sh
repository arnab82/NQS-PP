#!/bin/bash
# emits one line per completed task file (7 times x 16 sites + header = 113 lines); after tasks 1 and 4 (both channels)
# runs the line analysis on the completed files only (copied to a snapshot folder).
shopt -s nullglob; cd /Users/arnab/arnab/workspace/NQS-PP-study/benchmarks/mps_pp; O=cmp4_j1j2_pp; seen=""; did=""
while true; do
  for f in $O/nqs_corr_*_j1j2_t1_s*.csv; do
    [ "$(wc -l < "$f")" -ge 113 ] || continue
    case " $seen " in *" $f "*) ;; *) seen="$seen $f"; echo "complete: $(basename $f)";; esac
  done
  for l in $O/ppnqs_*.log; do grep -qE "ERROR|LoadError" "$l" && { echo "ERROR in $l"; exit 1; }; done
  for n in 1 4 8; do
    case " $did " in *" $n "*) continue;; esac
    ok=1; for k in $(seq 1 $n); do for ch in xtx ztz; do f=$O/nqs_corr_${ch}_j1j2_t1_s$k.csv; [ -f $f ] && [ "$(wc -l < $f)" -ge 113 ] || ok=0; done; done
    if [ $ok = 1 ]; then
      did="$did $n"; S=${O}_snap$n; rm -rf $S; mkdir -p $S
      for k in $(seq 1 $n); do cp $O/nqs_corr_*_j1j2_t1_s$k.csv $S/; done
      echo "== analysis with $n task(s) per channel ($((2000*n)) samples):"
      SYS=j1j2 STAR=1 MPS=none NQSDIR=$PWD/$S ACCOUT=acc_j1j2_pp_n$n python3 accuracy_4x4.py 2>&1 | tail -9
      [ $n = 8 ] && exit 0
    fi
  done
  sleep 60
done
