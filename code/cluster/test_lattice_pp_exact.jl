#!/usr/bin/env julia
#=
test_lattice_pp_exact.jl -- truncated Pauli propagation contracted with the EXACT ground state (no NQS, no
sampling), same Strang order and truncation as pp_nqs_fused.jl. Isolates the truncation error:
    PP-NQS − exact = (PP+exact ψ − exact Trotter) [truncation] + (PP-NQS − PP+exact ψ) [NQS + sampling]

    [RBM_FILE=... ALPHA=4: contract with the RBM vector exactly instead of the ED state]
    LATTICE=bilayer LX=2 LY=4 JPERP=1 PAULI_CUTOFF=1e-4 WEIGHT_TRUNCATION=0 \
        julia --project=. -t 8 NQS/cluster/test_lattice_pp_exact.jl <source> <t_max> <out.csv>
Writes time,site,xx_re,xx_im,zz_re,zz_im,n_terms_x,n_terms_z (format of test_lattice_trotter.jl).
=#
include(joinpath(@__DIR__, "pp_nqs_lib.jl"))
using PauliOperators, Printf
include(joinpath(@__DIR__, "lattices_pauli.jl"))

function strang_step!(W, H_terms, dt, tr)
    for (P, h) in H_terms; evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    for (P, h) in Iterators.reverse(H_terms); evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    return W
end

c = parse(Int, ARGS[1]); tmax = parse(Float64, ARGS[2]); out = ARGS[3]
l = lattice_from_env(); l === nothing && error("set LATTICE")
N = l.N; dt = env_float("DT", 0.05)
cutoff = env_float("PAULI_CUTOFF", 1e-4); wmax = env_int("WEIGHT_TRUNCATION", 0)
tr = wmax > 0 ? CompositeTruncation([CoeffTruncation(cutoff), WeightTruncation(wmax)]) : CoeffTruncation(cutoff)
E0, ψd = exact_ground_state(l); ψ = ComplexF64.(ψd)
if haskey(ENV, "RBM_FILE")             # contract with the RBM state exactly instead (no sampling: RBM bias only)
    r = RBM(N, env_int("ALPHA", 4), l.A); p = Vector{Float64}(undef, nparams(r)); read!(ENV["RBM_FILE"], p); setparams!(r, p)
    ψ = ComplexF64.(rbm_vector(r)); ψ ./= norm(ψ)
    @printf("contracting with the RBM state %s exactly (overlap with ED |⟨ψ_ED|ψ_RBM⟩|² = %.6f)\n", ENV["RBM_FILE"], abs2(dot(ψd, ψ)))
end
H_terms = pauli_hamiltonian(l)
WT = PauliOperators.word_type(N)
Ws = map((:x, :z)) do ch
    W0 = PauliSum(N, ComplexF64)
    ch == :x ? (W0[PauliBasis{N,WT}(WT(0), WT(1) << (c - 1))] = 1.0) : (W0[PauliBasis{N,WT}(WT(1) << (c - 1), WT(0))] = 1.0)
    SparsePauliVector(W0; capacity_factor = 8.0)
end
open(out, "w") do io
    println(io, "time,site,xx_re,xx_im,zz_re,zz_im,n_terms_x,n_terms_z")
    for step in 0:round(Int, tmax / dt)
        step > 0 && foreach(W -> strang_step!(W, H_terms, dt, tr), Ws)
        terms = [[(Int(W.z[e]), Int(W.x[e]), W.c[e]) for e in 1:W.n] for W in Ws]
        Cx = zeros(ComplexF64, N); Cz = zeros(ComplexF64, N)
        for j in 1:N                                   # contract_dense_wht is threaded
            Cx[j] = contract_dense_wht(ψ, ψ, terms[1]; xV = 1 << (j - 1))
            Cz[j] = contract_dense_wht(ψ, ψ, terms[2]; zV = 1 << (j - 1))
        end
        for j in 1:N
            @printf(io, "%.6f,%d,%.12g,%.12g,%.12g,%.12g,%d,%d\n", step * dt, j, real(Cx[j]), imag(Cx[j]), real(Cz[j]), imag(Cz[j]), Ws[1].n, Ws[2].n)
        end
        flush(io); @printf("t=%.2f |W| = %d, %d  C^xx_c = %.5f%+.5fi\n", step * dt, Ws[1].n, Ws[2].n, real(Cx[c]), imag(Cx[c])); flush(stdout)
    end
end
