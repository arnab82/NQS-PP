# Exact E/N, var(E)/N, ⟨S²⟩ and fidelity of the projected RBMs (full 2^16 vector, no sampling).
const NQS = joinpath(@__DIR__, "..", "..", "..", "code")
include(joinpath(NQS, "cluster", "pp_nqs_lib.jl")); include(joinpath(NQS, "projected.jl")); using Printf
ENV["LATTICE"] = "triangular"; ENV["LX"] = "4"; ENV["LY"] = "4"
l = lattice_from_env(); N = l.N; E0, ψ0 = exact_ground_state(l)
for (A, stem) in ((4, "rbm_tri_4x4_proj_a4_l4"), (8, "rbm_tri_4x4_proj_a8_l4"))
    p = joinpath(@__DIR__, stem); ENV["PG_CHARS"] = strip(read(p * ".irrep", String)); PG_CHARS[] = Float64[]
    perms = best_point_group(l); sym = SymRBM(l, A; T = ComplexF64); read!(p * ".sym", sym.p)
    r = rbm_for(l, A; T = ComplexF64); expand!(r, sym); v = prbm_vector(r, perms)
    Hv = hmul_lattice(v, l); E = real(dot(v, Hv)); var = real(dot(Hv, Hv)) - E^2
    s2 = 0.0
    for i in sector_indices(N)
        a = v[i + 1]; abs(a) < 1e-15 && continue
        σ = config_of(i, N); acc = N / 2 * a
        for pp in findall(>(0), σ), q in findall(<(0), σ)
            σ2 = copy(σ); σ2[pp] = -1; σ2[q] = 1; acc += v[index_of(σ2) + 1]
        end
        s2 += real(conj(a) * acc)
    end
    @printf("α=%d: E/N = %.7f (Pauli) vs exact %.7f, rel err %+.3f %%, var/N = %.4f, ⟨S²⟩ = %.2e, fidelity %.5f\n",
            A, E / N, E0 / N, 100 * (E - E0) / abs(E0), var / N, s2, abs2(dot(ψ0, v)))
end
