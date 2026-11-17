#!/usr/bin/env julia
#=
test_lattices.jl -- checks of every lattice in lattices.jl on small clusters (exact diagonalisation).

    julia --project=. -t 8 NQS/cluster/test_lattices.jl

Per lattice: bipartite (Marshall rule applicable), bonds invariant under all cell translations,
exact ground-state energy (Lanczos, S^z = 0 and 1 sectors -> singlet vs ferrimagnet), Marshall-sign
violation of the exact ground state (must be 0), the decoupled limit J2 = 0 (isolated trimers:
−4·J1 each, isolated dimers: −3·J each, in Pauli units), and the NQS pieces: a random symmetric RBM is
translation invariant and its Monte Carlo energy with per-bond couplings matches the exact value.
=#
using PauliNQS, PauliOperators, LinearAlgebra, Random, Printf, Statistics
using Printf

function check(l::Lattice; limit = nothing)
    @printf("\n== %s : N = %d, m = %d, cells %s, %d bonds (J values %s)\n", l.name, l.N, l.m, string(l.Lcell),
            length(l.bonds), string(sort(unique(round.(l.J, digits = 4)))))
    @printf("   bipartite: %s   translations map bonds to bonds: %s   (%d translations)\n",
            is_bipartite(l), translations_ok(l), length(l.trans))
    E0, ψ = exact_ground_state(l; sz = 0)
    E1, _ = exact_ground_state(l; sz = 1)
    @printf("   exact E0(S^z=0) = %.6f  (E0/N = %.6f, spin units %.6f)   E0(S^z=1) − E0(S^z=0) = %.2e  -> %s\n",
            E0, E0 / l.N, E0 / 4l.N, E1 - E0, abs(E1 - E0) < 1e-8 ? "S ≥ 1 ground state (ferrimagnet)" : "singlet")
    @printf("   Marshall-sign violation of the exact ground state: %.2e\n", marshall_violation(ψ, l))
    if limit !== nothing
        l0, expect = limit
        E00, _ = exact_ground_state(l0; sz = l0.N % 2 == 0 ? 0 : 0)
        @printf("   decoupled limit: E0 = %.6f, expected %.6f  (|diff| %.1e)\n", E00, expect, abs(E00 - expect))
        abs(E00 - expect) > 1e-8 && (NFAIL[] += 1)
    end
    # NQS pieces
    rng = Xoshiro(3)
    F = 2 * l.m
    s = SymRBM(l, F; σ0 = 0.2, rng = rng); r = rbm_for(l, F); expand!(r, s)
    worst = 0.0
    for _ in 1:30
        σ = random_sector_config(l.N, rng); l0 = logabs(r, σ)
        for T in l.trans
            σT = similar(σ); σT[T] .= σ               # site q moves to T[q]
            worst = max(worst, abs(logabs(r, σT) - l0))
        end
    end
    v = rbm_vector(r)
    Eex = real(dot(v, hmul_lattice(v, l)))
    σs, acc = sample(r, 20000; nchains = 32, nburn = 50, rng = rng)
    Eloc = [local_energy(r, σs[:, k], theta(r, σs[:, k]), l.bonds, l.J) for k in 1:size(σs, 2)]
    Emc = sum(Eloc) / length(Eloc); err = sqrt(sum(abs2, Eloc .- Emc)) / length(Eloc)
    @printf("   symmetric RBM (F=%d, %d params): max translation change of log|ψ| = %.1e; ⟨H⟩ exact %.4f vs MC %.4f ± %.4f (%.1fσ)\n",
            F, length(s.p), worst, Eex, Emc, err, abs(Emc - Eex) / err)
    (worst > 1e-10 || abs(Emc - Eex) / err > 5) && (NFAIL[] += 1)
end

const NFAIL = Ref(0)   # PASS/FAIL for test/run_tests.sh: exact symmetry (≤ 1e-10), decoupled limits (≤ 1e-8), MC vs exact (≤ 5σ)
check(square(4))
check(bilayer(2, 4; J = 1.0, Jperp = 1.0); limit = (bilayer(2, 4; J = 0.0, Jperp = 1.0), -3.0 * 8))
check(columnar_dimer(2, 4; J1 = 1.0, J2 = 0.5); limit = (columnar_dimer(2, 4; J1 = 1.0, J2 = 0.0), -3.0 * 8))
check(ladder(8; Jleg = 1.0, Jrung = 1.0); limit = (ladder(8; Jleg = 0.0, Jrung = 1.0), -3.0 * 8))
check(collinear1(2, 2; J1 = 1.0, J2 = 0.5); limit = (collinear1(2, 2; J1 = 1.0, J2 = 0.0), -4.0 * 4))
check(collinear2(2, 2; J1 = 1.0, J2 = 0.5); limit = (collinear2(2, 2; J1 = 1.0, J2 = 0.0), -4.0 * 4))
check(trimer_lieb(2, 2; J1 = 1.0, J2 = 0.5); limit = (trimer_lieb(2, 2; J1 = 1.0, J2 = 0.0), -4.0 * 4))
check(trimer_hexagon(2, 2; J1 = 1.0, J2 = 0.5); limit = (trimer_hexagon(2, 2; J1 = 1.0, J2 = 0.0), -4.0 * 4))
println("\nreference: 4x4 square E0 = −44.913933 (DMRG/ED, used throughout)")
println("lattices: ", NFAIL[] == 0 ? "PASS" : "FAIL ($(NFAIL[]) checks)")
