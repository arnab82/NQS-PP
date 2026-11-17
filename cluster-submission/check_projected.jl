#!/usr/bin/env julia
# Independent check of a C4v-projected RBM (train_projected.jl output): fresh samples from |ψ_P|², E/N, var(E)/N,
# ⟨S²⟩ (exact all-pairs local estimator on S2_SAMPLES samples spread evenly over all chains), optional E_REF.
#   LATTICE=j1j2 LX=6 LY=6 J2=0.5 ALPHA=8 COMPLEX=1 STEM=<out stem> N_SAMPLES=8000 S2_SAMPLES=2000 [E_REF=-2.015240] julia -t 8 check_projected.jl
include(joinpath(@__DIR__, "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "projected.jl"))
using Printf, Statistics
l = lattice_from_env(); VPRIOR[] = phase_prior(l); α = env_int("ALPHA", 8); T = env_bool("COMPLEX", false) ? ComplexF64 : Float64; stem = ENV["STEM"]
isfile(stem * ".irrep") && (ENV["PG_CHARS"] = strip(read(stem * ".irrep", String)))
SAMPLER_BONDS[] = l.bonds; BOND_MOVE_P[] = env_float("BOND_MOVES", 0.0)   # bond moves in psample (0 = off)
perms = load_spin_parity(best_point_group(l), stem); sym = SymRBM(l, α * l.m; T = T); read!(stem * ".sym", sym.p); r = rbm_for(l, α * l.m; T = T)
if isfile(stem * ".pp")                    # RBM × pair product (train_projected.jl PP=1)
    PPF[] = load_pp!(PairProduct(l), stem * ".pp")
    isfile(stem * ".ppmeta") && occursin("MARSHALL=0", read(stem * ".ppmeta", String)) && (r.A .= false)
    println("pair-product factor loaded from $(stem).pp", r.A == falses(length(r.A)) ? " (no Marshall prior)" : "")
end
isfile(stem * ".jas") && (JASF[] = load_jas!(ProjJastrow(l), stem * ".jas"); println("Jastrow factor loaded from $(stem).jas ($(length(JASF[].v)) classes)"))
expand!(r, sym)
tab = ptables(r)
σs, acc = psample(r, perms, env_int("N_SAMPLES", 8000); nchains = env_int("NCHAINS", max(32, Threads.nthreads())), nburn = env_int("NBURN", 200), thin = env_int("THIN", 2),
                  rng = Xoshiro(env_int("SEED", 7)), tab = tab)
if env_bool("DISCARD_BAD_CHAINS", false)         # keep only chains in the good region of |ψ|² (projected.jl chain_filter)
    keep, ec, nk = chain_filter(r, perms, σs, env_int("NCHAINS", max(32, Threads.nthreads())), l.bonds, l.J;
                                de = env_float("BAD_CHAIN_DE", 0.5), emax = env_float("BAD_CHAIN_EMAX", NaN), tab = tab)
    @printf("chain filter: kept %d of %d chains (chain E/N: kept %.4f … %.4f; dropped %s)\n", nk, length(ec), minimum(ec), maximum(ec[ec .<= sort(ec)[cld(length(ec), 2)] + env_float("BAD_CHAIN_DE", 0.5)]),
            nk < length(ec) ? join(round.(sort(ec[ec .> sort(ec)[cld(length(ec), 2)] + env_float("BAD_CHAIN_DE", 0.5)]); digits = 3), ", ") : "none")
    σs = σs[:, keep]
end
n = size(σs, 2); n2 = min(n, env_int("S2_SAMPLES", 2000)); el = zeros(n); s2 = zeros(n2)
s2idx = round.(Int, range(1, n; length = n2)); s2at = zeros(Int, n); s2at[s2idx] .= 1:n2
t0 = time()
Threads.@threads for k in 1:n
    σ = σs[:, k]; st = pstate(r, perms, σ, tab)
    el[k] = real(plocal_energy(r, perms, st, σ, l.bonds, l.J)); s2at[k] > 0 && (s2[s2at[k]] = real(ps2_local(r, perms, st, σ)))
end
@printf("%s (point-group-projected, |G| = %d, α=%d %s)  samples %d acc %.2f  (%.0f s)\n  E/N = %.6f ± %.6f (Pauli)\n  var(E)/N = %.4f\n  ⟨S²⟩ = %.4f ± %.4f (%d samples)\n",
        basename(stem), length(perms), α, T, n, acc, time() - t0, mean(el) / l.N, std(el) / sqrt(n) / l.N, var(el) / l.N, mean(s2), std(s2) / sqrt(n2), n2)
eref = env_float("E_REF", NaN)
isfinite(eref) && @printf("  ref E/N = %.6f (%s)  ΔE/|E| = %+.3f %%\n", eref, env_str("REF_NAME", "reference"), 100 * (mean(el) / l.N - eref) / abs(eref))
# robust estimates: a few samples near zeros of ψ give huge |E_loc| (heavy tail); if these differ from the plain mean,
# the state is fine on most of the distribution and the plain mean is tail dominated (trust the robust ones and var/N of the bulk)
let med = median(el), mad = mean(abs.(el .- med)), lim = 5mad, keep = abs.(el .- med) .<= lim
    nb = 20; bl = [mean(el[k:nb:end]) for k in 1:nb]
    @printf("  robust: E/N clipped at 5·mean|E−median| = %.6f (%d of %d samples beyond), median-of-means(20) = %.6f, var/N of the kept samples = %.4f\n",
            mean(clamp.(el, med - lim, med + lim)) / l.N, count(!, keep), n, median(bl) / l.N, var(el[keep]) / l.N)
    isfinite(eref) && @printf("  robust ΔE/|E| = %+.3f %% (clipped), %+.3f %% (median of means)\n",
                              100 * (mean(clamp.(el, med - lim, med + lim)) / l.N - eref) / abs(eref), 100 * (median(bl) / l.N - eref) / abs(eref))
end
@printf("ROW,%s,%d,%d,%.7f,%.7f,%.5e,%.5f,%.5f,%d,%.7f\n", l.name, l.N, α, mean(el) / l.N, std(el) / sqrt(n) / l.N, var(el) / l.N,
        mean(s2), std(s2) / sqrt(n2), n2, eref)
