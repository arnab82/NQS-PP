# PSD-Prony rank 1 and 2 on the TFIM 30×30 rerun C(k, t) (extq.csv data rows), windows t ≤ 0.30 / 0.40 / 0.50, every k on
# the Γ–X–M–Γ path. Dominant pole and its weight fraction per fit. Input for tfim30_extraction.py (four-method test).
include(joinpath(ENV["PSD_PRONY_DIR"], "src", "PSDProny.jl")); using .PSDProny, Printf
D = joinpath(@__DIR__, "..", "PP-NQS-TFIM-rerun__tfim_30x30_g3.044", "completed_raw_csv")
lines = readlines(joinpath(D, "tfim_30x30_g3.044_extq.csv")); h = split(lines[1], ','); c = Dict(String(x) => i for (i, x) in enumerate(h))
data = Dict{Tuple{Int,Int},Vector{Tuple{Float64,ComplexF64}}}(); L = 30
for l in lines[2:end]
    p = split(l, ','); (p[c["rank"]] == "1" && p[c["data"]] == "1") || continue
    m = round(Int, parse(Float64, p[c["kx"]]) * L / 2π); n = round(Int, parse(Float64, p[c["ky"]]) * L / 2π)
    push!(get!(data, (m, n), Tuple{Float64,ComplexF64}[]), (parse(Float64, p[c["time"]]), complex(parse(Float64, p[c["Re"]]), parse(Float64, p[c["Im"]]))))
end
path = vcat([(m, 0) for m in 0:15], [(15, n) for n in 1:15], [(m, m) for m in 14:-1:1])
open(joinpath(D, "tfim30_psd_windows.csv"), "w") do io
    println(io, "m,n,tmax,rank,omega,weight_frac")
    for (m, n) in path
        s = sort(data[(m, n)]); ts = first.(s); y = last.(s); dt = ts[2] - ts[1]
        for T in (0.3, 0.4, 0.5), rk in (1, 2)
            k = count(t -> t <= T + 1e-9, ts); f = psd_prony(y[1:k]; dt = dt, rank = rk, enforce_f0 = real(y[1]) > 0)
            i = argmax(f.weights); @printf(io, "%d,%d,%.2f,%d,%.6f,%.4f\n", m, n, T, rk, f.frequencies[i], f.weights[i] / sum(f.weights))
        end
    end
end
println("wrote ", joinpath(D, "tfim30_psd_windows.csv"))
