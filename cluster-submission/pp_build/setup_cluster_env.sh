#!/bin/bash
#
# Run once on the cluster from this folder:
#   ./setup_cluster_env.sh
#
# Optional local checkout, if the cluster should avoid GitHub downloads:
#   PAULI_OPERATORS_PATH=/path/to/PauliOperators.jl ./setup_cluster_env.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

export JULIAENV="${JULIAENV:-$SCRIPT_DIR}"
export PAULI_OPERATORS_URL="${PAULI_OPERATORS_URL:-https://github.com/arnab82/PauliOperators.jl.git}"
export PAULI_OPERATORS_REV="${PAULI_OPERATORS_REV:-main}"

module reset 2>/dev/null || true
export PATH="$HOME/.juliaup/bin:$PATH"

if julia +1.11 --version >/dev/null 2>&1; then
    JULIA_RUN=(julia +1.11)
else
    JULIA_RUN=(julia)
fi

echo "Using Julia project: $JULIAENV"
echo "Project files will be written in: $SCRIPT_DIR"

"${JULIA_RUN[@]}" --project="$JULIAENV" -e '
using Pkg

Pkg.add(["ITensors", "ITensorMPS", "JLD2"])

pauli_path = get(ENV, "PAULI_OPERATORS_PATH", "")
if !isempty(pauli_path)
    Pkg.develop(PackageSpec(path=pauli_path))
else
    Pkg.add(PackageSpec(url=ENV["PAULI_OPERATORS_URL"], rev=ENV["PAULI_OPERATORS_REV"]))
end

Pkg.resolve()
Pkg.instantiate()
Pkg.precompile()
'

"${JULIA_RUN[@]}" --project="$JULIAENV" -e '
using ITensorMPS
using ITensors
using JLD2
using PauliOperators
@assert isdefined(PauliOperators, :WeightDampedTruncation) "PauliOperators lacks WeightDampedTruncation"
println("PauliOperators loaded from: ", pathof(PauliOperators))
println("Cluster environment is ready.")
'
