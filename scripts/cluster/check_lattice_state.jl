#!/usr/bin/env julia
#=
check_lattice_state.jl -- acceptance check of a trained Heisenberg-type RBM on ANY lattice of lattices.jl
(square, bilayer, j1j2, triangular, kagome, honeycomb_j1j2, shastry_sutherland, ladder, ...): fresh samples,
E/N, var(E)/N, V-score = N var(E)/E², ⟨S²_tot⟩ (exact all-pairs estimator) and, for a complex RBM, the average sign
structure |⟨e^{iφ(σ)}⟩| with φ the learned phase on top of the Marshall prior (1 = Marshall up to a global phase).

Environment: LATTICE, LX, LY, J1, J2, JPERP, PRIOR (as train_rbm.jl / lattice_from_env), ALPHA, COMPLEX (0/1),
             RBM_FILE (dense .bin), N_SAMPLES (20000), S2_SAMPLES (2000; all-pairs cost ∝ N² M per sample), SEED (7),
             E_REF (optional reference E/N, Pauli units, H = Σ_b J_b (XX+YY+ZZ)), S2_MAX (0.05), OUT (summary file).
Without LATTICE the square L×L Heisenberg model (NX) is used, identical to check_rbm_state.jl.
Prints ACCEPTED/REJECTED on ⟨S²⟩ < S2_MAX (and E/N ≤ E_PREV if given); exit code 3 if REJECTED.
=#
using PauliNQS, PauliOperators, LinearAlgebra, Random, Printf, Statistics
using Printf, Statistics

lat = lattice_from_env()
L = env_int("NX", 8)
N = lat === nothing ? L * L : lat.N
α = env_int("ALPHA", 4)
T = env_bool("COMPLEX", false) ? ComplexF64 : Float64
f = env_str("RBM_FILE", "")
A = lat === nothing ? square_sublattice(L, L) : lat.A
bonds = lat === nothing ? square_bonds(L, L) : lat.bonds
Js = lat === nothing ? ones(length(bonds)) : lat.J
r = RBM(N, α, A; T = T)
p = Vector{T}(undef, nparams(r))
filesize(f) == sizeof(p) || error("$f has $(filesize(f)) bytes, expected $(sizeof(p)) for N = $N, α = $α, $(T)")
read!(f, p); setparams!(r, p)
all(isfinite, p) || error("non-finite parameters in $f")
σs, acc = sample(r, env_int("N_SAMPLES", 20000); nchains = 64, nburn = 200, thin = 2, rng = Xoshiro(env_int("SEED", 7)))
n = size(σs, 2); n2 = min(n, env_int("S2_SAMPLES", 2000))
el = zeros(n); s2 = zeros(n2); ph = zeros(ComplexF64, n)
Threads.@threads for k in 1:n
    σ = σs[:, k]; θ = theta(r, σ)
    el[k] = real(local_energy(r, σ, θ, bonds, Js))
    k <= n2 && (s2[k] = real(s2_local(r, σ, θ)))
    T <: Complex && (ph[k] = cis(imag(logpsi(r, σ, θ))))      # phase on top of the Marshall prior (A)
end
E = mean(el); varE = var(el); S2 = mean(s2); S2e = std(s2) / sqrt(n2)
# block errors (20 blocks over the chain-ordered samples) are more honest than σ/√n for correlated chains
blk(v) = (b = [mean(c) for c in Iterators.partition(v, cld(length(v), 20))]; std(b) / sqrt(length(b)))
eref = env_float("E_REF", NaN); s2max = env_float("S2_MAX", 0.05); eprev = env_float("E_PREV", NaN)
okS = S2 < s2max; okE = isnan(eprev) || E / N <= eprev
name = lat === nothing ? "square $(L)x$(L)" : lat.name
txt = @sprintf("%s\n  %s  N=%d α=%d %s  samples %d acc %.2f\n  E/N = %.6f ± %.6f (Pauli)%s\n  var(E)/N = %.4f   V-score N·var/E² = %.2e\n  ⟨S²⟩ = %.4f ± %.4f (all pairs, %d samples)\n%s  ACCEPT: S² < %.2f %s%s  ->  %s\n",
               basename(f), name, N, α, T <: Complex ? "complex" : "real", n, acc, E / N, blk(el) / N,
               isnan(eref) ? "" : @sprintf("   ref %.6f  ΔE/|E| = %+.3f %%", eref, 100 * (E / N - eref) / abs(eref)),
               varE / N, N * varE / E^2, S2, S2e, n2,
               T <: Complex ? @sprintf("  sign structure |⟨e^{iφ}⟩| (φ = phase on top of the Marshall prior; 1 = Marshall up to a global phase) = %.4f\n", abs(mean(ph))) : "",
               s2max, okS ? "✓" : "✗", isnan(eprev) ? "" : @sprintf(", E/N ≤ %.5f %s", eprev, okE ? "✓" : "✗"),
               okS && okE ? "ACCEPTED" : "REJECTED")
print(txt)
@printf("ROW,%s,%d,%d,%s,%.7f,%.7f,%.5e,%.5f,%.5f,%.5e,%.4f\n", replace(name, "," => ";"), N, α, T <: Complex ? "c" : "r",
        E / N, blk(el) / N, varE / N, S2, S2e, N * varE / E^2, T <: Complex ? abs(mean(ph)) : 1.0)
haskey(ENV, "OUT") && write(ENV["OUT"], txt)
okS && okE || exit(3)
