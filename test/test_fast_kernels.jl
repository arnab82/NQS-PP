# Fast projected-RBM kernels (table ratios, all-pairs S², chain updates) against the log-cosh reference path; errors ~1e-13.
const NQS = joinpath(@__DIR__, "..", "code")
include(joinpath(NQS, "cluster", "pp_nqs_lib.jl")); include(joinpath(NQS, "projected.jl"))
using Printf
for L in (4, 8)
    ENV["LATTICE"]="j1j2"; ENV["LX"]=string(L); ENV["LY"]=string(L); ENV["J2"]="0.5"
    l = lattice_from_env(); α = 4; T = ComplexF64; perms = best_point_group(l)
    sym = SymRBM(l, α; σ0 = 0.3, rng = Xoshiro(3), T = T); r = rbm_for(l, α; T = T); expand!(r, sym)
    r.a .= 0.1 .* randn(Xoshiro(4), ComplexF64, l.N)          # nonzero visible bias to test that term too
    tab = ptables(r); rng = Xoshiro(5); er = 0.0; es = 0.0; ee = 0.0
    for t in 1:5
        σ = random_sector_config(l.N, rng); s0 = pstate(r, perms, σ); s1 = pstate(r, perms, σ, tab)
        ups = findall(>(0), σ); dns = findall(<(0), σ)
        for _ in 1:20
            F = [rand(rng, ups), rand(rng, dns)]; a = pratio(r, perms, s0, F); b = pratio(r, perms, s1, F)
            er = max(er, abs(a - b) / abs(a))
        end
        a = ps2_local(r, perms, s0, σ); b = ps2_local(r, perms, s1, σ); es = max(es, abs(a - b) / abs(a))
        a = plocal_energy(r, perms, s0, σ, l.bonds, l.J); b = plocal_energy(r, perms, s1, σ, l.bonds, l.J); ee = max(ee, abs(a - b) / abs(a))
    end
    # chain consistency: many fast flips, then compare with a fresh state
    σ = random_sector_config(l.N, rng); st = pstate(r, perms, copy(σ), tab)
    for _ in 1:300
        ups = findall(>(0), σ); dns = findall(<(0), σ); F = [rand(rng, ups), rand(rng, dns)]
        pflip!(r, perms, st, F); σ[F] .*= -1
    end
    fr = pstate(r, perms, σ, tab)
    dL = maximum(abs.(exp.(st.L .- plog(st)) .- exp.(fr.L .- plog(fr)))); dρ = maximum(maximum(abs.(a .- b)) for (a, b) in zip(st.ρ, fr.ρ))
    @printf("L=%d  max rel err: pratio %.1e  S2_loc %.1e  E_loc %.1e | after 300 fast flips: weights %.1e  ρ %.1e -> %s\n", L, er, es, ee, dL, dρ,
            max(er, es, ee, dL, dρ) < 1e-9 ? "PASS" : "FAIL")
end
