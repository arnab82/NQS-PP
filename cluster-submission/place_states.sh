#!/bin/bash
# place_states.sh -- install the trained states shipped in states/ into the run folders that the submit scripts use.
#   ./place_states.sh            (SS_BASE_DIR defaults to /N/slate/$USER/PP-NQS/ss-projected)
# states/ss_<L>x<L>_jp<J′>/ holds rbm_ss_<L>x<L>_jp<J′>_proj_a4_l4.{bin,sym,cur,irrep,done,log.csv}; they are copied to
# $SS_BASE_DIR/ss_<L>x<L>_jp<J′>/c4l4/. Existing files are not overwritten (cp -n); delete them first to replace.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="${SS_BASE_DIR:-/N/slate/$USER/PP-NQS/ss-projected}"
for d in "$HERE"/states/ss_*; do
    [ -d "$d" ] || continue
    dst="$BASE/$(basename "$d")/c4l4"; mkdir -p "$dst/logs"
    cp -n "$d"/* "$dst"/
    echo "$(basename "$d") -> $dst: $(ls "$dst" | grep -c '^rbm_') files"
done
