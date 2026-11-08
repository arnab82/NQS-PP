#!/usr/bin/env julia
#=
test_lattice_trotter.jl -- exact references for any small lattice of lattices.jl (N ≤ ~18):
untruncated 2nd-order Trotter (statevector) on the exact ground state, in the term order and Strang
step of pp_nqs_fused.jl, for both channels, so its outputs can be checked one-to-one.

    LATTICE=bilayer LX=2 LY=4 JPERP=1 julia --project=. -t 4 NQS/cluster/test_lattice_trotter.jl <source> <t_max> <out.csv>

Writes time,site,xx_re,xx_im,zz_re,zz_im with C^aa_j(t) = ⟨ψ|U† σ^a_c U σ^a_j|ψ⟩ (dt = DT, default 0.05),
and prints the exact energy (compare with the RBM energy from train_rbm.jl).
=#
include(joinpath(@__DIR__, "pp_nqs_lib.jl"))
using PauliOperators, Printf
include(joinpath(@__DIR__, "lattices_pauli.jl"))

c = parse(Int, ARGS[1]); tmax = parse(Float64, ARGS[2]); out = ARGS[3]
l = lattice_from_env(); l === nothing && error("set LATTICE")
N = l.N; dt = env_float("DT", 0.05)
E0, ψd = exact_ground_state(l)
if haskey(ENV, "PSI_RBM")      # start from a trained RBM state instead (isolates the ground-state error)
    T = env_bool("COMPLEX", false) ? ComplexF64 : Float64
    r = RBM(l.N, env_int("ALPHA", 4), l.A; T = T); p = Vector{T}(undef, nparams(r)); read!(ENV["PSI_RBM"], p); setparams!(r, p)
    v = rbm_vector(r)
    @printf("using RBM state %s: fidelity with ED %.5f, E/N = %.6f (exact %.6f)\n", ENV["PSI_RBM"], abs2(dot(ψd, v)),
            real(dot(v, hmul_lattice(v, l))) / l.N, E0 / l.N)
    global ψd = v
end
@printf("%s: exact E0 = %.8f, E0/N = %.8f (Pauli), %.8f (S·S)\n", l.name, E0, E0 / N, E0 / 4N)
rots = [(Int(P.z), Int(P.x), real(h) * dt) for (P, h) in (H = pauli_hamiltonian(l); vcat(H, reverse(H)))]
a = ComplexF64.(ψd)
bx = [begin b = similar(a); for i in 0:(1 << N)-1; b[(i ⊻ (1 << (j - 1))) + 1] = a[i + 1]; end; b end for j in 1:N]
bz = [ComplexF64.([((i >> (j - 1)) & 1 == 1 ? -1.0 : 1.0) * ψd[i + 1] for i in 0:(1 << N)-1]) for j in 1:N]
open(out, "w") do io
    println(io, "time,site,xx_re,xx_im,zz_re,zz_im")
    for step in 0:round(Int, tmax / dt)
        if step > 0
            for (z, x, θ) in Iterators.reverse(rots)
                rotate_dense!(a, z, x, θ)
                Threads.@threads for b in vcat(bx, bz); rotate_dense!(b, z, x, θ); end
            end
        end
        for j in 1:N
            cx = pauli_expect_dense(a, bx[j], 0, 1 << (c - 1))
            cz = pauli_expect_dense(a, bz[j], 1 << (c - 1), 0)
            @printf(io, "%.6f,%d,%.12g,%.12g,%.12g,%.12g\n", step * dt, j, real(cx), imag(cx), real(cz), imag(cz))
        end
        flush(io)
    end
end
println("wrote ", out)
