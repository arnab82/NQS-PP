# marshall_sampled.jl -- Marshall-sign overlap of a trained projected RBM (x pair product), sampled:
#   <s>_M = | E_{sigma ~ |psi|^2} [ exp(i arg psi(sigma)) M(sigma) ] |,   M = (-1)^{N_up on sublattice A}
# (equals sum |psi| psi M / sum |psi|^2; 1 for a state obeying the Marshall rule). Square-lattice J1-J2, row-major sites.
#   LATTICE=j1j2 LX=6 LY=6 J2=0.5 ALPHA=8 COMPLEX=1 STEM=<stem> N_SAMPLES=40000 julia -t 8 marshall_sampled.jl
using PauliNQS, LinearAlgebra, Random, Printf, Statistics
l = lattice_from_env(); VPRIOR[] = phase_prior(l); α = env_int("ALPHA", 8); T = ComplexF64; stem = ENV["STEM"]
isfile(stem * ".irrep") && (ENV["PG_CHARS"] = strip(read(stem * ".irrep", String)))
SAMPLER_BONDS[] = l.bonds
perms = load_spin_parity(best_point_group(l), stem); sym = SymRBM(l, α * l.m; T = T); read!(stem * ".sym", sym.p); r = rbm_for(l, α * l.m; T = T)
if isfile(stem * ".pp")
    PPF[] = load_pp!(PairProduct(l), stem * ".pp")
    isfile(stem * ".ppmeta") && occursin("MARSHALL=0", read(stem * ".ppmeta", String)) && (r.A .= false)
end
expand!(r, sym); tab = ptables(r)
L = env_int("LX", 4); A = [((q - 1) % L + (q - 1) ÷ L) % 2 == 0 for q in 1:l.N]
nch = env_int("NCHAINS", max(32, Threads.nthreads()))
σs, acc = psample(r, perms, env_int("N_SAMPLES", 40000); nchains = nch, nburn = env_int("NBURN", 400), thin = env_int("THIN", 2),
                  rng = Xoshiro(env_int("SEED", 11)), tab = tab)
n = size(σs, 2); z = zeros(ComplexF64, n)
Threads.@threads for k in 1:n
    σ = σs[:, k]; lp = plog(pstate(r, perms, σ, tab))
    z[k] = cis(imag(lp)) * (-1)^count(q -> A[q] && σ[q] > 0, 1:l.N)
end
# error: blocks over chains (samples are stored chain by chain or interleaved; use 20 contiguous blocks either way)
nb = 20; bl = [mean(z[(b - 1) * (n ÷ nb) + 1:b * (n ÷ nb)]) for b in 1:nb]; m = mean(z)
haskey(ENV, "OUT") && open(ENV["OUT"], "w") do io      # per-sample phase relative to the Marshall sign, rotated by the global phase
    println(io, "phi"); for v in z; println(io, angle(v * cis(-angle(m)))); end
end
@printf("%s: Marshall overlap %.4f ± %.4f  (%d samples, acc %.2f; arg of the mean %.3f rad)\n", basename(stem), abs(m),
        std(abs.(bl)) / sqrt(nb), n, acc, angle(m))
