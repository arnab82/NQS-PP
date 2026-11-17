#!/usr/bin/env julia
#=
ss_methods_signals.jl -- input stage of the Shastry–Sutherland extraction test (same protocol as
PP-Dynamics/NQS/j1j2_analysis/j1j2_05_methods.py): S(q,t) on the Γ–X–M–Γ path of the L×L site grid, pooled data plus
NB parametric-bootstrap replicas (C_j + err_j·ξ, complex Gaussian, err_iso = √(4 err_x² + err_z²)/3), then PSD-Prony
rank 1 and 2 on every replica and fit window t_max = 0.30, 0.35, 0.40 (data dt = 0.05, t ≤ 0.4).
S(q,t) = Σ_j A_q[j] C^(1)_j(t) with A_q[j] = (1/4) Σ_s e^{iq·(r_{π_s(j)} − r_s)} (the other three sources of the cell by
symmetry, as in ss_bands.jl). The exact-dimer runs (dimer_pp_exact.jl) are deterministic: pooled only.
    julia --project=<NQS-PP> -t 8 ss_methods_signals.jl
Writes analysis/methods/<run>_signals.csv (L,kidx,m,n,real,t,Re,Im) and <run>_psd_poles.csv (…,tmax,rank,pole,omega,weight; ω Pauli).
=#
using PauliNQS, PauliOperators, LinearAlgebra, Random, Printf, Statistics
using PauliNQS.PSDProny, Printf, Random, Base.Threads
const H = @__DIR__; const OUT = joinpath(H, "analysis", "methods"); mkpath(OUT)
const NB = parse(Int, get(ENV, "NB", "200")); const TMAX = (0.30, 0.35, 0.40); const DT = 0.05
sspath(L) = (h = L ÷ 2; vcat([(m, 0) for m in 0:h], [(h, n) for n in 1:h], [(m, m) for m in h-1:-1:1]))
function runs()
    R = Tuple{Int,String,String,String,String}[]
    for L in (6, 8, 10), jp in ("0.63", "0.72", "0.80")
        cut = L == 10 ? "2e-6" : "1e-6"; d = joinpath(H, "ss-projected", "ss_$(L)x$(L)_jp$jp", "c4l4", "dyn_cut$(cut)_w8", "results")
        fx = joinpath(d, "nqs_corr_xtx_ss_$(L)x$(L)_jp$(jp)_cut$(cut)_w8_a4_combined.csv"); fz = replace(fx, "xtx" => "ztz")
        isfile(fx) && isfile(fz) && push!(R, (L, jp, "nqs", fx, fz))
        ex = joinpath(d, "dimer_exact_ss_$(L)x$(L)_jp$(jp)_cut$(cut)_w8_x.csv")
        isfile(ex) && isfile(replace(ex, "_x.csv" => "_z.csv")) && push!(R, (L, jp, "exact", ex, replace(ex, "_x.csv" => "_z.csv")))
    end
    R
end
function load(f, col, exact, N)
    lines = readlines(f); h = split(lines[1], ','); c = Dict(String(x) => i for (i, x) in enumerate(h))
    C = Dict{Float64,Vector{ComplexF64}}(); E = Dict{Float64,Vector{Float64}}()
    for ln in lines[2:end]
        p = split(ln, ','); t = round(parse(Float64, p[c["time"]]), digits = 6); j = parse(Int, p[c["site"]])
        re, im_ = exact ? (p[c[col*"_re"]], p[c[col*"_im"]]) : (p[c["Re"]], p[c["Im"]])
        get!(() -> zeros(ComplexF64, N), C, t)[j] = complex(parse(Float64, re), parse(Float64, im_))
        get!(() -> zeros(N), E, t)[j] = exact ? 0.0 : hypot(parse(Float64, p[c["err_Re"]]), parse(Float64, p[c["err_Im"]]))
    end
    ts = sort(collect(keys(C))); ts, permutedims(reduce(hcat, [C[t] for t in ts])), permutedims(reduce(hcat, [E[t] for t in ts]))   # (nt × N)
end
for (L, jp, src, fx, fz) in runs()
    tag = "ss$(L)_jp$(jp)_$(src)"; exact = src == "exact"
    l = shastry_sutherland(L ÷ 2, L ÷ 2; J = 1.0, Jp = parse(Float64, jp), prior = :neel); N = l.N; perms = best_point_group(l)
    ops = Dict{Int,Vector{Int}}()
    for g in perms, tr in l.trans
        P = [tr[g[q]] for q in 1:N]; s = P[1]; (l.cell[s] == (1, 1)) && !haskey(ops, s) && (ops[s] = P)
    end
    length(ops) == l.m || error("$tag: operations for $(length(ops)) of $(l.m) basis sites")
    ts, Cx, Ex = load(fx, "xx", exact, N); _, Cz, Ez = load(fz, "zz", exact, N)
    C = (2 .* Cx .+ Cz) ./ 3; E = sqrt.(4 .* Ex .^ 2 .+ Ez .^ 2) ./ 3
    ks = sspath(L)
    A = [begin a = zeros(ComplexF64, N)
             for (s, P) in ops, j in 1:N
                 r = l.pos[P[j]] .- l.pos[s]; a[j] += cis(2π * (m * r[1] + n * r[2]) / L) / l.m
             end; a end for (m, n) in ks]
    rng = MersenneTwister(1); nb = exact ? 0 : NB
    reps = [b == 0 ? C : C .+ E .* (randn(rng, size(E)) .+ im .* randn(rng, size(E))) ./ sqrt(2) for b in 0:nb]
    open(joinpath(OUT, tag * "_signals.csv"), "w") do io
        println(io, "L,kidx,m,n,real,t,Re,Im")
        for (b, Cb) in enumerate(reps), (ki, (m, n)) in enumerate(ks)
            s = Cb * A[ki]
            for (t, v) in zip(ts, s); @printf(io, "%d,%d,%d,%d,%d,%.4f,%.10e,%.10e\n", L, ki - 1, m, n, b - 1, t, real(v), imag(v)); end
        end
    end
    jobs = [(b, ki) for b in 0:nb for ki in eachindex(ks)]; res = [String[] for _ in 1:nthreads()]
    @threads for (b, ki) in jobs
        s = reps[b+1] * A[ki]; abs(s[1]) < 1e-6 && continue
        for tm in TMAX, rk in (1, 2)
            nT = count(t -> t <= tm + 1e-9, ts)
            f = try psd_prony(s[1:nT]; dt = DT, rank = rk, enforce_f0 = real(s[1]) > 0) catch; nothing end
            f === nothing && continue
            for (j, (w, a)) in enumerate(zip(f.frequencies, f.weights))
                push!(res[threadid()], @sprintf("%d,%d,%d,%d,%d,%.2f,%d,%d,%.8f,%.10g", L, ki - 1, ks[ki]..., b, tm, rk, j, w, a))
            end
        end
    end
    open(joinpath(OUT, tag * "_psd_poles.csv"), "w") do f
        println(f, "L,kidx,m,n,real,tmax,rank,pole,omega,weight"); foreach(r -> foreach(x -> println(f, x), r), res)
    end
    println("$tag: $(length(ks)) momenta, $(nb) replicas, t ≤ $(ts[end])"); flush(stdout)
end
