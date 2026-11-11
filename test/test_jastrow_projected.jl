# test_jastrow_projected.jl -- exactness of the long-range Jastrow factor in the projected state (projected.jl ProjJastrow):
# 4×4 triangular, C6v-projected complex RBM (α = 2) × pair product × Jastrow (random v). Checks against direct
# evaluation: fast and general ratios, cached updates (pflip!), exact ⟨H⟩ and ⟨S²⟩ from the local estimators over all
# S^z = 0 configurations, Jastrow log-derivatives by finite differences, and the fast contraction kernel per configuration.
const ROOT = joinpath(@__DIR__, "..")
include(joinpath(ROOT, "code", "cluster", "pp_nqs_lib.jl")); include(joinpath(ROOT, "code", "projected.jl"))
using PauliOperators, Printf, LinearAlgebra, Random
include(joinpath(ROOT, "code", "cluster", "lattices_pauli.jl"))
function main()
    ENV["LATTICE"] = "triangular"; ENV["LX"] = "4"; ENV["LY"] = "4"; ENV["PRIOR"] = "none"
    l = lattice_from_env(); N = l.N; perms = best_point_group(l); rng = Xoshiro(3)
    sym = SymRBM(l, 2 * l.m; T = ComplexF64); sym.p .= 0.2 .* randn(rng, ComplexF64, length(sym.p))
    r = rbm_for(l, 2 * l.m; T = ComplexF64); r.A .= false; expand!(r, sym)
    PPF[] = PairProduct(l; noise = 0.3, seed = 5); JASF[] = ProjJastrow(l); JASF[].v .= 0.15 .* randn(rng, ComplexF64, length(JASF[].v)); jas_sync!(JASF[])
    @printf("%d Jastrow distance classes: %s\n", length(JASF[].v), join(round.(JASF[].dist; digits = 3), ", "))
    tab = ptables(r); worst = Dict{String,Float64}()
    upd(k, v) = (worst[k] = max(get(worst, k, 0.0), v))
    # ratios and updates
    for _ in 1:30
        σ = Float64.(random_sector_config(N, rng)); st = pstate(r, perms, σ, tab); isfinite(real(plog(st))) || continue
        u = rand(rng, findall(>(0), σ)); d = rand(rng, findall(<(0), σ))
        σ2 = copy(σ); σ2[u] = -1; σ2[d] = 1; ref = exp(plog(pstate(r, perms, σ2, tab)) - plog(st))
        upd("fast ratio", abs(pratio(r, perms, st, (u, d)) / ref - 1))
        stg = pstate(r, perms, σ); upd("general ratio", abs(pratio(r, perms, stg, [u, d]) / ref - 1))
        pflip!(r, perms, st, (u, d)); upd("update", abs(exp(plog(st) - plog(pstate(r, perms, σ2, tab))) - 1))
    end
    # exact ⟨H⟩ and ⟨S²⟩ from the estimators over all S^z = 0 configurations
    v = prbm_vector(r, perms); idx = sector_indices(N); Eex = real(dot(v, hmul_lattice(v, l)))
    num = 0.0im; s2 = 0.0im; den = 0.0
    for i in idx
        σ = Float64.(config_of(i, N)); st = pstate(r, perms, σ, tab); w = abs2(v[i + 1]); w == 0 && continue
        num += w * plocal_energy(r, perms, st, σ, l.bonds, l.J); s2 += w * ps2_local(r, perms, st, σ); den += w
    end
    upd("⟨H⟩ estimator", abs(num / den - Eex) / abs(Eex))
    s2v = 0.0im                                       # exact ⟨S²⟩ from the vector: S² = N/2·... via S^+ S^-
    for i in idx
        σ = config_of(i, N); ups = findall(>(0), σ); dns = findall(<(0), σ); c = conj(v[i + 1]); s2v += c * v[i + 1] * N / 2
        for a in ups, b in dns
            j = i ⊻ (1 << (a - 1)) ⊻ (1 << (b - 1)); s2v += c * v[j + 1]
        end
    end
    upd("⟨S²⟩ estimator", abs(s2 / den - s2v))
    # Jastrow log-derivatives by finite differences
    σ = Float64.(random_sector_config(N, rng)); st = pstate(r, perms, σ, tab); P = length(sym.p) + npp() + njas()
    O = zeros(ComplexF64, P); plogderivs!(O, sym, st, zeros(ComplexF64, P))
    for c in (1, length(JASF[].v)), h in (1e-6,)
        JASF[].v[c] += h; jas_sync!(JASF[]); lp = plog(pstate(r, perms, σ, tab)); JASF[].v[c] -= h; jas_sync!(JASF[])
        upd("Jastrow derivative", abs((lp - plog(st)) / h - O[length(sym.p) + npp() + c]))
    end
    # contraction kernel per configuration vs brute force on the same W
    H_terms = pauli_hamiltonian(l); tr = CompositeTruncation([CoeffTruncation(1e-6), WeightTruncation(8)])
    WT = PauliOperators.word_type(N); W0 = PauliSum(N, ComplexF64); W0[PauliBasis{N,WT}(WT(0), WT(1))] = 1.0
    W = SparsePauliVector(W0; capacity_factor = 8.0)
    for (Pp, h) in H_terms; evolve!(W, Pp, real(h) * 0.05); truncate!(W, tr); end
    for (Pp, h) in Iterators.reverse(H_terms); evolve!(W, Pp, real(h) * 0.05); truncate!(W, tr); end
    g = Dict{Vector{Int16},FlipGroupPP}(); o = one(eltype(W.x))
    for e in 1:W.n
        x = W.x[e]; z = W.z[e]; F = Int16[]; Z = Int16[]; ny = 0
        for q in 1:N; xb = (x >> (q - 1)) & o == o; zb = (z >> (q - 1)) & o == o; xb && push!(F, q); zb && push!(Z, q); (xb && zb) && (ny += 1); end
        grp = get!(() -> FlipGroupPP(F, Int16[], Int32[1], ComplexF64[]), g, F)
        append!(grp.zsites, Z); push!(grp.zoff, Int32(length(grp.zsites) + 1)); push!(grp.ct, W.c[e] * (-im)^ny)
    end
    groups = collect(values(g)); reps, _, _ = site_orbits(perms, 1, N)
    for i in idx[1:97:end]
        abs(v[i + 1]) < 1e-8 && continue
        est, _, _ = estimate_corr_projected_fast(r, perms, reshape(Float64.(config_of(i, N)), N, 1), groups; channel = :xx, c = 1)
        for j in reps
            acc = 0.0im
            for e in 1:W.n
                x = Int(W.x[e]); z = Int(W.z[e]); k = i ⊻ x
                acc += W.c[e] * pauli_phase(i, z, x) * pauli_phase(k, 0, 1 << (j - 1)) * v[(k ⊻ (1 << (j - 1))) + 1]
            end
            upd("contraction kernel", abs(est[j] - acc / v[i + 1]) / max(1.0, abs(acc / v[i + 1])))
        end
    end
    for (k, x) in sort(collect(worst)); @printf("  %-20s %.2e\n", k, x); end
    println(maximum(values(worst)) < 1e-8 ? "RESULT: PASS" : "RESULT: FAIL")
end
main()
