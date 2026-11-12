# test_vb_4x4.jl -- validate vb_pp_qmc.jl on the 4×4 square Heisenberg model against the exact ground state:
# (1) energy from the ⟨XX+YY+ZZ⟩ string estimator, (2) PP-QMC C_j(t) vs the exact contraction of the same W(t).
#   julia --project=../env -t 8 test_vb_4x4.jl
include(joinpath(@__DIR__, "..", "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "..", "cluster", "lattices_pauli.jl"))
include(joinpath(@__DIR__, "vb_pp_qmc.jl")); using PauliOperators, Printf, LinearAlgebra
ENV["LATTICE"] = "square"; ENV["LX"] = "4"; ENV["LY"] = "4"
l = lattice_from_env(); N = l.N
E0, ψ = exact_ground_state(l); @printf("exact E/N = %.6f (S·S)\n", E0 / N)
nS = parse(Int, get(ENV, "NS", "2000")); m = parse(Int, get(ENV, "M", string(10N)))
t0 = time(); S = vb_samples(l; m = m, n = nS, therm = 300, every = 2, seed = 7); @printf("%d VB samples, m = %d, %.1f s\n", nS, m, time() - t0)
# energy: Σ_b J_b (⟨XX⟩ + ⟨YY⟩ + ⟨ZZ⟩)/4 ; as one "W" of 3·nb strings with coefficients J/4, μ trick not needed: evaluate directly
WT = PauliOperators.word_type(N)
function evs(sites_codes, S)                      # per-sample values
    vals = ComplexF64[]
    for (pL, pR) in S
        codes = zeros(Int, N); for (u, c) in sites_codes; codes[u] = c; end
        lid = zeros(Int, N); val = 1.0 + 0im
        for (u, _) in sites_codes
            lid[u] != 0 && continue
            v = u; while true; lid[v] = 1; w = pR[v]; lid[w] = 1; v = pL[w]; v == u && break; end
            r, _ = loop_ratio(pL, pR, l.A, u, q -> codes[q]); val *= r
        end
        push!(vals, val)
    end
    vals
end
ev(sc, S) = sum(evs(sc, S)) / length(S)
function everr(sc, S; nb = 20)
    v = evs(sc, S); n = length(v) ÷ nb; b = [sum(v[(k-1)*n+1:k*n]) / n for k in 1:nb]
    m = sum(b) / nb; e = sqrt(sum(abs2, b .- m) / (nb * (nb - 1))); (m, e)
end
Eq = sum(J * real(ev([(i, a), (j, a)], S)) / 4 for ((i, j), J) in zip(l.bonds, l.J) for a in (1, 2, 3))
@printf("VB-QMC E/N = %.6f  (exact %.6f S·S)\n", Eq / N, E0 / N / 4)
# a few multi-site strings vs exact ⟨ψ|Q|ψ⟩ (dense)
function exact_ev(sites_codes)
    φ = complex.(ψ)
    for (u, c) in sites_codes
        φn = similar(φ)
        for i in 0:(1 << N) - 1
            b = (i >> (u - 1)) & 1                 # bit 1 = down
            if c == 3; φn[i + 1] = (b == 0 ? 1 : -1) * φ[i + 1]
            elseif c == 1; φn[(i ⊻ (1 << (u - 1))) + 1] = φ[i + 1]
            else φn[(i ⊻ (1 << (u - 1))) + 1] = (b == 0 ? 1im : -1im) * φ[i + 1]; end
        end
        φ = φn
    end
    dot(complex.(ψ), φ)
end
for sc in ([(1, 1), (2, 1)], [(1, 3), (6, 3)], [(1, 1), (6, 1), (11, 2), (16, 2)], [(1, 2), (2, 3), (5, 1)], [(1, 2), (2, 2), (3, 2), (4, 2)],
           [(1, 1), (2, 2), (5, 2), (6, 1)], [(1, 2), (2, 1), (3, 3)], [(1, 2), (6, 2)], [(1, 1), (2, 2), (3, 1), (4, 2)], [(2, 3), (3, 2), (7, 1)])
    (mq, eq) = everr(sc, S); ex = exact_ev(sc)
    @printf("  %-40s QMC %+.4f%+.4fi ± %.4f   exact %+.4f%+.4fi   dev %.1fσ\n", string(sc), real(mq), imag(mq), eq, real(ex), imag(ex), abs(mq - ex) / max(eq, 1e-9))
end
