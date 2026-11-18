# fit_star.jl -- rank-2 PSD-Prony lowest line (>= 20 % weight, omega > 0.05 J) on the C4v-star-averaged C_iso(k,t) from
# exact_dyn.jl, for each tag given as argument, at windows t <= 0.30, 0.35, 0.50.  Prints one row per star.
include("/Users/arnab/arnab/workspace/NQS-PP/src/PSDProny.jl"); using .PSDProny, Printf, DelimitedFiles
fold(k) = round(min(mod(k, 2π), 2π - mod(k, 2π)); digits = 4); key(kx, ky) = Tuple(sort([fold(kx), fold(ky)]))
function lowest(s, dt)
    m = psd_prony(s; dt = dt, rank = 2, enforce_f0 = real(s[1]) > 0); f = m.frequencies ./ 4; W = sum(m.weights)
    ok = [i for i in eachindex(f) if m.weights[i] >= 0.2W && f[i] > 0.05]; isempty(ok) ? NaN : minimum(f[ok])
end
function lines(tag)
    A, _ = readdlm("$(tag)_signals.csv", ','; header = true); out = Dict()
    ks = unique([(A[i, 1], A[i, 2]) for i in 1:size(A, 1)])
    for kk in unique(key.(first.(ks), last.(ks)))
        kk == (0.0, 0.0) && continue
        mem = [k for k in ks if key(k...) == kk]
        S = sum(complex.(Float64.(A[[i for i in 1:size(A,1) if (A[i,1], A[i,2]) == k], 4]), Float64.(A[[i for i in 1:size(A,1) if (A[i,1], A[i,2]) == k], 5])) for k in mem) / length(mem)
        out[kk] = (real(S[1]), [lowest(S[1:n], 0.05) for n in (7, 8, 11)])
    end
    out
end
tags = ARGS; R = Dict(t => lines(t) for t in tags)
@printf("%-14s %6s", "star", "S(k)"); for t in tags, T in ("0.30", "0.35", "0.50"); @printf(" %9s", "$(t[1:min(end,6)])@$T"); end; println()
for kk in sort(collect(keys(R[tags[1]])))
    @printf("(%.2f,%.2f)   %6.3f", kk[2], kk[1], R[tags[1]][kk][1]); for t in tags, w in R[t][kk][2]; @printf(" %9.3f", w); end; println()
end
