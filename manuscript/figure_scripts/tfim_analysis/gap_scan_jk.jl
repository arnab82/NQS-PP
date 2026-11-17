#!/usr/bin/env julia
#=
gap_scan_jk.jl -- Γ-point gap of the 2D TFIM from per-chunk PP-NQS correlation files, with jackknife errors.

    julia gap_scan_jk.jl <label> <L> <chunk csv> [<chunk csv> ...]  >> gap_scan_jk.csv

Per chunk k: S_k(t) = Σ_j C_j(t), C_j(t) = ⟨Z_c(t) Z_j⟩  (sum over all sites = structure factor at Γ times 1).
Pooled S(t) = mean_k S_k(t) on the common time grid (a chunk that stops early is dropped for later windows).

Per window t_max and Prony rank (PSD-Prony, same call as tfim_window_scan.jl):
  gap      = lowest pole carrying ≥ 5 % of the weight;  w_gap its weight fraction;  dom = largest-weight pole
  errors   = delete-one jackknife over chunks
Fit-free moments from the short-time data (t ≤ 0.1, odd polynomial fit of Im S):
  S0 = S(0),  m1 = −d Im S/dt|₀ / S(0) = spectral centroid ⟨ω⟩_Γ  (sum rule: 2g⟨X⟩ / S(0); a strict upper bound on the gap)
Output CSV (no header): label,L,nchunks,tmax,rank,gap,gap_err,w_gap,dom,dom_err,resid,S0,S0_err,m1,m1_err
=#
include(joinpath(get(ENV, "PSD_PRONY_DIR", "/Users/arnab/arnab/workspace/PSD-Prony"), "src", "PSDProny.jl")); using .PSDProny
using Printf, Statistics

label = ARGS[1]; L = parse(Int, ARGS[2]); files = ARGS[3:end]
tmaxs = parse.(Float64, split(get(ENV, "TMAXS", "0.2,0.25,0.3,0.35,0.4,0.45,0.5,0.6,0.7,0.8,0.9,1.0"), ','))
ranks = parse.(Int, split(get(ENV, "RANKS", "1,2,3"), ','))

function read_chunk(f)
    lines = readlines(f); h = split(lines[1], ','); c = Dict(String(x) => i for (i, x) in enumerate(h))
    S = Dict{Float64,ComplexF64}()
    for l in lines[2:end]
        p = split(l, ','); t = round(parse(Float64, p[c["time"]]), digits = 6)
        S[t] = get(S, t, 0im) + complex(parse(Float64, p[c["Re"]]), parse(Float64, p[c["Im"]]))
    end
    S
end
chunks = read_chunk.(files); K = length(chunks)
alltimes = sort(unique(vcat([collect(keys(s)) for s in chunks]...)))
dt = alltimes[2] - alltimes[1]

"signal on t ≤ T from the chunk subset `ks` (only chunks that reach T)."
function signal(ks, T)
    ts = filter(t -> t <= T + 1e-9, alltimes)
    use = [k for k in ks if all(t -> haskey(chunks[k], t), ts)]
    isempty(use) && return nothing, ts, use
    [mean(chunks[k][t] for k in use) for t in ts], ts, use
end

function fitpoles(s, rk)
    m = try psd_prony(s; dt = dt, rank = rk, enforce_f0 = real(s[1]) > 0) catch; nothing end
    m === nothing && return (NaN, NaN, NaN, NaN)
    W = sum(m.weights); ok = findall(w -> w >= 0.05W, m.weights)
    il = ok[argmin(m.frequencies[ok])]; id = argmax(m.weights)
    res = sqrt(sum(abs2, extend_signal(m, length(s)) .- s) / sum(abs2, s))
    (m.frequencies[il], m.weights[il] / W, m.frequencies[id], res)
end

function moments(ks)
    s, ts, _ = signal(ks, 0.1)
    s === nothing && return (NaN, NaN)
    # Im S(t) = −m1 S0 t + c3 t³ + c5 t⁵ (odd), least squares
    A = hcat(ts, ts .^ 3, ts .^ 5); c = A \ imag.(s)
    S0 = real(s[1]); (S0, -c[1] / S0)
end

jk(f, base) = (v = [f(setdiff(1:K, [k])) for k in 1:K]; v = filter(isfinite, v);
               length(v) < 2 ? NaN : sqrt((length(v) - 1) / length(v) * sum(abs2, v .- mean(v))))

S0, m1 = moments(1:K)
S0e = jk(ks -> moments(ks)[1], S0); m1e = jk(ks -> moments(ks)[2], m1)
for T in tmaxs
    s, ts, use = signal(1:K, T)
    (s === nothing || ts[end] < T - 1e-9) && continue
    for rk in ranks
        rk >= length(s) - 1 && continue
        gap, wg, dom, res = fitpoles(s, rk)
        ge = jk(ks -> (q = signal(ks, T)[1]; q === nothing ? NaN : fitpoles(q, rk)[1]), gap)
        de = jk(ks -> (q = signal(ks, T)[1]; q === nothing ? NaN : fitpoles(q, rk)[3]), dom)
        @printf("%s,%d,%d,%.3f,%d,%.6f,%.6f,%.4f,%.6f,%.6f,%.3e,%.4f,%.4f,%.6f,%.6f\n", label, L, length(use), T, rk,
                gap, ge, wg, dom, de, res, S0, S0e, m1, m1e)
    end
end
