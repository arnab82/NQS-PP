#!/bin/bash
# Compile every part of the manuscript; each .tex is a standalone document (no \input).
# theory_main, theory_appendix and results_discussion refer to each other through xr-hyper (\externaldocument),
# so they are compiled in rounds until those references settle. Figures: figures/ (copied from
# PP-Dynamics/NQS/protocol_bands; refresh with REFRESH_FIGS=1).
cd "$(dirname "$0")"; export PATH=/Library/TeX/texbin:$PATH
parts="theory_main introduction results_discussion results_appendix"
if [ "${REFRESH_FIGS:-0}" = 1 ]; then
  for f in $(grep -ho 'includegraphics\[[^]]*\]{[^}]*}' results_discussion.tex | sed 's/.*{//; s/}//' | sort -u); do
    mkdir -p figures/$(dirname $f); cp ../../PP-Dynamics/NQS/protocol_bands/$f figures/$f; done
fi
run() { pdflatex -interaction=nonstopmode "$1.tex" >/dev/null 2>&1; }
for p in $parts; do run $p; bibtex $p >/dev/null 2>&1; done
for round in 1 2; do for p in $parts outline; do run $p; done; done
for p in $parts outline; do
  printf '%-20s %3s pages  errors %s  undefined refs %s\n' $p "$(pdfinfo $p.pdf 2>/dev/null | awk '/Pages/{print $2}')" \
    "$(grep -c '^! ' $p.log)" "$(grep -c 'Reference.*undefined' $p.log)"
done
