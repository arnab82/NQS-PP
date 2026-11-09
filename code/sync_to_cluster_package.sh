#!/bin/bash
# code/ is the canonical source. This copies the library files into cluster-submission/ (the self-contained package that
# is rsynced to Quartz / Big Red 200), so the two never diverge. test/check_package_sync.sh verifies it.
set -euo pipefail
C="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; P="$C/../cluster-submission"
cp "$C"/{nqs_core.jl,projected.jl,pairproduct.jl,train_projected.jl,check_projected.jl} "$P/"
cp "$C"/env/{Project.toml,Manifest.toml,setup_env.sh} "$P/env/"
for f in "$C"/cluster/*; do cp "$f" "$P/cluster/"; done
cp "$C/tools/sse_bilayer.jl" "$P/bilayer_tools/"
echo "synced code/ -> cluster-submission/"
