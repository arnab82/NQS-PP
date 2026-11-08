#!/bin/bash
# One-time setup of the Julia environment for the PP-NQS cluster jobs (run on a login node).
#   cd env && ./setup_env.sh
# Pins PauliOperators to nmayhall/PauliOperators.jl commit df3430bd (branch "bitint": SparsePauliVector,
# evolve!, truncate!, Coeff/WeightTruncation), the version the PP-NQS results were produced with.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$HOME/.juliaup/bin:$PATH"
if julia +1.11 --version >/dev/null 2>&1; then JULIA=(julia +1.11); else JULIA=(julia); fi
"${JULIA[@]}" --project="$HERE" -e 'using Pkg; Pkg.instantiate(); Pkg.precompile()
using PauliOperators
@assert isdefined(PauliOperators, :SparsePauliVector) && isdefined(PauliOperators, :WeightTruncation)
println("PauliOperators ", pkgversion(PauliOperators), " from ", pathof(PauliOperators))
println("PP-NQS environment ready: JULIAENV=", ENV["PWD"])'
