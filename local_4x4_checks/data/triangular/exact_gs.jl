# Exact ground state of the 4×4 triangular Heisenberg model (Lanczos): energy, total spin, momentum, point-group irrep.
const NQS = joinpath(@__DIR__, "..", "..", "..", "code")
include(joinpath(NQS, "cluster", "pp_nqs_lib.jl")); include(joinpath(NQS, "projected.jl"))
using Printf
ENV["LATTICE"] = "triangular"; ENV["LX"] = "4"; ENV["LY"] = "4"
l = lattice_from_env(); N = l.N
E0, ψ = exact_ground_state(l)
perms = best_point_group(l)
χ = ground_state_chars(ψ, perms, N)
# translations by a1 and a2 as site permutations
site = Dict((l.cell[q][1], l.cell[q][2]) => q for q in 1:N); L = l.Lcell[1]
T1 = [site[(mod(l.cell[q][1], L) + 1, l.cell[q][2])] for q in 1:N]; T2 = [site[(l.cell[q][1], mod(l.cell[q][2], L) + 1)] for q in 1:N]
tch = ground_state_chars(ψ, [T1, T2], N)
# total spin from S² = Σ_ij S_i·S_j on the exact vector: use the RBM-free identity via hmul on a Heisenberg all-pairs operator
s2 = 0.0
idx = sector_indices(N)
for i in idx
    a = ψ[i + 1]; abs(a) < 1e-14 && continue
    σ = config_of(i, N); up = findall(>(0), σ); dn = findall(<(0), σ)
    acc = N / 2 * a
    for p in up, q in dn
        σ2 = copy(σ); σ2[p] = -1; σ2[q] = 1; acc += ψ[index_of(σ2) + 1]
    end
    global s2 += real(conj(a) * acc)
end
@printf("%s: E0 = %.10f, E0/N = %.10f (Pauli) = %.10f (S·S), ⟨S²⟩ = %.2e\n", l.name, E0, E0 / N, E0 / 4N, s2 / sum(abs2, ψ))
@printf("point group |G| = %d, characters of the ground state: %s\n", length(perms), join(round.(χ, digits = 3), " "))
@printf("translation characters (T_a1, T_a2): %s  (1 1 = momentum Γ)\n", join(round.(tch, digits = 3), " "))
