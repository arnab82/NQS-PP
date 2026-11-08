#!/bin/bash
# Propagate once + load (pp_propagate_save.jl, pp_nqs_fused.jl W_DIR) must equal live propagation inside the chunk:
# 4×4 J1–J2 projected state, xtx, 1e-6 + w8, t ≤ 0.2, same samples. Prints the max difference (expect 0).
set -euo pipefail
H="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; C="$H/code"; O="${TMPDIR:-/tmp}/nqspp_test_saveload"; rm -rf "$O"; mkdir -p "$O"/{live,load,W}
ST="$H/local_4x4_checks/data/j1j2_J2_0.5/saved_proj_a4_l4_it550/rbm_j1j2_4x4_J2_0.5_proj_a4_s2"
export LATTICE=j1j2 LX=4 LY=4 J2=0.5 ALPHA=4 COMPLEX=1 PROJECTED=1 RBM_FILE="$ST.bin" OBSERVABLE=xtx PAULI_CUTOFF=1e-6 \
       WEIGHT_TRUNCATION=8 T_MAX=0.2 DT=0.05 N_SAMPLES=200 NCHAINS=4 RESAMPLE=1 RUN_LABEL=v
J="julia --project=$C/env -t 4"
OUTDIR="$O/live" $J "$C/cluster/pp_nqs_fused.jl" > "$O/live.log" 2>&1
W_DIR="$O/W" RUN_LABEL=xtx_test $J "$C/cluster/pp_propagate_save.jl" > "$O/prop.log" 2>&1
OUTDIR="$O/load" W_DIR="$O/W" W_LABEL=xtx_test $J "$C/cluster/pp_nqs_fused.jl" > "$O/load.log" 2>&1
python3 -c "
import pandas as pd, numpy as np
a=pd.read_csv('$O/live/nqs_corr_v_t1_s1.csv'); b=pd.read_csv('$O/load/nqs_corr_v_t1_s1.csv')
d=np.abs((a.Re+1j*a.Im)-(b.Re+1j*b.Im)).max(); ok = d < 1e-12 and (a.n_groups.values==b.n_groups.values).all()
print(f'save/load vs live: max |diff| {d:.1e}, groups equal {(a.n_groups.values==b.n_groups.values).all()} ->', 'PASS' if ok else 'FAIL')"
