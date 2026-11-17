#!/usr/bin/env julia
# autocorr.jl -- integrated autocorrelation time of the PP-NQS Metropolis sampler with the production settings (exchange
# moves, THIN sweeps between samples), for E_loc, the staggered structure factor S(M) and S(X) per sample. A perfectly sampled
# MPS has tau = 1/2 (independent samples); a Markov chain needs 2*tau_int times more samples for the same error.
#   LATTICE=square LX=4 LY=4 ALPHA=8 COMPLEX=1 STEM=<state> NCHAINS=16 PER_CHAIN=2000 THIN=2 julia -t 8 autocorr.jl
include(joinpath(@__DIR__, "..", "..", "code", "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "..", "..", "code", "projected.jl"))
using Printf, Statistics
l = lattice_from_env(); VPRIOR[] = phase_prior(l); α = env_int("ALPHA", 8); T = env_bool("COMPLEX", false) ? ComplexF64 : Float64; stem = ENV["STEM"]
isfile(stem * ".irrep") && (ENV["PG_CHARS"] = strip(read(stem * ".irrep", String)))
perms = load_spin_parity(best_point_group(l), stem); sym = SymRBM(l, α * l.m; T = T); read!(stem * ".sym", sym.p); r = rbm_for(l, α * l.m; T = T)
if isfile(stem * ".pp")
    PPF[] = load_pp!(PairProduct(l), stem * ".pp")
    isfile(stem * ".ppmeta") && occursin("MARSHALL=0", read(stem * ".ppmeta", String)) && (r.A .= false)
end
expand!(r, sym); N = l.N
nch = env_int("NCHAINS", 16); per = env_int("PER_CHAIN", 2000); thin = env_int("THIN", 2)
t0 = time(); σs, acc = psample(r, perms, nch * per; nchains = nch, nburn = 200, thin = thin)
ts = time() - t0
x = [p[1] for p in l.pos]; y = [p[2] for p in l.pos]
sk(σ, kx, ky) = abs2(sum(σ[q] * cis(kx * x[q] + ky * y[q]) for q in 1:N)) / N
tab = ptables(r); Ns = size(σs, 2)
obs = zeros(Ns, 3)
Threads.@threads for s in 1:Ns
    σ = σs[:, s]; obs[s, 1] = real(plocal_energy(r, perms, pstate(r, perms, σ, tab), σ, l.bonds, l.J)) / N
    obs[s, 2] = sk(σ, π, π); obs[s, 3] = sk(σ, π, 0.0)
end
function tau_int(series_by_chain)
    n = minimum(length.(series_by_chain)); K = min(n ÷ 4, 400); ρ = zeros(K + 1)
    for v in series_by_chain
        v = v[1:n] .- mean(v[1:n]); c0 = sum(abs2, v) / n; c0 == 0 && continue
        for k in 0:K; ρ[k + 1] += sum(v[1:n-k] .* v[1+k:n]) / (n * c0) / length(series_by_chain); end
    end
    τ = 0.5
    for k in 1:K
        τ += ρ[k + 1]; k >= 5τ && break                     # Sokal window
    end
    return τ
end
names = ("E_loc/N", "S(M) per sample", "S(X) per sample")
@printf("%s | N = %d | %d chains × %d samples, thin %d sweeps | acceptance %.2f | sampling %.1f s\n", stem, N, nch, per, thin, mean(acc), ts)
for (i, nm) in enumerate(names)
    ch = [obs[(c - 1) * per + 1:c * per, i] for c in 1:nch]
    τ = tau_int(ch); @printf("TAU,%s,%s,%.3f,%.3f\n", basename(stem), nm, τ, 2τ)
end
