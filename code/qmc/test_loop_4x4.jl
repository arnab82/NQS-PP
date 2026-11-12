# loop-update sampler: S(M) and E/N on 4×4 vs exact (5.8992, −0.701780)
include(joinpath(@__DIR__, "..", "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "vb_pp_qmc.jl")); using Printf
ENV["LATTICE"] = "square"; ENV["LX"] = "4"; ENV["LY"] = "4"; l = lattice_from_env(); N = l.N
sgn = [l.A[j] == l.A[1] ? 1.0 : -1.0 for j in 1:N]
two(pL, pR, a, b, c1, c2) = (codes = zeros(Int, N); codes[a] = c1; codes[b] = c2; lid = zeros(Int, N); v = 1.0 + 0im;
    for u in (a, b); lid[u] != 0 && continue; w0 = u; while true; lid[w0] = 1; w = pR[w0]; lid[w] = 1; w0 = pL[w]; w0 == u && break; end
        r, _ = loop_ratio(pL, pR, l.A, u, q -> codes[q]); v *= r; end; real(v))
function stats(S)
    sm = [1.0 + sum(sgn[j] * two(pL, pR, 1, j, 3, 3) for j in 2:N) for (pL, pR) in S]
    en = [sum(J * (two(pL, pR, i, j, 1, 1) + two(pL, pR, i, j, 2, 2) + two(pL, pR, i, j, 3, 3)) / 4 for ((i, j), J) in zip(l.bonds, l.J)) / N for (pL, pR) in S]
    f(v) = (nb = 20; n = length(v) ÷ nb; b = [sum(v[(k-1)*n+1:k*n]) / n for k in 1:nb]; mb = sum(b) / nb; (mb, sqrt(sum(abs2, b .- mb) / (nb * (nb - 1)))))
    f(sm), f(en)
end
for mfac in (10, 20, 40)
    t0 = time(); S = vb_samples_loop(l; m = mfac * N, n = parse(Int, get(ENV, "NS", "4000")), therm = 1000, every = 1, seed = 9); (s, e), (E, eE) = stats(S)
    @printf("loop sampler m = %2d N: S(M) = %.4f ± %.4f (exact 5.8992, %+.1fσ)   E/N = %.5f ± %.5f (exact −0.701780, %+.1fσ)   %.0f s\n",
            mfac, s, e, (s - 5.8992) / e, E, eE, (E + 0.701780) / eE, time() - t0)
end
