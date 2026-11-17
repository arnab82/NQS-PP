#!/usr/bin/env julia
#=
channel_scan.jl -- PSD-Prony window × rank scan of the symmetry channels written by lattice_post.jl (<TAG>_signals.csv).
    julia channel_scan.jl <label> <signals.csv> [SIGNALS=Cminus,Cplus] [TMAXS=0.2,...,0.6] [RANKS=1,2,3,4] [UNIT=4] > scan.csv
Output: label,signal,kx,tmax,npts,rank,omega_dom,w_dom,omega_low,w_low,rel_residual   (ω/J = ω_Pauli/UNIT;
"low" = lowest-frequency pole with ≥ 10 % of the weight; fits with a negative-frequency pole are flagged by omega_low < 0)
=#
include(joinpath(get(ENV, "PSD_PRONY_DIR", "/Users/arnab/arnab/workspace/PSD-Prony"), "src", "PSDProny.jl")); using .PSDProny
using Printf
kv(k, d) = (i = findfirst(a -> startswith(a, k * "="), ARGS); i === nothing ? d : split(ARGS[i], "=", limit = 2)[2])
label, f = ARGS[1], ARGS[2]
sigs = split(kv("SIGNALS", "Cminus,Cplus"), ',')
tmaxs = parse.(Float64, split(kv("TMAXS", "0.2,0.25,0.3,0.35,0.4,0.45,0.5,0.55,0.6"), ','))
ranks = parse.(Int, split(kv("RANKS", "1,2,3,4"), ',')); U = parse(Float64, kv("UNIT", "4"))
D = Dict{Tuple{String,Float64,Float64},Vector{Tuple{Float64,ComplexF64}}}()
for l in readlines(f)[2:end]
    p = split(l, ','); p[1] in sigs || continue
    push!(get!(D, (String(p[1]), parse(Float64, p[2]), parse(Float64, p[3])), []), (parse(Float64, p[4]), complex(parse(Float64, p[5]), parse(Float64, p[6]))))
end
println("label,signal,kx,ky,tmax,npts,rank,omega_dom,w_dom,omega_low,w_low,rel_residual")
for key in sort(collect(keys(D)))
    v = sort(D[key]); ts = first.(v); s = last.(v); dt = ts[2] - ts[1]
    for T in tmaxs
        T > ts[end] + 1e-9 && continue
        n = count(t -> t <= T + 1e-9, ts); x = s[1:n]
        for rk in ranks
            rk >= n ÷ 2 && continue
            m = try psd_prony(x; dt = dt, rank = rk, enforce_f0 = real(x[1]) > 0) catch; nothing end
            m === nothing && continue
            W = sum(m.weights); W <= 0 && continue
            id = argmax(m.weights); ok = findall(w -> w >= 0.1W, m.weights); il = ok[argmin(m.frequencies[ok])]
            fit = extend_signal(m, n); res = sqrt(sum(abs2, fit .- x) / sum(abs2, x))
            @printf("%s,%s,%.6f,%.6f,%.3f,%d,%d,%.5f,%.4f,%.5f,%.4f,%.3e\n", label, key[1], key[2], key[3], T, n, rk,
                    m.frequencies[id] / U, m.weights[id] / W, m.frequencies[il] / U, m.weights[il] / W, res)
        end
    end
end
