# 4×4 triangular Heisenberg: exact ground state vs C6v-projected complex RBM, both evolved exactly (no sampling,
# no truncation). C_iso(k,t) = (2 C^xx + C^zz)/3 at every k of the 4×4 grid, k = (m b1 + n b2)/4 (K is not on this
# grid: it needs L divisible by 3). PSD-Prony rank 1 / 2 at t ≤ 0.3, 0.5, 1.0; dominant line, lowest line with ≥ 10 %
# weight, its weight; max |ΔC(k,t)|/|C(k,0)|. Frequencies in J (S·S units, Pauli ω / 4).
#   julia compare_proj_exact.jl <exact.csv> <projected.csv> <out.csv>
const NQS = joinpath(@__DIR__, "..", "..", "..", "..", "code")
include(joinpath(NQS, "cluster", "pp_nqs_lib.jl"))
include(joinpath(NQS, "psd_prony", "src", "PSDProny.jl")); using .PSDProny, Printf
ENV["LATTICE"] = "triangular"; ENV["LX"] = "4"; ENV["LY"] = "4"
lat = lattice_from_env(); N = lat.N; L = 4
r(j) = lat.pos[j] .- lat.pos[1]                                     # source = site 1
det = lat.a1[1] * lat.a2[2] - lat.a1[2] * lat.a2[1]
b1 = 2π .* (lat.a2[2], -lat.a2[1]) ./ det; b2 = 2π .* (-lat.a1[2], lat.a1[1]) ./ det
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
ts, Ce = load(ARGS[1]); _, Cp = load(ARGS[2]); dt = ts[2] - ts[1]
ck(C, k) = [sum(cis(k[1] * r(j)[1] + k[2] * r(j)[2]) * c[j] for j in 1:N) for c in C]
function fit(s, T, rk)
    n = count(t -> t <= T + 1e-9, ts); m = psd_prony(s[1:n]; dt = dt, rank = rk, enforce_f0 = real(s[1]) > 0)
    W = sum(m.weights); i = argmax(m.weights); ok = findall(w -> w >= 0.1W, m.weights); il = ok[argmin(m.frequencies[ok])]
    (m.frequencies[i] / 4, m.frequencies[il] / 4, m.weights[il] / W)
end
label(m, n) = (m, n) == (0, 0) ? "Γ" : ((m, n) in ((2, 0), (0, 2), (2, 2)) ? "M" : "")
open(ARGS[3], "w") do io
    println(io, "m,n,label,kx,ky,S0_exact,S0_proj,T,rank,exact_dom,exact_low,exact_wlow,proj_dom,proj_low,proj_wlow,maxdC")
    for n in 0:L-1, m in 0:L-1
        k = (m / L) .* b1 .+ (n / L) .* b2
        se = ck(Ce, k); sp = ck(Cp, k); abs(se[1]) < 1e-6 && continue
        dC = maximum(abs.(sp .- se)) / abs(se[1])
        for T in (0.3, 0.5, 1.0), rk in (1, 2)
            e = fit(se, T, rk); p = fit(sp, T, rk)
            @printf(io, "%d,%d,%s,%.4f,%.4f,%.4f,%.4f,%.1f,%d,%.4f,%.4f,%.3f,%.4f,%.4f,%.3f,%.4f\n", m, n, label(m, n), k...,
                    real(se[1]), real(sp[1]), T, rk, e..., p..., dC)
        end
    end
end
println("wrote ", ARGS[3])
