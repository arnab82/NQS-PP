# Exact E/N, var/N, ⟨S²⟩, fidelity of the plain (translation-symmetric, unprojected) complex RBM.
const NQS = joinpath(@__DIR__, "..", "..", "..", "code")
include(joinpath(NQS, "cluster", "pp_nqs_lib.jl")); using Printf
ENV["LATTICE"] = "triangular"; ENV["LX"] = "4"; ENV["LY"] = "4"
l = lattice_from_env(); N = l.N; E0, ψ0 = exact_ground_state(l)
f = joinpath(@__DIR__, ARGS[1]); α = parse(Int, ARGS[2])
r = RBM(N, α, l.A; T = ComplexF64); p = Vector{ComplexF64}(undef, nparams(r)); read!(f, p); setparams!(r, p)
v = rbm_vector(r); Hv = hmul_lattice(v, l); E = real(dot(v, Hv)); var = real(dot(Hv, Hv)) - E^2
s2 = 0.0
for i in sector_indices(N)
    a = v[i + 1]; abs(a) < 1e-15 && continue
    σ = config_of(i, N); acc = N / 2 * a
    for pp in findall(>(0), σ), q in findall(<(0), σ)
        σ2 = copy(σ); σ2[pp] = -1; σ2[q] = 1; acc += v[index_of(σ2) + 1]
    end
    global s2 += real(conj(a) * acc)
end
@printf("plain α=%d (%s): E/N = %.7f (Pauli) vs exact %.7f, rel err %+.3f %%, var/N = %.4f, ⟨S²⟩ = %.2e, fidelity %.5f\n",
        α, ARGS[1], E / N, E0 / N, 100 * (E - E0) / abs(E0), var / N, s2, abs2(dot(ψ0, v)))
