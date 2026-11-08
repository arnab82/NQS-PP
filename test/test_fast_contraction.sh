#!/bin/bash
# Fast projected contraction (orbit representatives + table ratios, PROJ_FAST=1) against the generic path (PROJ_FAST=0):
# identical at the representative sites (4×4 J1–J2: 6 orbits × 3 times = 18 site-times), other sites differ by noise.
set -euo pipefail
H="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; C="$H/code"; O="${TMPDIR:-/tmp}/nqspp_test_fast"; rm -rf "$O"; mkdir -p "$O"/{f0,f1}
ST="$H/local_4x4_checks/data/j1j2_J2_0.5/saved_proj_a4_l4_it550/rbm_j1j2_4x4_J2_0.5_proj_a4_s2"
export LATTICE=j1j2 LX=4 LY=4 J2=0.5 ALPHA=4 COMPLEX=1 PROJECTED=1 RBM_FILE="$ST.bin" OBSERVABLE=xtx PAULI_CUTOFF=1e-6 \
       WEIGHT_TRUNCATION=8 T_MAX=0.1 DT=0.05 N_SAMPLES=200 NCHAINS=4 RUN_LABEL=v
for f in 0 1; do PROJ_FAST=$f OUTDIR="$O/f$f" julia --project=$C/env -t 4 "$C/cluster/pp_nqs_fused.jl" > "$O/f$f.log" 2>&1; done
python3 -c "
import pandas as pd, numpy as np
a=pd.read_csv('$O/f0/nqs_corr_v_t1_s1.csv'); b=pd.read_csv('$O/f1/nqs_corr_v_t1_s1.csv')
d=np.abs((a.Re+1j*a.Im)-(b.Re+1j*b.Im)); n=(d<1e-10).sum()
print(f'fast vs generic: {n}/{len(d)} site-times identical (expect >= 18 of 48) ->', 'PASS' if n >= 18 else 'FAIL')"
