# S(M) = Σ_j (−1)^j ⟨Z_1 Z_j⟩ (Pauli) vs projection length m and sampling interval, 4×4; exact 5.8992
include(joinpath(@__DIR__, "..", "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "vb_pp_qmc.jl")); using Printf
ENV["LATTICE"] = "square"; ENV["LX"] = "4"; ENV["LY"] = "4"; l = lattice_from_env(); N = l.N
sgn = [l.A[j] == l.A[1] ? 1.0 : -1.0 for j in 1:N]
function SM(S)
    vals = Float64[]
    for (pL, pR) in S
        acc = 0.0
        for j in 1:N
            codes = zeros(Int, N); codes[1] = 3; codes[j] = j == 1 ? 0 : 3
            j == 1 && (acc += 1.0; continue)
            lid = zeros(Int, N); v = 1.0 + 0im
            for u in (1, j)
                lid[u] != 0 && continue
                w0 = u; while true; lid[w0] = 1; w = pR[w0]; lid[w] = 1; w0 = pL[w]; w0 == u && break; end
                r, _ = loop_ratio(pL, pR, l.A, u, q -> codes[q]); v *= r
            end
            acc += sgn[j] * real(v)
        end
        push!(vals, acc)
    end
    nb = 20; n = length(vals) ÷ nb; b = [sum(vals[(k-1)*n+1:k*n]) / n for k in 1:nb]; mb = sum(b) / nb
    mb, sqrt(sum(abs2, b .- mb) / (nb * (nb - 1)))
end
for (mfac, ev) in ((10, 2), (10, 20), (20, 20), (40, 20))
    t0 = time(); S = vb_samples(l; m = mfac * N, n = 2000, therm = 300, every = ev, seed = 5); s, e = SM(S)
    @printf("m = %2d N, every %2d sweeps: S(M) = %.4f ± %.4f  (exact 5.8992, dev %+.1fσ)  %.0f s\n", mfac, ev, s, e, (s - 5.8992) / e, time() - t0)
end
