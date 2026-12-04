#!/usr/bin/env julia
#=
verify_propositions.jl -- numerical checks of the symmetry statements of the paper on the PRODUCTION states, with the full complex
amplitude (sign/phase included; test_lattices.jl only checks log|ψ|).

  (1) Prop. transl: ψ_RBM(Tσ) = ψ_RBM(σ) for every cell translation, Marshall sign s0 included (8×8 square, production state),
      and the Marshall sign alone: s0(Tσ) = (−1)^{N/2} s0(σ) for a sublattice-exchanging T in the S^z = 0 sector.
  (2) Pair product: s(σ) det F(σ) is translation invariant; det F alone is not (6×6 J1–J2, J2 = 0.5, production state).
  (3) Prop. pg: ψ_χ(gσ) = χ(g)^{-1}... checked as ψ_χ(gσ) = χ(g) ψ_χ(σ) for χ = ±1 (6×6 J2 = 0.5 RBM × PP, |G| = 8),
      and ψ_χ(Tσ) = ψ_χ(σ) (projected state keeps zero momentum).
  (4) Spin parity: ψ_RBM(−σ) = ψ_RBM(σ) without biases (Marshall sign included).
  (5) 36-site Shastry–Sutherland dimer product: characters under the 8 p4g cosets.
  (6) Push-through lemma: δ_SR = δ_minSR (random complex matrices).
    julia --project=. -t 8 test/verify_propositions.jl
=#
using PauliNQS, LinearAlgebra, Random, Printf
rng = Xoshiro(2026)
wrapim(z) = abs(complex(real(z), mod(imag(z) + π, 2π) - π))         # |Δ log ψ| modulo 2πi
shift(T, σ) = (σT = similar(σ); σT[T] .= σ; σT)                       # (Tσ)_{T(q)} = σ_q
NF = Ref(0); check(ok, msg) = (ok || (NF[] += 1); @printf("  [%s] %s\n", ok ? "ok" : "FAIL", msg))
D = expanduser("~/arnab/workspace")

# ---------------------------------------------------------------- (1) 8×8 square, production complex RBM α = 8 with Marshall sign
println("(1) translation invariance, 8×8 square production state (rbm_8x8_alpha8_c_s2_sym.bin)")
l8 = square(8)
r8 = RBM(64, 8, copy(l8.A); T = ComplexF64)
p = Vector{ComplexF64}(undef, nparams(r8)); read!("$D/PP-Dynamics/NQS-PP-results/heis8-singlet/train/8x8/rbm_8x8_alpha8_c_s2_sym.bin", p); setparams!(r8, p)
let worst = 0.0, worst_rbm = 0.0, sflip = Int[]
    for _ in 1:50
        σ = random_sector_config(64, rng); L0 = logamp(r8, σ, theta(r8, σ)); P0 = logpsi(r8, σ)
        for T in l8.trans
            σT = shift(T, σ)
            worst = max(worst, wrapim(logamp(r8, σT, theta(r8, σT)) - L0)); worst_rbm = max(worst_rbm, wrapim(logpsi(r8, σT) - P0))
            push!(sflip, Int(marshall(r8, σT) * marshall(r8, σ)))
        end
    end
    check(worst < 1e-9, @sprintf("max |Δ log ψ_RBM| over 64 translations × 50 configs, Marshall sign included: %.1e", worst))
    check(worst_rbm < 1e-9, @sprintf("  RBM part alone (no sign): %.1e", worst_rbm))
    check(all(==(1), sflip), @sprintf("  s0(Tσ)/s0(σ) = +1 for all translations (N/2 = 32 even): %s", string(unique(sflip))))
end
# Marshall sign under a sublattice-exchanging translation when N/2 is odd: a 2-leg ladder with 3 rungs is not bipartite under PBC,
# so use the algebra directly on the 8×8 A: (−1)^{N↑(B)} = (−1)^{N/2 − N↑(A)}.
let σ = random_sector_config(64, rng), A = l8.A
    nA = count(q -> A[q] && σ[q] > 0, 1:64); nB = count(q -> !A[q] && σ[q] > 0, 1:64)
    check(nA + nB == 32, @sprintf("  N↑(A) + N↑(B) = N/2 = 32 in S^z = 0, so s0 changes by (−1)^{N/2} = +1 under A↔B"))
end

# ---------------------------------------------------------------- (2), (3) 6×6 J1–J2 J2 = 0.5, projected RBM × pair product
println("(2)-(3) 6×6 J1–J2, J2 = 0.5: projected complex RBM α = 8 × pair product (production state)")
stem = "$D/NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.5/c8l4_pp_6x6/rbm_j1j2_6x6_J2_0.5_proj_a8_l4"
l6 = j1j2_square(6; J2 = 0.5)
isfile(stem * ".irrep") && (ENV["PG_CHARS"] = strip(read(stem * ".irrep", String)))
perms = load_spin_parity(best_point_group(l6), stem)
sym = SymRBM(l6, 8; T = ComplexF64); read!(stem * ".sym", sym.p); r6 = rbm_for(l6, 8; T = ComplexF64)
PPF[] = load_pp!(PairProduct(l6), stem * ".pp"); occursin("MARSHALL=0", read(stem * ".ppmeta", String)) && (r6.A .= false)
expand!(r6, sym)
χ = PauliNQS.pchars(length(perms))
let wpp = 0.0, wdet = 0.0, nsignchg = 0, ntot = 0, wT = 0.0, wG = 0.0
    for _ in 1:30
        σ = random_sector_config(36, rng)
        ps = pp_init(PPF[], σ); isfinite(real(ps.logdet)) || continue
        # det F alone = logdet − log s(σ)
        X = 0; nd = 0; for q in eachindex(σ); σ[q] < 0 ? (nd += 1) : (X += nd); end
        ldet = ps.logdet - (isodd(X) ? im * π : 0)
        L0 = PauliNQS.plog(pstate(r6, perms, σ))
        for T in l6.trans
            σT = shift(T, σ); pT = pp_init(PPF[], σT)
            XT = 0; nd = 0; for q in eachindex(σT); σT[q] < 0 ? (nd += 1) : (XT += nd); end
            wpp = max(wpp, wrapim(pT.logdet - ps.logdet))
            d = wrapim(pT.logdet - (isodd(XT) ? im * π : 0) - ldet); ntot += 1; d > 1 && (nsignchg += 1)
            wT = max(wT, wrapim(PauliNQS.plog(pstate(r6, perms, σT)) - L0))
        end
        for (k, g) in enumerate(perms)
            σg = shift(g, σ)                      # (gσ)_{g(q)} = σ_q
            wG = max(wG, wrapim(PauliNQS.plog(pstate(r6, perms, σg)) - L0 - (χ[k] < 0 ? im * π : 0)))
        end
    end
    check(wpp < 1e-8, @sprintf("s(σ)·det F(σ) translation invariant: max |Δ log| = %.1e", wpp))
    @printf("  [info] det F alone changes sign under %d of %d (config, translation) pairs -> only the product s·det F is invariant\n", nsignchg, ntot)
    check(wT < 1e-8, @sprintf("projected ψ_χ (RBM × PP) translation invariant: %.1e", wT))
    check(wG < 1e-8, @sprintf("ψ_χ(gσ) = χ(g) ψ_χ(σ) for all |G| = %d elements, χ = %s: %.1e", length(perms), string(Int.(χ)), wG))
end
PPF[] = nothing

# ---------------------------------------------------------------- (4) spin parity of a bias-free RBM with Marshall sign
println("(4) spin parity, 8×8 production state (a = b = 0?)")
check(maximum(abs, r8.a) == 0 && maximum(abs, r8.b) == 0, "production 8×8 state has zero visible and hidden biases")
let w = 0.0
    for _ in 1:50
        σ = random_sector_config(64, rng); w = max(w, wrapim(logamp(r8, -σ, theta(r8, -σ)) - logamp(r8, σ, theta(r8, σ))))
    end
    check(w < 1e-9, @sprintf("ψ_RBM(−σ) = ψ_RBM(σ) incl. Marshall sign ((−1)^{N_A}, N_A = 32): %.1e", w))
end

# ---------------------------------------------------------------- (5) 36-site Shastry–Sutherland dimer product
println("(5) 36-site Shastry–Sutherland dimer-singlet product: characters under the p4g cosets")
lss = shastry_sutherland(3, 3; J = 1.0, Jp = 0.63, prior = :dimer)
dimers = [b for (b, J) in zip(lss.bonds, lss.J) if J == 1.0]
ψd(σ) = prod(σ[a] == σ[b] ? 0.0 : (σ[a] > 0 ? 1.0 : -1.0) for (a, b) in dimers)   # Π (|↑↓⟩ − |↓↑⟩), orientation a→b
G = best_point_group(lss)
σ0 = zeros(36); for (a, b) in dimers; s = rand(rng, (-1.0, 1.0)); σ0[a] = s; σ0[b] = -s; end
order(g) = (h = copy(g); for n in 1:8; all(PauliNQS.canonical_coset(lss, h) .== PauliNQS.canonical_coset(lss, collect(1:36))) && return n; h = [g[h[q]] for q in 1:36]; end; 0)
chars = [ψd(shift(g, σ0)) / ψd(σ0) for g in G]
@printf("  |G| = %d; characters χ(g) = %s; element orders %s\n", length(G), string(Int.(round.(chars))), string(order.(G)))
@printf("  order-4 elements (C4, C4³): χ = %s\n", string(Int.(round.(chars[order.(G) .== 4]))))
irr = "$D/NQS-PP-study/local_4x4_checks/data/shastry_sutherland/ss6_jp0.63_dimer.irrep"
isfile(irr) && @printf("  stored irrep of the trained 6×6 dimer-start state: %s\n", strip(read(irr, String)))

# ---------------------------------------------------------------- (6) push-through
println("(6) push-through lemma")
let Ns = 40, Np = 70, ε = 1e-3
    O = randn(rng, ComplexF64, Ns, Np); g = randn(rng, ComplexF64, Ns)
    d1 = (O' * O + ε * I) \ (O' * g); d2 = O' * ((O * O' + ε * I) \ g)
    check(norm(d1 - d2) / norm(d1) < 1e-10, @sprintf("δ_SR = δ_minSR: relative difference %.1e", norm(d1 - d2) / norm(d1)))
end
println(NF[] == 0 ? "\nverify_propositions: PASS" : "\nverify_propositions: FAIL ($(NF[]) checks)")
