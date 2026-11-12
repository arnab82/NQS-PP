# check: contract_vb!(W_x, μ = x) == contract_vb_x_via_z!(W_x) on the same samples (to rounding), 4×4, a few steps
include(joinpath(@__DIR__, "..", "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "..", "cluster", "lattices_pauli.jl"))
include(joinpath(@__DIR__, "vb_pp_qmc.jl")); using PauliOperators, Printf
ENV["LATTICE"] = "square"; ENV["LX"] = "4"; ENV["LY"] = "4"; l = lattice_from_env(); N = l.N
S = vb_samples(l; m = 10N, n = 200, therm = 200, every = 2, seed = 3)
tr = CompositeTruncation([CoeffTruncation(1e-4), WeightTruncation(6)]); H = pauli_hamiltonian(l); WT = PauliOperators.word_type(N)
W0 = PauliSum(N, ComplexF64); W0[PauliBasis{N,WT}(WT(0), WT(1))] = 1.0; W = SparsePauliVector(W0; capacity_factor = 8.0)
for step in 1:6
    for (P, h) in H; evolve!(W, P, real(h) * 0.05); truncate!(W, tr); end
    for (P, h) in Iterators.reverse(H); evolve!(W, P, real(h) * 0.05); truncate!(W, tr); end
    a = contract_vb!(zeros(ComplexF64, N), W, S, l, 1); b = contract_vb_x_via_z!(zeros(ComplexF64, N), W, S, l)
    @printf("t=%.2f |W|=%d  max|C_x(direct) − C_x(relabel→z)| = %.2e   (|C| max %.3f)\n", step * 0.05, W.n, maximum(abs.(a .- b)), maximum(abs.(a)))
end
