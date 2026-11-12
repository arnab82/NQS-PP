#!/bin/bash
# code/ is the canonical source. This copies the library files into cluster-submission/ (the self-contained package that
# is rsynced to Quartz / Big Red 200), so the two never diverge. test/check_package_sync.sh verifies it.
set -euo pipefail
C="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; P="$C/../cluster-submission"
cp "$C"/{nqs_core.jl,projected.jl,pairproduct.jl,train_projected.jl,check_projected.jl,train_jp_path.sh} "$P/"
cp "$C"/env/{Project.toml,Manifest.toml,setup_env.sh} "$P/env/"
for f in "$C"/cluster/*; do cp "$f" "$P/cluster/"; done
cp "$C/tools/sse_bilayer.jl" "$P/bilayer_tools/"
mkdir -p "$P/qmc"; cp "$C"/qmc/{vb_pp_qmc.jl,test_fast_kernel_4x4.jl} "$P/qmc/"   # PP-QMC (cluster/pp_qmc_contract.jl includes ../qmc/)
echo "synced code/ -> cluster-submission/"
# package copy of the pair-product contraction test (paths relative to the package root)
sed -e 's|joinpath(ROOT, "code", "cluster", |joinpath(ROOT, "cluster", |g' -e 's|joinpath(ROOT, "code", "projected.jl")|joinpath(ROOT, "projected.jl")|' \
    -e 's|julia --project=code/env -t 4 test/test_pp_contraction_4x4.jl|julia --project=env -t 4 smoke_test/test_pp_contraction_4x4.jl   (~5 min)|' \
    "$C/../test/test_pp_contraction_4x4.jl" > "$P/smoke_test/test_pp_contraction_4x4.jl"
# package copy of the spin-parity test (paths relative to the package root)
sed -e 's|joinpath(ROOT, "code", "cluster", |joinpath(ROOT, "cluster", |g' -e 's|joinpath(ROOT, "code", "projected.jl")|joinpath(ROOT, "projected.jl")|' \
    "$C/../test/test_spin_parity.jl" > "$P/smoke_test/test_spin_parity.jl"
