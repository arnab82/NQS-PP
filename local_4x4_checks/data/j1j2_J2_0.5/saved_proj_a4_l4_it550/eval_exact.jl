# Exact evaluation of the saved C4v-projected RBM (4×4 J1–J2, J2 = 0.5) on the full 2^16 basis:
# energy, fidelity with the Lanczos ground state, ⟨S²_tot⟩. Run: julia -t 4 --project=<env> eval_exact.jl
ENV["LATTICE"] = "j1j2"; ENV["LX"] = "4"; ENV["LY"] = "4"; ENV["J2"] = "0.5"; ENV["PG_CHARS"] = "1,1,1,1,1,1,1,1"
include(joinpath(@__DIR__, "..", "..", "..", "..", "code", "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "..", "..", "..", "..", "code", "projected.jl"))
using Printf, LinearAlgebra
l = lattice_from_env(); α = 4; T = ComplexF64; stem = "rbm_j1j2_4x4_J2_0.5_proj_a4_s2"
perms = best_point_group(l); sym = SymRBM(l, α * l.m; T = T); read!(stem * ".sym", sym.p); r = rbm_for(l, α * l.m; T = T); expand!(r, sym)
v = prbm_vector(r, perms)
E = real(dot(v, hmul_lattice(v, l))); E0, ψ = exact_ground_state(l); F = abs2(dot(ψ, v))
Hv = hmul_lattice(v, l); var = real(dot(Hv, Hv)) - E^2
function pairmul(v, N)                                     # Σ_{i<j} (XX+YY+ZZ)_ij v, same convention as hmul_lattice
    out = zeros(eltype(v), length(v))
    Threads.@threads for i in 0:length(v)-1
        acc = zero(eltype(v))
        @inbounds for a in 1:N-1, b in a+1:N
            acc += ((i >> (a - 1)) & 1) == ((i >> (b - 1)) & 1) ? v[i + 1] : -v[i + 1] + 2v[(i ⊻ ((1 << (a - 1)) | (1 << (b - 1)))) + 1]
        end
        out[i + 1] = acc
    end
    out
end
S2 = 3l.N / 4 + 0.5 * real(dot(v, pairmul(v, l.N)))         # S² = 3N/4 + ½ Σ_{i<j} (XX+YY+ZZ)
@printf("exact: E/N = %.6f (Pauli; S·S %.6f)  exact Lanczos %.6f  rel err %+.4f %%\n", E / l.N, E / 4l.N, E0 / l.N, 100 * (E - E0) / abs(E0))
@printf("       var(E)/N = %.4f   fidelity |⟨ψ0|ψ⟩|² = %.5f   ⟨S²_tot⟩ = %.5f\n", var / l.N, F, S2)
