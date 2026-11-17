#!/bin/bash
# One-time: install ITensors / ITensorMPS into ./env (Julia 1.11 via juliaup, as for the PP-NQS runs).
cd "$(dirname "$0")"; export PATH=$HOME/.juliaup/bin:$PATH
julia +1.11 --project=env -e 'using Pkg; Pkg.instantiate(); Pkg.precompile(); using ITensors, ITensorMPS; println("ITensors ", pkgversion(ITensors), ", ITensorMPS ", pkgversion(ITensorMPS))'
