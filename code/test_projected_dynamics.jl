#!/usr/bin/env julia
#=
test_projected_dynamics.jl -- exact dynamics of a C4v-projected RBM (STEM=<train_projected stem>); based on test_lattice_trotter.jl: exact references for any small lattice of lattices.jl (N ≤ ~18):
untruncated 2nd-order Trotter (statevector) on the exact ground state, in the term order and Strang
step of pp_nqs_fused.jl, for both channels, so its outputs can be checked one-to-one.

    LATTICE=bilayer LX=2 LY=4 JPERP=1 julia --project=. -t 4 NQS/cluster/test_lattice_trotter.jl <source> <t_max> <out.csv>

Writes time,site,xx_re,xx_im,zz_re,zz_im with C^aa_j(t) = ⟨ψ|U† σ^a_c U σ^a_j|ψ⟩ (dt = DT, default 0.05),
and prints the exact energy (compare with the RBM energy from train_rbm.jl).
=#
include(joinpath(@__DIR__, "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "projected.jl"))
using PauliOperators, Printf
include(joinpath(@__DIR__, "cluster", "lattices_pauli.jl"))

c = parse(Int, ARGS[1]); tmax = parse(Float64, ARGS[2]); out = ARGS[3]
l = lattice_from_env(); l === nothing && error("set LATTICE")
N = l.N; dt = env_float("DT", 0.05)
E0, ψ0 = exact_ground_state(l)
# the state: C4v-projected (complex) RBM from train_projected.jl, as an exact vector (no sampling, no truncation)
stem = ENV["STEM"]; isfile(stem * ".irrep") && (ENV["PG_CHARS"] = strip(read(stem * ".irrep", String)))
perms = load_spin_parity(best_point_group(l), stem); sym = SymRBM(l, env_int("ALPHA", 4) * l.m; T = ComplexF64); read!(stem * ".sym", sym.p)
rr = rbm_for(l, env_int("ALPHA", 4) * l.m; T = ComplexF64); expand!(rr, sym); ψd = prbm_vector(rr, perms)
@printf("projected RBM: E/N = %.8f (Pauli), fidelity with exact ground state %.5f\n",
        real(dot(ψd, hmul_lattice(ψd, l))) / N, abs2(dot(ψ0, ψd)))
@printf("%s: exact E0 = %.8f, E0/N = %.8f (Pauli), %.8f (S·S)\n", l.name, E0, E0 / N, E0 / 4N)
rots = [(Int(P.z), Int(P.x), real(h) * dt) for (P, h) in (H = pauli_hamiltonian(l); vcat(H, reverse(H)))]
a = ComplexF64.(ψd)
bx = [begin b = similar(a); for i in 0:(1 << N)-1; b[(i ⊻ (1 << (j - 1))) + 1] = a[i + 1]; end; b end for j in 1:N]
bz = [ComplexF64.([((i >> (j - 1)) & 1 == 1 ? -1.0 : 1.0) * a[i + 1] for i in 0:(1 << N)-1]) for j in 1:N]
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
