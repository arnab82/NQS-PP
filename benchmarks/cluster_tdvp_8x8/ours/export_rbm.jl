#!/usr/bin/env julia
#= export_rbm.jl -- the PP-NQS 8x8 square ground state (dense complex RBM, Marshall sign; check_rbm_state.jl loading) in plain
arrays for the NetKet port (tdvp_corr.py OURS_STATE): W (M x N), visible a, hidden b, sublattice flags A, site coordinates
(q = x + L y), and reference log-amplitudes log psi(σ) (Marshall sign as iπ) on random S^z = 0 configurations.
   NX=8 ALPHA=8 COMPLEX=1 RBM_FILE=... OUT=ours_8x8.txt julia --project=env export_rbm.jl =#
using PauliNQS, Random, Printf
L = env_int("NX", 8); N = L * L; α = env_int("ALPHA", 8); T = env_bool("COMPLEX", true) ? ComplexF64 : Float64
r = RBM(N, α, square_sublattice(L, L); T = T); p = Vector{T}(undef, nparams(r)); read!(env_str("RBM_FILE", ""), p); setparams!(r, p)
out = env_str("OUT", "ours_8x8.txt"); rng = MersenneTwister(7)
open(out, "w") do f
    M = length(r.b); println(f, "N ", N, " M ", M, " L ", L)
    println(f, "A ", join(Int.(r.A), " "))
    println(f, "a ", join((@sprintf("%.17g %.17g", real(x), imag(x)) for x in r.a), " "))
    println(f, "b ", join((@sprintf("%.17g %.17g", real(x), imag(x)) for x in r.b), " "))
    for h in 1:M; println(f, "W ", join((@sprintf("%.17g %.17g", real(x), imag(x)) for x in r.W[h, :]), " ")); end
    for k in 1:200
        σ = shuffle(rng, vcat(ones(Int, N ÷ 2), -ones(Int, N ÷ 2)))
        lp = logpsi(r, σ) + (marshall(r, σ) < 0 ? im * π : 0.0)
        println(f, "S ", join(σ, " "), " ", @sprintf("%.17g %.17g", real(lp), imag(lp)))
    end
end
@printf("wrote %s: N = %d, M = %d, |a| max %.3g, |b| max %.3g, %d sublattice-A sites\n", out, N, length(r.b), maximum(abs, r.a), maximum(abs, r.b), count(r.A))
