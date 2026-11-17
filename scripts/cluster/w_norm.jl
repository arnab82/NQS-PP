#=
w_norm.jl -- Hilbert–Schmidt norm of saved Pauli-propagated operators W(t), per time step, and its split by Pauli weight.

Rotations are unitary in the HS norm, so with W(0) = σ^a_c the retained norm Σ|c_S|² equals 1 minus all the weight the
truncation has discarded up to t. The weight split shows how much of the operator sits at the weight cap (a leading
indicator that the cap is about to cut).

    julia w_norm.jl <out.csv> <W dir> [<W dir> ...]
Reads every W_<label>_t<step>.bin in each directory (streamed in blocks; memory ~100 MB), writes one row per file:
    dir,label,step,t,n_terms,norm,w0,w1,...,w16      (wK = Σ|c|² over strings of Pauli weight K)
TMAX=0.30 skips later steps (reads only their header). No packages needed. File format: see pauli_w_io.jl ("PPW1" | N | word bytes | n | t | z[n] | x[n] | c[n]).
=#
const BLOCK = 1 << 22
const TMAX = parse(Float64, get(ENV, "TMAX", "Inf"))   # skip steps with t > TMAX (header read only)

function wnorm(path)
    open(path, "r") do io
        String(read(io, 4)) == "PPW1" || error("$path: not a PPW1 file")
        N = read(io, Int64); wb = read(io, Int64); n = read(io, Int64); t = read(io, Float64)
        wb % 8 == 0 || error("$path: word bytes $wb")
        k = wb ÷ 8                                   # each string = k little-endian UInt64 words (UInt64/128/256/...)
        h = position(io); oz = h; ox = h + n * wb; oc = ox + n * wb
        nb = min(BLOCK, max(n, 1))
        zb = Vector{UInt64}(undef, k * nb); xb = similar(zb); cb = Vector{ComplexF64}(undef, nb)
        byw = zeros(Float64, 17); tot = 0.0
        for s in 0:BLOCK:n-1
            m = min(BLOCK, n - s)
            seek(io, oz + s * wb); read!(io, view(zb, 1:k*m))
            seek(io, ox + s * wb); read!(io, view(xb, 1:k*m))
            seek(io, oc + s * 16); read!(io, view(cb, 1:m))
            @inbounds for e in 1:m
                a = abs2(cb[e]); tot += a
                w = 0; for j in (e - 1) * k + 1:e * k; w += count_ones(xb[j] | zb[j]); end
                byw[min(w, 16) + 1] += a
            end
        end
        return t, n, tot, byw
    end
end

function main()
    length(ARGS) >= 2 || error("usage: julia w_norm.jl <out.csv> <W dir> ...")
    out = ARGS[1]; mkpath(dirname(abspath(out)))
    open(out, "w") do f
        println(f, "dir,label,step,t,n_terms,norm,", join(("w$k" for k in 0:16), ","))
        for d in ARGS[2:end]
            files = filter(x -> occursin(r"^W_.*_t\d+\.bin$", x), readdir(d))
            for fn in sort(files, by = x -> (replace(x, r"_t\d+\.bin$" => ""), parse(Int, match(r"_t(\d+)\.bin$", x)[1])))
                m = match(r"^W_(.*)_t(\d+)\.bin$", fn)
                local t, n, tot, byw
                try                                                    # a file can vanish or be half-written
                    th = open(io -> (skip(io, 4 + 3 * 8); read(io, Float64)), joinpath(d, fn))   # header t only
                    th > TMAX + 1e-9 && continue                                              # protocol: t ≤ TMAX
                    t, n, tot, byw = wnorm(joinpath(d, fn))
                catch err
                    println(stderr, "SKIP ", joinpath(d, fn), ": ", sprint(showerror, err)); continue
                end
                println(f, d, ",", m[1], ",", m[2], ",", round(t, digits = 4), ",", n, ",", tot, ",", join(byw, ","))
                flush(f)
                println(stderr, rpad(m[1], 44), " t = ", round(t, digits = 3), "  n = ", n, "  norm = ", round(tot, digits = 6))
            end
        end
    end
end
main()
