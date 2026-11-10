# test_pp_contraction_4x4.jl -- per-configuration check of the projected PP-NQS contraction kernel with the pair product.
# 4×4 J1–J2 (J2 = 0.5): C4v-projected complex RBM (random, α = 2, no Marshall prior) × pair product (random φ).
# W(t) = σ^a_c(t), production Strang step and truncation (1e-6 + w8), t = 0.05 and 0.1. For random configurations σ the kernel's
# estimator est_j(σ) (estimate_corr_projected_fast on the single column σ, at the orbit-representative sites j) must equal the
# brute-force sum over the Pauli strings of the SAME W:  ⟨σ|W V_j|ψ⟩/ψ(σ) = Σ_t c_t ph(σ,t) ph_V ψ(σ ⊕ x_t ⊕ x_V)/ψ(σ),
# with ψ = prbm_vector (exact projected RBM × det F). Identical W on both sides: agreement to rounding, any truncation.
# Run with and without the pair product.   julia --project=code/env -t 4 test/test_pp_contraction_4x4.jl
const ROOT = joinpath(@__DIR__, "..")
include(joinpath(ROOT, "code", "cluster", "pp_nqs_lib.jl")); include(joinpath(ROOT, "code", "projected.jl"))
using PauliOperators, Printf, LinearAlgebra, Random
include(joinpath(ROOT, "code", "cluster", "lattices_pauli.jl"))
function spv_groups_any(W, N)
    g = Dict{Vector{Int16},FlipGroupPP}(); o = one(eltype(W.x))
    @inbounds for e in 1:W.n
        x = W.x[e]; z = W.z[e]; F = Int16[]; Z = Int16[]; ny = 0
        for q in 1:N
            xb = (x >> (q - 1)) & o == o; zb = (z >> (q - 1)) & o == o
            xb && push!(F, q); zb && push!(Z, q); (xb && zb) && (ny += 1)
        end
        grp = get!(() -> FlipGroupPP(F, Int16[], Int32[1], ComplexF64[]), g, F)
        append!(grp.zsites, Z); push!(grp.zoff, Int32(length(grp.zsites) + 1)); push!(grp.ct, W.c[e] * (-im)^ny)
    end
    collect(values(g))
end
function strang_step!(W, H_terms, dt, tr)
    for (P, h) in H_terms; evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    for (P, h) in Iterators.reverse(H_terms); evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    W
end
function run(withpp; c = 1, nconf = 40, dt = 0.05)
    ENV["LATTICE"] = "j1j2"; ENV["LX"] = "4"; ENV["LY"] = "4"; ENV["J2"] = "0.5"
    l = lattice_from_env(); N = l.N; perms = best_point_group(l); rng = Xoshiro(4)
    sym = SymRBM(l, 2 * l.m; T = ComplexF64); sym.p .= 0.15 .* randn(rng, ComplexF64, length(sym.p))
    r = rbm_for(l, 2 * l.m; T = ComplexF64); r.A .= false; expand!(r, sym)
    PPF[] = withpp ? PairProduct(l; noise = 0.3, seed = 11) : nothing
    v = prbm_vector(r, perms); reps, _, _ = site_orbits(perms, c, N)
    idx = sector_indices(N); p = abs2.(v[idx .+ 1]); p ./= sum(p)
    confs = [idx[findfirst(>=(u), cumsum(p))] for u in rand(rng, nconf)]          # configurations drawn from |ψ|²
    H_terms = pauli_hamiltonian(l); tr = CompositeTruncation([CoeffTruncation(1e-6), WeightTruncation(8)])
    WT = PauliOperators.word_type(N); bc = WT(1) << (c - 1); worst = 0.0
    for channel in (:xx, :zz)
        W0 = PauliSum(N, ComplexF64); channel === :xx ? (W0[PauliBasis{N,WT}(WT(0), bc)] = 1.0) : (W0[PauliBasis{N,WT}(bc, WT(0))] = 1.0)
        W = SparsePauliVector(W0; capacity_factor = 8.0)
        for step in 1:2
            strang_step!(W, H_terms, dt, tr); groups = spv_groups_any(W, N); err = 0.0
            for i in confs
                est, _, _ = estimate_corr_projected_fast(r, perms, reshape(config_of(i, N), N, 1), groups; channel = channel, c = c)
                for j in reps
                    zV, xV = channel === :xx ? (0, 1 << (j - 1)) : (1 << (j - 1), 0); acc = 0.0im
                    for e in 1:W.n
                        x = Int(W.x[e]); z = Int(W.z[e]); k = i ⊻ x
                        acc += W.c[e] * pauli_phase(i, z, x) * pauli_phase(k, zV, xV) * v[(k ⊻ xV) + 1]
                    end
                    err = max(err, abs(est[j] - acc / v[i + 1]) / max(1.0, abs(acc / v[i + 1])))
                end
            end
            worst = max(worst, err)
            @printf("  %s %s t = %.2f: %6d strings, %d configurations × %d sites: max |est − brute| = %.2e\n",
                    withpp ? "RBM×PP" : "RBM   ", channel, step * dt, W.n, length(confs), length(reps), err)
        end
    end
    worst
end
e0 = run(false); e1 = run(true)
@printf("RESULT: RBM only %.2e, RBM × pair product %.2e -> %s\n", e0, e1, max(e0, e1) < 1e-8 ? "PASS" : "FAIL")
