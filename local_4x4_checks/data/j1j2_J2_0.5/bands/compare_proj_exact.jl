# 4×4 J1–J2 (J2 = 0.5): exact ground state vs C4v-projected RBM (α = 4, λ = 4), both evolved exactly.
# C_iso(k,t) = (2 C^xx + C^zz)/3 on the 4×4 k-grid; PSD-Prony rank 1 / rank 2 at t ≤ 0.3, 0.5, 1.0; max |ΔC|.
include(joinpath(@__DIR__, "..", "..", "..", "..", "code", "psd_prony", "src", "PSDProny.jl")); using .PSDProny, Printf
L = 4; N = 16
coord(q) = (r = (q - 1) ÷ L; ((q - 1) % L, r))           # lattices.jl j1j2_square: row-major (no snake)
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
ts, Ce = load("exact_j1j2_4x4_J2_0.5_proj_c1.csv"); _, Cp = load("projexact.csv")
ks = [(2π * mx / L, 2π * my / L) for my in 0:L-1 for mx in 0:L-1]
ck(C, k) = [sum(cis(k[1] * coord(j)[1] + k[2] * coord(j)[2]) * c[j] for j in 1:N) for c in C]
dt = ts[2] - ts[1]
function fit(s, T, rk)
    n = count(t -> t <= T + 1e-9, ts); m = psd_prony(s[1:n]; dt = dt, rank = rk, enforce_f0 = real(s[1]) > 0)
    W = sum(m.weights); i = argmax(m.weights); ok = findall(w -> w >= 0.1W, m.weights); il = ok[argmin(m.frequencies[ok])]
    (m.frequencies[i] / 4, m.frequencies[il] / 4, m.weights[il] / W)
end
open("compare_proj_exact.csv", "w") do io
    println(io, "kx,ky,T,rank,exact_dom,exact_low,exact_wlow,proj_dom,proj_low,proj_wlow,maxdC")
    for k in ks
        se = ck(Ce, k); sp = ck(Cp, k); abs(se[1]) < 1e-6 && continue
        dC = maximum(abs.(sp .- se)) / abs(se[1])
        for T in (0.3, 0.5, 1.0), rk in (1, 2)
            e = fit(se, T, rk); p = fit(sp, T, rk)
            @printf(io, "%.4f,%.4f,%.1f,%d,%.4f,%.4f,%.3f,%.4f,%.4f,%.3f,%.4f\n", k..., T, rk, e..., p..., dC)
        end
    end
end
println("wrote compare_proj_exact.csv")
