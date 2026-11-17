#!/usr/bin/env julia
#=
ss_long_window.jl -- Shastry–Sutherland 6×6, J′ = 0.63: window scan of the exact-dimer contraction (dimer_pp_exact.jl,
no sampling) run to t = 2.0 (Pauli time; 8/J) at four truncations (1e-4 + w8, 1e-5 + w6, 1e-5 + w8; 1e-6 + w8 as far as it has run).
S(q,t) on the Γ–X–M–Γ path as in ss_methods_signals.jl (C_iso, four sources of the cell by symmetry); PSD-Prony
rank 2 and 3 for t_max = 0.4 … 2.0. Pencil / FDM / tables / figures: ss_long_window.py.
    julia --project=<NQS-PP> -t 8 ss_long_window.jl
Writes analysis/long/<cut>_signals.csv (L,kidx,m,n,t,Re,Im) and <cut>_psd_poles.csv (L,kidx,m,n,tmax,rank,pole,omega,weight; ω Pauli).
=#
using PauliNQS, PauliOperators, LinearAlgebra, Random, Printf, Statistics
using PauliNQS.PSDProny, Printf, Base.Threads
const H = @__DIR__; const OUT = joinpath(H, "analysis", "long"); mkpath(OUT)
const SRC = joinpath(H, "..", "incoming_20261111", "ss-projected", "ss_6x6_jp0.63", "long_t2.0")
const TMAX = (0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0); const DT = 0.05; const L = 6; const JP = 0.63
sspath(L) = (h = L ÷ 2; vcat([(m, 0) for m in 0:h], [(h, n) for n in 1:h], [(m, m) for m in h-1:-1:1]))
function load(f, col, N)
    lines = readlines(f); h = split(lines[1], ','); c = Dict(String(x) => i for (i, x) in enumerate(h)); C = Dict{Float64,Vector{ComplexF64}}()
    for ln in lines[2:end]
        p = split(ln, ','); t = round(parse(Float64, p[c["time"]]), digits = 6); j = parse(Int, p[c["site"]])
        get!(() -> zeros(ComplexF64, N), C, t)[j] = complex(parse(Float64, p[c[col*"_re"]]), parse(Float64, p[c[col*"_im"]]))
    end
    ts = sort(collect(keys(C))); ts, permutedims(reduce(hcat, [C[t] for t in ts]))
end
l = shastry_sutherland(L ÷ 2, L ÷ 2; J = 1.0, Jp = JP, prior = :neel); N = l.N; perms = best_point_group(l)
ops = Dict{Int,Vector{Int}}()
for g in perms, tr in l.trans
    P = [tr[g[q]] for q in 1:N]; s = P[1]; (l.cell[s] == (1, 1)) && !haskey(ops, s) && (ops[s] = P)
end
length(ops) == l.m || error("operations for $(length(ops)) of $(l.m) basis sites")
ks = sspath(L)
A = [begin a = zeros(ComplexF64, N)
         for (s, P) in ops, j in 1:N
             r = l.pos[P[j]] .- l.pos[s]; a[j] += cis(2π * (m * r[1] + n * r[2]) / L) / l.m
         end; a end for (m, n) in ks]
for cut in ("cut1e-4_w8", "cut1e-5_w6", "cut1e-5_w8", "cut1e-6_w8")
    fx = joinpath(SRC, cut, "dimer_exact_ss_6x6_jp0.63_$(cut)_t2.0_x.csv"); fz = replace(fx, "_x.csv" => "_z.csv")
    ts, Cx = load(fx, "xx", N); _, Cz = load(fz, "zz", N); C = (2 .* Cx .+ Cz) ./ 3
    open(joinpath(OUT, cut * "_signals.csv"), "w") do io
        println(io, "L,kidx,m,n,t,Re,Im")
        for (ki, (m, n)) in enumerate(ks), (t, v) in zip(ts, C * A[ki])
            @printf(io, "%d,%d,%d,%d,%.4f,%.12e,%.12e\n", L, ki - 1, m, n, t, real(v), imag(v))
        end
    end
    res = [String[] for _ in 1:nthreads()]
    @threads for ki in eachindex(ks)
        s = C * A[ki]; abs(s[1]) < 1e-6 && continue
        for tm in TMAX, rk in (2, 3)
            tm <= ts[end] + 1e-9 || continue
            nT = count(t -> t <= tm + 1e-9, ts)
            f = try psd_prony(s[1:nT]; dt = DT, rank = rk, enforce_f0 = real(s[1]) > 0) catch; nothing end
            f === nothing && continue
            for (j, (w, a)) in enumerate(zip(f.frequencies, f.weights))
                push!(res[threadid()], @sprintf("%d,%d,%d,%d,%.2f,%d,%d,%.8f,%.10g", L, ki - 1, ks[ki]..., tm, rk, j, w, a))
            end
        end
    end
    open(joinpath(OUT, cut * "_psd_poles.csv"), "w") do f
        println(f, "L,kidx,m,n,tmax,rank,pole,omega,weight"); foreach(r -> foreach(x -> println(f, x), r), res)
    end
    @printf("%s: %d momenta, t ≤ %.2f, C_source(t_end) = %.4f\n", cut, length(ks), ts[end], real(C[end, 1])); flush(stdout)
end
