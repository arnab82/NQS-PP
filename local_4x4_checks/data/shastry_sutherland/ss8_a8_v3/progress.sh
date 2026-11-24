#!/bin/bash
# progress.sh -- one-line status per run of the local 8x8 Shastry-Sutherland alpha = 8 continuation (v3) (log E and varE are totals in Pauli
# units: divided by N = 64 here). Usage: bash progress.sh      (or: watch -n 300 bash progress.sh)
cd "$(dirname "${BASH_SOURCE[0]}")"
printf "%-5s %6s %10s %7s %6s %6s %7s %7s %6s\n" "J'/J" iter "E/N" "var/N" "S2" acc "s/iter" reverts ETA
for j in 0.72 0.80; do
  log="rbm_ss_8x8_jp${j}_proj_a8_l4.log.csv"; out="train_jp${j}.out"
  [ -f "$log" ] || { echo "$j: no log yet"; continue; }
  s=$(grep 'E/N =' "$out" | tail -1 | grep -o '[0-9.]*s$' | tr -d s)
  rv=$(grep -c REVERT "$out"); er=$(grep -ci 'error\|nan' "$out")
  tail -1 "$log" | awk -F, -v j="$j" -v s="${s:-0}" -v rv="$rv" -v er="$er" '{
      eta = (500 - $1) * s; h = int(eta / 3600); m = int((eta - 3600 * h) / 60)
      printf "%-5s %6d %10.4f %7.3f %6.2f %6.2f %7.1f %7d %3dh%02dm%s\n", j, $1, $2/64, $4/64, $6, $5, s, rv, h, m, (er > 0 ? "  ERRORS/NaN in .out!" : "") }'
done
echo "old alpha-4 (last-100 medians): 0.72 E/N -1.56718 var/N 0.147 S2 0.110, 239 reverts; 0.80 E/N -1.78123 var/N 0.144 S2 0.095, 129 reverts"
pgrep -f train_projected.jl >/dev/null && echo "training processes: running" || echo "training processes: NOT running"
