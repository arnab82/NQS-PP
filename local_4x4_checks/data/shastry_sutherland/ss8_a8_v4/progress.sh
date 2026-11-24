#!/bin/bash
# progress.sh -- one line per v4 run (log E and varE are totals in Pauli units: divided by N here). Usage: bash progress.sh
cd "$(dirname "${BASH_SOURCE[0]}")"
printf "%-28s %6s %10s %8s %6s %6s %7s %8s %9s %8s\n" run iter "E/N" "var/N" S2 acc "s/iter" reverts reanchors ETA
for log in rbm_*.log.csv; do
  [ -f "$log" ] || { echo "no logs yet"; break; }
  stem=${log%.log.csv}; out="train_${stem}.out"; N=64; IT=1500; case "$stem" in *6x6*) N=36; IT=800 ;; esac
  s=$(grep 'E/N =' "$out" | tail -1 | grep -o '[0-9.]*s$' | tr -d s); rv=$(grep -c REVERT "$out"); ra=$(grep -c REANCHOR "$out"); er=$(grep -ci 'error\|nan' "$out")
  tail -1 "$log" | awk -F, -v n="$stem" -v N="$N" -v IT="$IT" -v s="${s:-0}" -v rv="$rv" -v ra="$ra" -v er="$er" '{
      eta = (IT - $1) * s; h = int(eta / 3600); m = int((eta - 3600 * h) / 60)
      printf "%-28s %6d %10.4f %8.3f %6.2f %6.2f %7.1f %8d %9d %3dh%02dm%s\n", substr(n, 5), $1, $2/N, $4/N, $6, $5, s, rv, ra, h, m, (er > 0 ? "  ERRORS/NaN!" : "") }'
done
echo "refs: 6x6 0.72 DMRG -1.59716; short-chain-trained states sampled with long chains: 8x8 0.72 -1.440, 0.80 -1.67; 6x6 0.72 -1.387, 0.80 -1.758"
pgrep -f train_projected.jl >/dev/null && echo "training processes: running" || echo "training processes: NOT running"
