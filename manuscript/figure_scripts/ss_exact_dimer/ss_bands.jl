#!/usr/bin/env julia
#=
ss_bands.jl -- Shastry–Sutherland bands from the cluster PP-NQS correlators (source site 1, channels xtx / ztz).
The other three sites of the cell are rebuilt by symmetry: for each basis site s an operation π (point group ∘ cell
translation) with π(1) = s gives C^(s)_{π(j)}(t) = C^(1)_j(t) (projected, symmetric state; spatial operations do not act
on the spin). Physical structure factor on the L×L site grid q = 2π(m, n)/L (extended zone of the square site lattice):
    S(q,t) = (1/4) Σ_s Σ_j e^{iq·(r_j − r_s)} C^(s)_j(t),   C_iso = (2 C^xx + C^zz)/3.
PSD-Prony rank 1 and 2 on t ≤ T (T = 0.3, 0.35, 0.4; data dt 0.05), frequencies in J (dimer coupling; Pauli ω / 4).
    julia --project=<NQS-PP> ss_bands.jl <L> <J′> <xtx csv> <ztz csv> <out prefix> [exact]
"exact": the inputs are the dimer_exact_*_{x,z}.csv files of dimer_pp_exact.jl (columns xx_re/zz_re …).
Writes <prefix>_sq.csv (m, n, t, Re, Im), <prefix>_poles.csv (m, n, T, rank, ω, weight).
=#
using PauliNQS, PauliOperators, LinearAlgebra, Random, Printf, Statistics
using PauliNQS.PSDProny, Printf
L = parse(Int, ARGS[1]); jp = parse(Float64, ARGS[2]); fx, fz, out = ARGS[3], ARGS[4], ARGS[5]
exact = length(ARGS) > 5 && ARGS[6] == "exact"
l = shastry_sutherland(L ÷ 2, L ÷ 2; J = 1.0, Jp = jp, prior = jp < 0.7 ? :dimer : :neel); N = l.N
perms = best_point_group(l)
function load(f, col)
    C = Dict{Float64,Vector{ComplexF64}}()
    lines = readlines(f); h = split(lines[1], ','); c = Dict(String(x) => i for (i, x) in enumerate(h))
    for ln in lines[2:end]
        p = split(ln, ','); t = round(parse(Float64, p[c["time"]]), digits = 6); j = parse(Int, p[c["site"]])
        re, im_ = exact ? (p[c[col * "_re"]], p[c[col * "_im"]]) : (p[c["Re"]], p[c["Im"]])
        get!(() -> zeros(ComplexF64, N), C, t)[j] = complex(parse(Float64, re), parse(Float64, im_))
    end
    ts = sort(collect(keys(C))); ts, [C[t] for t in ts]
end
ts, Cx = load(fx, "xx"); _, Cz = load(fz, "zz"); dt = ts[2] - ts[1]
Ci = [(2 .* Cx[k] .+ Cz[k]) ./ 3 for k in eachindex(ts)]
# operation π with π(1) = s for each basis site s of cell (1,1)
ops = Dict{Int,Vector{Int}}()
for g in perms, tr in l.trans
    π = [tr[g[q]] for q in 1:N]; s = π[1]
    (l.cell[s] == (1, 1)) && !haskey(ops, s) && (ops[s] = π)
end
length(ops) == l.m || error("found operations for $(length(ops)) of $(l.m) basis sites")
pos = l.pos
Sq(q) = [begin
             acc = 0.0im
             for (s, π) in ops, j in 1:N
                 # C^(s)_{π(j)} = C^(1)_j
                 r = pos[π[j]] .- pos[s]; acc += cis(q[1] * r[1] + q[2] * r[2]) * Ci[k][j]
             end
             acc / l.m
         end for k in eachindex(ts)]
open(out * "_sq.csv", "w") do io1; open(out * "_poles.csv", "w") do io2
    println(io1, "m,n,t,Re,Im"); println(io2, "m,n,T,rank,omega_J,weight")
    for n in 0:L-1, m in 0:L-1
        q = (2π * m / L, 2π * n / L); s = Sq(q)
        for (k, t) in enumerate(ts); @printf(io1, "%d,%d,%.4f,%.8e,%.8e\n", m, n, t, real(s[k]), imag(s[k])); end
        abs(s[1]) < 1e-6 && continue
        for T in (0.3, 0.35, 0.4), rk in (1, 2)
            nT = count(t -> t <= T + 1e-9, ts); nT < 4 && continue
            f = try psd_prony(s[1:nT]; dt = dt, rank = rk, enforce_f0 = real(s[1]) > 0) catch; nothing end
            f === nothing && continue                     # S(q) ≈ 0 up to noise (e.g. the dimer state at some q): no line
            for (w, a) in zip(f.frequencies, f.weights); @printf(io2, "%d,%d,%.2f,%d,%.6f,%.6e\n", m, n, T, rk, w / 4, a); end
        end
    end
end; end
println("wrote ", out, "_sq.csv, ", out, "_poles.csv  (t ≤ ", ts[end], ", ", length(ts), " times, ", length(ops), " sources by symmetry)")
