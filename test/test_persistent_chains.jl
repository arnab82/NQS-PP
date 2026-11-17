# test_persistent_chains.jl -- persistent Markov chains in psample (projected.jl, PERSIST_CHAINS=1 in train_projected.jl)
# sample the same |ψ_P|² as fresh chains. 16-site J1–J2 (J2 = 0.5), complex RBM (α = 2) × pair product, spin parity +1.
# Exact ⟨H⟩ from the full S^z = 0 vector; ⟨E_loc⟩ from 60 consecutive persistent calls (8 chains, 2 sweeps of burn-in per
# call after a 200-sweep start) must agree within 4 batch-σ. Also: the chains really continue (stored = last sample of
# each chain), persist = false leaves PCHAIN untouched, and a stored set of the wrong size is replaced.
const ROOT = joinpath(@__DIR__, "..")
include(joinpath(ROOT, "code", "cluster", "pp_nqs_lib.jl")); include(joinpath(ROOT, "code", "projected.jl"))
using PauliOperators, Printf, LinearAlgebra, Random, Statistics
include(joinpath(ROOT, "code", "cluster", "lattices_pauli.jl"))

for (k, v) in ("LATTICE" => "j1j2", "LX" => "4", "LY" => "4", "J2" => "0.5"); ENV[k] = v; end
l = lattice_from_env(); N = l.N; rng = Xoshiro(11)
PG_CHARS[] = Float64[]; delete!(ENV, "PG_CHARS"); JASF[] = nothing
perms = with_spin_parity(best_point_group(l), 1)
sym = SymRBM(l, 2 * l.m; T = ComplexF64); sym.p .= 0.15 .* randn(rng, ComplexF64, length(sym.p))
r = rbm_for(l, 2 * l.m; T = ComplexF64); r.A .= false; expand!(r, sym)
PPF[] = PairProduct(l; noise = 0.3, seed = 5)
tab = ptables(r)
v = prbm_vector(r, perms); v ./= norm(v); Eex = real(dot(v, hmul_lattice(v, l)))

eloc(σs) = [real(plocal_energy(r, perms, pstate(r, perms, σs[:, s], tab), σs[:, s], l.bonds, l.J)) for s in 1:size(σs, 2)]
fails = 0
PCHAIN[] = zeros(0, 0)
batches = Float64[]; nch = 8
for call in 1:60
    σs, acc = psample(r, perms, 400; nchains = nch, nburn = 200, thin = 1, rng = rng, tab = tab, persist = true, nburn_persist = 2)
    per = 400 ÷ nch
    last = hcat([σs[:, c * per] for c in 1:nch]...)
    global fails += !(PCHAIN[] == last)                          # stored = each chain's last sample
    push!(batches, mean(eloc(σs)))
end
Ep = mean(batches); σp = std(batches) / sqrt(length(batches))
@printf("exact ⟨H⟩ = %.6f   persistent ⟨E_loc⟩ = %.6f ± %.6f   (%.1f σ)\n", Eex, Ep, σp, abs(Ep - Eex) / σp)
abs(Ep - Eex) < 4σp || (println("FAIL: persistent chains biased"); global fails += 1)
fails == 0 || println("FAIL: stored chain configurations are not the last samples")

saved = copy(PCHAIN[])
psample(r, perms, 400; nchains = nch, nburn = 50, rng = rng, tab = tab)            # persist = false
PCHAIN[] == saved || (println("FAIL: persist = false changed PCHAIN"); global fails += 1)
psample(r, perms, 400; nchains = 4, nburn = 50, rng = rng, tab = tab, persist = true)  # wrong size → replaced
size(PCHAIN[]) == (N, 4) || (println("FAIL: wrong-size store not replaced"); global fails += 1)

println(fails == 0 ? "PASS test_persistent_chains" : "FAILED test_persistent_chains ($fails)")
exit(fails == 0 ? 0 : 1)
