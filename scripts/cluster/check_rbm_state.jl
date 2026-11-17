#!/usr/bin/env julia
#=
check_rbm_state.jl -- independent acceptance check of a trained square-lattice Heisenberg RBM (no reference needed):
fresh samples, E/N, var(E)/N, V-score = N var(E)/E², and ⟨S²_tot⟩ (exact all-pairs estimator unless S2_PAIRS > 0).

Environment: NX (= NY), ALPHA, COMPLEX (0/1), RBM_FILE (dense .bin), N_SAMPLES (20000), S2_SAMPLES (all: S² on the first
             S2_SAMPLES samples only; the all-pairs cost grows as N³), S2_PAIRS (0 = all pairs), SEED (7),
             E_PREV (optional: E/N in Pauli units of the network this one must beat), OUT (optional summary file).
Accept (printed): ⟨S²⟩ < S2_MAX (0.05), and E/N ≤ E_PREV if given.
=#
using PauliNQS, PauliOperators, LinearAlgebra, Random, Printf, Statistics
using Printf, Statistics

L = env_int("NX", 8); α = env_int("ALPHA", 8); N = L * L
T = env_bool("COMPLEX", false) ? ComplexF64 : Float64
f = env_str("RBM_FILE", "")
r = RBM(N, α, square_sublattice(L, L); T = T)
p = Vector{T}(undef, nparams(r)); read!(f, p); setparams!(r, p)
all(isfinite, p) || error("non-finite parameters in $f")
bonds = square_bonds(L, L)
σs, acc = sample(r, env_int("N_SAMPLES", 20000); nchains = 64, nburn = 200, thin = 2, rng = Xoshiro(env_int("SEED", 7)))
n = size(σs, 2); el = zeros(n); np = env_int("S2_PAIRS", 0); n2 = min(n, env_int("S2_SAMPLES", n)); s2 = zeros(n2)
Threads.@threads for k in 1:n
    σ = σs[:, k]; θ = theta(r, σ)
    el[k] = real(local_energy(r, σ, θ, bonds)); k <= n2 && (s2[k] = real(s2_local(r, σ, θ; npairs = np, rng = Xoshiro(k))))
end
E = mean(el); varE = var(el); S2 = mean(s2); S2e = std(s2) / sqrt(n2)
s2max = env_float("S2_MAX", 0.05); eprev = env_float("E_PREV", NaN)
okS = S2 < s2max; okE = isnan(eprev) || E / N <= eprev
txt = @sprintf("%s  L=%d α=%d %s  samples %d acc %.2f\n  E/N = %.5f ± %.5f (Pauli)  = %.6f (S·S)\n  var(E)/N = %.4f   V-score N·var/E² = %.2e\n  ⟨S²⟩ = %.4f ± %.4f (%s, %d samples)\n  ACCEPT: S² < %.2f %s%s  ->  %s\n",
               basename(f), L, α, T <: Complex ? "complex" : "real", n, acc, E / N, std(el) / sqrt(n) / N, E / 4N, varE / N,
               N * varE / E^2, S2, S2e, np > 0 ? "$np sampled pairs" : "all pairs", n2, s2max, okS ? "✓" : "✗",
               isnan(eprev) ? "" : @sprintf(", E/N ≤ %.5f %s", eprev, okE ? "✓" : "✗"), okS && okE ? "ACCEPTED" : "REJECTED")
print(txt)
haskey(ENV, "OUT") && write(ENV["OUT"], txt)
okS && okE || exit(3)          # REJECTED -> job fails, so jobs chained afterok:<check> never start
