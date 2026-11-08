#!/usr/bin/env julia
# Independent check of a C4v-projected RBM (train_projected.jl output): fresh samples from |ψ_P|², E/N, var(E)/N,
# ⟨S²⟩ (exact all-pairs local estimator on S2_SAMPLES samples spread evenly over all chains), optional E_REF.
#   LATTICE=j1j2 LX=6 LY=6 J2=0.5 ALPHA=8 COMPLEX=1 STEM=<out stem> N_SAMPLES=8000 S2_SAMPLES=2000 [E_REF=-2.015240] julia -t 8 check_projected.jl
include(joinpath(@__DIR__, "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "projected.jl"))
using Printf, Statistics
l = lattice_from_env(); α = env_int("ALPHA", 8); T = env_bool("COMPLEX", false) ? ComplexF64 : Float64; stem = ENV["STEM"]
isfile(stem * ".irrep") && (ENV["PG_CHARS"] = strip(read(stem * ".irrep", String)))
perms = best_point_group(l); sym = SymRBM(l, α * l.m; T = T); read!(stem * ".sym", sym.p); r = rbm_for(l, α * l.m; T = T); expand!(r, sym)
tab = ptables(r)
σs, acc = psample(r, perms, env_int("N_SAMPLES", 8000); nchains = max(32, Threads.nthreads()), nburn = 200, thin = 2,
                  rng = Xoshiro(env_int("SEED", 7)), tab = tab)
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
@printf("ROW,%s,%d,%d,%.7f,%.7f,%.5e,%.5f,%.5f,%d,%.7f\n", l.name, l.N, α, mean(el) / l.N, std(el) / sqrt(n) / l.N, var(el) / l.N,
        mean(s2), std(s2) / sqrt(n2), n2, eref)
