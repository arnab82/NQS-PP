# test_pp_qmc_4x4.jl -- PP-QMC on the 4×4 square Heisenberg model: the same truncated Pauli propagation W(t) of σ^μ at
# source 1 contracted (a) exactly with the Lanczos ground state (dense) and (b) with valence-bond projector QMC samples
# (vb_pp_qmc.jl). Differences are QMC statistics only. Also the k-space signal C_iso(k,t) at X and M.
#   NS=1000 TMAX=0.5 PAULI_CUTOFF=1e-4 WEIGHT_TRUNCATION=6 julia --project=../env -t 8 test_pp_qmc_4x4.jl
include(joinpath(@__DIR__, "..", "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "..", "cluster", "lattices_pauli.jl"))
include(joinpath(@__DIR__, "vb_pp_qmc.jl")); using PauliOperators, Printf, LinearAlgebra
ENV["LATTICE"] = "square"; ENV["LX"] = "4"; ENV["LY"] = "4"
l = lattice_from_env(); N = l.N
E0, ψ = exact_ground_state(l)
nS = parse(Int, get(ENV, "NS", "1000")); tmax = parse(Float64, get(ENV, "TMAX", "0.5")); dt = 0.05
cut = parse(Float64, get(ENV, "PAULI_CUTOFF", "1e-4")); wmax = parse(Int, get(ENV, "WEIGHT_TRUNCATION", "6"))
tr = CompositeTruncation([CoeffTruncation(cut), WeightTruncation(wmax)])
S = vb_samples(l; m = parse(Int, get(ENV, "M", string(10N))), n = nS, therm = 300, every = 2, seed = 11)
NB = parse(Int, get(ENV, "NBIN", "10")); bins = [S[(b-1)*(nS÷NB)+1:b*(nS÷NB)] for b in 1:NB]
H_terms = pauli_hamiltonian(l); WT = PauliOperators.word_type(N)
function strang_step!(W, H_terms, dt, tr)
    for (P, h) in H_terms; evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    for (P, h) in Iterators.reverse(H_terms); evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    W
end
Ws = map((:x, :z)) do ch
    W0 = PauliSum(N, ComplexF64)
    ch == :x ? (W0[PauliBasis{N,WT}(WT(0), WT(1))] = 1.0) : (W0[PauliBasis{N,WT}(WT(1), WT(0))] = 1.0)
    SparsePauliVector(W0; capacity_factor = 8.0)
end
x = [p[1] for p in l.pos]; y = [p[2] for p in l.pos]
Sk(C, kx, ky) = sum(C[j] * cis(kx * x[j] + ky * y[j]) for j in 1:N)
@printf("t     |W|      max|C_QMC − C_exact| (x, z)   C_iso(X): QMC / exact          C_iso(M): QMC / exact\n")
open(joinpath(@__DIR__, get(ENV, "OUT", "pp_qmc_4x4.csv")), "w") do io
    println(io, "time,site,ex_x,qmc_x,err_x,ex_z,qmc_z,err_z")
    for step in 0:round(Int, tmax / dt)
        step > 0 && foreach(W -> strang_step!(W, H_terms, dt, tr), Ws)
        Cb = [[contract_vb!(zeros(ComplexF64, N), W, Sb, l, μ) for (W, μ) in zip(Ws, (1, 3))] for Sb in bins]
        Cq = [sum(Cb[b][c] for b in 1:NB) ./ NB for c in 1:2]
        Ce_err = [sqrt.(sum(abs2.(Cb[b][c] .- Cq[c]) for b in 1:NB) ./ (NB * (NB - 1))) for c in 1:2]
        terms = [[(Int(W.z[e]), Int(W.x[e]), W.c[e]) for e in 1:W.n] for W in Ws]
        Ce = [[contract_dense_wht(ψ, ψ, terms[1]; xV = 1 << (j - 1)) for j in 1:N], [contract_dense_wht(ψ, ψ, terms[2]; zV = 1 << (j - 1)) for j in 1:N]]
        for j in 1:N; @printf(io, "%.3f,%d,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f\n", step * dt, j, real(Ce[1][j]), real(Cq[1][j]), Ce_err[1][j], real(Ce[2][j]), real(Cq[2][j]), Ce_err[2][j]); end
        iso(C) = (2 .* C[1] .+ C[2]) ./ 3
        @printf("%.2f  %8d   %.4f  %.4f  (max dev/σ %.1f)  %+.4f / %+.4f       %+.4f / %+.4f\n", step * dt, Ws[1].n,
                maximum(abs.(Cq[1] .- Ce[1])), maximum(abs.(Cq[2] .- Ce[2])), maximum(abs.(Cq[1] .- Ce[1]) ./ max.(Ce_err[1], 1e-9)),
                real(Sk(iso(Cq), π, 0)), real(Sk(iso(Ce), π, 0)), real(Sk(iso(Cq), π, π)), real(Sk(iso(Ce), π, π)))
        flush(stdout)
    end
end
