# 16-site Shastry–Sutherland (2×2 cells of 4 sites): exact ground state vs projected RBM, both evolved exactly (no
# sampling, no truncation), one run per source site s = 1..4 (the basis of cell (1,1)). Physical structure factor on
# the 4×4 site grid q = 2π(m, n)/4 (extended zone of the square site lattice):
#     S(q,t) = (1/m) Σ_s Σ_j e^{iq·(r_j − r_s)} C^{(s)}_j(t),   C_iso = (2C^xx + C^zz)/3,
# using translation invariance by cells. PSD-Prony rank 1 / 2 at t ≤ 0.3, 0.5, 1.0: dominant line, lowest line with
# ≥ 10 % weight and its weight; max |ΔS(q,t)|/|S(q,0)|. Frequencies in J (dimer coupling; Pauli ω / 4).
#   julia --project=<code/env> compare_ss_exact.jl <dir> <out.csv>      (reads exact_ss4_c<s>.csv, proj_ss4_c<s>.csv)
const NQS = joinpath(@__DIR__, "..", "..", "..", "..", "code")
include(joinpath(NQS, "cluster", "pp_nqs_lib.jl"))
include(joinpath(NQS, "psd_prony", "src", "PSDProny.jl")); using .PSDProny, Printf
ENV["LATTICE"] = "shastry_sutherland"; ENV["LX"] = "2"; ENV["LY"] = "2"; ENV["J1"] = "1"; ENV["J2"] = get(ENV, "JPRIME", "0.63")
lat = lattice_from_env(); N = lat.N; m = lat.m
function load(f)
    lines = readlines(f); h = split(lines[1], ','); c = Dict(String(x) => i for (i, x) in enumerate(h))
    D = Dict{Float64,Vector{ComplexF64}}()
    for l in lines[2:end]
        p = split(l, ','); t = round(parse(Float64, p[c["time"]]), digits = 6); j = parse(Int, p[c["site"]])
        v = get!(() -> zeros(ComplexF64, N), D, t)
        v[j] = (2complex(parse(Float64, p[c["xx_re"]]), parse(Float64, p[c["xx_im"]])) +
                complex(parse(Float64, p[c["zz_re"]]), parse(Float64, p[c["zz_im"]]))) / 3
    end
    ts = sort(collect(keys(D))); ts, [D[t] for t in ts]
end
dir = ARGS[1]
E = [load(joinpath(dir, "exact_ss4_c$s.csv")) for s in 1:m]; P = [load(joinpath(dir, "proj_ss4_c$s.csv")) for s in 1:m]
ts = E[1][1]; dt = ts[2] - ts[1]
Sq(C, q) = [sum(sum(cis(q[1] * (lat.pos[j][1] - lat.pos[s][1]) + q[2] * (lat.pos[j][2] - lat.pos[s][2])) * C[s][2][it][j] for j in 1:N)
                for s in 1:m) / m for it in eachindex(ts)]
function fit(s, T, rk)
    n = count(t -> t <= T + 1e-9, ts); f = psd_prony(s[1:n]; dt = dt, rank = rk, enforce_f0 = real(s[1]) > 0)
    W = sum(f.weights); i = argmax(f.weights); ok = findall(w -> w >= 0.1W, f.weights); il = ok[argmin(f.frequencies[ok])]
    (f.frequencies[i] / 4, f.frequencies[il] / 4, f.weights[il] / W)
end
L = 4
open(ARGS[2], "w") do io
    println(io, "m,n,qx,qy,S0_exact,S0_proj,T,rank,exact_dom,exact_low,exact_wlow,proj_dom,proj_low,proj_wlow,maxdS")
    for n in 0:L-1, mm in 0:L-1
        q = (2π * mm / L, 2π * n / L)
        se = Sq(E, q); sp = Sq(P, q); abs(se[1]) < 1e-6 && continue
        dS = maximum(abs.(sp .- se)) / abs(se[1])
        for T in (0.3, 0.5, 1.0), rk in (1, 2)
            e = fit(se, T, rk); p = fit(sp, T, rk)
            @printf(io, "%d,%d,%.4f,%.4f,%.4f,%.4f,%.1f,%d,%.4f,%.4f,%.3f,%.4f,%.4f,%.3f,%.4f\n", mm, n, q..., real(se[1]), real(sp[1]),
                    T, rk, e..., p..., dS)
        end
    end
end
# series and rank-2 poles (t ≤ 1) for the figures: <out>_series.csv, <out>_poles.csv
base = replace(ARGS[2], r"\.csv$" => "")
open(base * "_series.csv", "w") do io
    println(io, "m,n,time,exact_re,exact_im,proj_re,proj_im")
    for n in 0:L-1, mm in 0:L-1
        q = (2π * mm / L, 2π * n / L); se = Sq(E, q); sp = Sq(P, q)
        for (it, t) in enumerate(ts); @printf(io, "%d,%d,%.4f,%.6e,%.6e,%.6e,%.6e\n", mm, n, t, real(se[it]), imag(se[it]), real(sp[it]), imag(sp[it])); end
    end
end
open(base * "_poles.csv", "w") do io
    println(io, "m,n,state,omega_J,weight")
    for n in 0:L-1, mm in 0:L-1
        q = (2π * mm / L, 2π * n / L)
        for (lab, C) in (("exact", E), ("rbm", P))
            s = Sq(C, q); abs(s[1]) < 1e-6 && continue
            f = psd_prony(s; dt = dt, rank = 2, enforce_f0 = real(s[1]) > 0)
            for (w, a) in zip(f.frequencies, f.weights); @printf(io, "%d,%d,%s,%.5f,%.5f\n", mm, n, lab, w / 4, a); end
        end
    end
end
println("wrote ", ARGS[2], ", ", base, "_series.csv, ", base, "_poles.csv")
