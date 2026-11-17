#!/usr/bin/env julia

# Fast submit-time validation for dense RBM parameter files.  It intentionally
# uses only Base so it can run on a login node before the project is loaded.
length(ARGS) in (1, 2) || error("usage: check_rbm_file.jl RBM_FILE [COMPLEX=0|1]")
path = ARGS[1]
meta = path * ".meta"
complex = if length(ARGS) == 2
    lowercase(ARGS[2]) in ("1", "true", "yes", "on")
elseif isfile(meta)
    occursin(r"(?m)^COMPLEX=1\s*$", read(meta, String))
else
    false
end
T = complex ? ComplexF64 : Float64

isfile(path) || error("RBM file not found: $path")
bytes = filesize(path)
bytes > 0 || error("RBM file is empty: $path")
bytes % sizeof(T) == 0 || error("RBM file has $bytes bytes, not a whole number of $T values")

p = Vector{T}(undef, bytes ÷ sizeof(T))
read!(path, p)
all(isfinite, p) || error("RBM file contains NaN/Inf: $path")
println("RBM_OK values=$(length(p)) type=$T path=$path")
