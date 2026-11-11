#!/bin/bash
# train_jp_path.sh -- coupling path J′ = 0 → 1 on the anisotropic triangular lattice (LATTICE=triangular_aniso), one
# train_projected.jl run per J′, each warm-started from the previous one's filters (INIT_SYM; INIT_JAS with JASTROW=1).
# J′ = 0 is the square lattice, where the Marshall prior (PRIOR=neel, fixed along the path) is the exact sign; the
# complex RBM deforms it step by step instead of finding the frustrated sign from a random start.
#   LX=6 LY=6 JP_LIST="0 0.2 0.4 0.6 0.8 0.9 1.0" ITERS_STEP=200 ITERS_FIRST=400 DIR=<out dir> \
#     ALPHA=4 S2_LAMBDA=4 N_SAMPLES=3000 THREADS=5 ./train_jp_path.sh
# Every other train_projected.jl variable (ALPHA, S2_LAMBDA, JASTROW, ELOC_CLIP, ...) passes through the environment.
# Steps whose <stem>.done exists are skipped, so the script can be restarted. E_REF is set only for J′ = 1 (E_REF_1).
# Stems: $DIR/tri_aniso_<LX>x<LY>_jp<J′>.
# Chain side: PATH_VAR=J1 PRIOR=chain JP=1 steps J (bonds a1, a2) over JP_LIST instead, from decoupled chains along a1 − a2
# (J = 0, chain Marshall sign exact) to J = 1; stems ..._j<J>. On 6×4 the J′ path from the square side crosses a level
# between J′ = 0.94 and 0.96 (exact overlap 0.23), so the triangular point is not on its branch.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
: "${LX:=6}" "${LY:=$LX}" "${JP_LIST:=0 0.2 0.4 0.6 0.8 0.9 1.0}" "${ITERS_STEP:=200}" "${ITERS_FIRST:=400}" "${THREADS:=4}"
: "${DIR:?set DIR}"; mkdir -p "$DIR"
export LATTICE=triangular_aniso LX LY COMPLEX="${COMPLEX:-1}" PRIOR="${PRIOR:-neel}"
PATH_VAR="${PATH_VAR:-JP}"; case "$PATH_VAR" in JP) tag=jp ;; J1) tag=j; export JP="${JP:-1.0}" ;; *) echo "PATH_VAR must be JP or J1"; exit 1 ;; esac
JULIA="${JULIA:-julia}"; prev=""
for jp in $JP_LIST; do
    stem="$DIR/tri_aniso_${LX}x${LY}_${tag}${jp}"
    if [ -f "$stem.done" ]; then echo "$PATH_VAR=$jp done ($stem)"; prev="$stem"; continue; fi
    iters=$ITERS_STEP; [ -z "$prev" ] && iters=$ITERS_FIRST
    init=(); [ -n "$prev" ] && init=(INIT_SYM="$prev.sym")
    [ -n "$prev" ] && [ "${JASTROW:-0}" = 1 ] && [ -f "$prev.jas" ] && init+=(INIT_JAS="$prev.jas")
    eref=(); [ "$jp" = "1" ] || [ "$jp" = "1.0" ] && [ -n "${E_REF_1:-}" ] && eref=(E_REF="$E_REF_1")
    echo "$PATH_VAR=$jp: $iters iterations${prev:+, warm start from $prev}"
    env "$PATH_VAR=$jp" ITERS="$iters" OUT="$stem" ${init[@]+"${init[@]}"} ${eref[@]+"${eref[@]}"} \
        "$JULIA" --project="$HERE/env" -t "$THREADS" "$HERE/train_projected.jl" > "$stem.out" 2>&1
    grep -E '^EXACT|^FINAL|best' "$stem.out" | tail -2 || true
    prev="$stem"
done
