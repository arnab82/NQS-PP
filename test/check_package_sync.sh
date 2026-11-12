#!/bin/bash
# code/ is canonical; cluster-submission/ must carry identical library files (run code/sync_to_cluster_package.sh).
H="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; bad=0
for f in nqs_core.jl projected.jl pairproduct.jl train_projected.jl check_projected.jl; do cmp -s "$H/code/$f" "$H/cluster-submission/$f" || { echo "differs: $f"; bad=1; }; done
for f in "$H"/code/cluster/*; do b=$(basename "$f"); cmp -s "$f" "$H/cluster-submission/cluster/$b" || { echo "differs: cluster/$b"; bad=1; }; done
for f in vb_pp_qmc.jl test_fast_kernel_4x4.jl; do cmp -s "$H/code/qmc/$f" "$H/cluster-submission/qmc/$f" || { echo "differs: qmc/$f"; bad=1; }; done
[ $bad = 0 ] && echo "package sync: PASS" || { echo "package sync: FAIL (run code/sync_to_cluster_package.sh)"; exit 1; }
