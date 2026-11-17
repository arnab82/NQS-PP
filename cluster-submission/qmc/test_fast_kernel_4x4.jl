# test_fast_kernel_4x4.jl -- contract_vb_fast! vs contract_vb!(…, 3) on the same samples and a propagated 4×4 W (both channels,
# x via relabel). Must agree to rounding.
include(joinpath(@__DIR__, "..", "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "..", "cluster", "lattices_pauli.jl"))
include(joinpath(@__DIR__, "vb_pp_qmc.jl")); using PauliOperators, Printf
ENV["LATTICE"] = "square"; ENV["LX"] = "4"; ENV["LY"] = "4"
l = lattice_from_env(); N = l.N; WT = PauliOperators.word_type(N)
S = vb_samples_loop(l; m = 10N, n = 40, therm = 200, seed = 3)
tr = CompositeTruncation([CoeffTruncation(1e-4), WeightTruncation(6)]); H = pauli_hamiltonian(l); dt = 0.05
for ch in (:x, :z)
    W0 = PauliSum(N, ComplexF64)
    ch == :x ? (W0[PauliBasis{N,WT}(WT(0), WT(1))] = 1.0) : (W0[PauliBasis{N,WT}(WT(1), WT(0))] = 1.0)
    W = SparsePauliVector(W0; capacity_factor = 8.0)
    for step in 1:8
        for (P, h) in H; evolve!(W, P, real(h) * dt); truncate!(W, tr); end
        for (P, h) in Iterators.reverse(H); evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    end
    xs = W.x[1:W.n]; zs = W.z[1:W.n]
    if ch == :x; for e in 1:W.n; xs[e], zs[e] = relabel_xzy(xs[e], zs[e]); end; end
    Wr = (n = W.n, x = xs, z = zs, c = W.c[1:W.n])
    t1 = time(); Cold = contract_vb!(zeros(ComplexF64, N), Wr, S, l, 3); t2 = time()
    pre = vb_prep(l, S, WT); Cnew = contract_vb_fast!(zeros(ComplexF64, N), Wr, pre, l); t3 = time()
    Cnew = contract_vb_fast!(zeros(ComplexF64, N), Wr, pre, l); t4 = time()
    d = maximum(abs.(Cold .- Cnew))
    @printf("%s |W| = %d  max|Δ| = %.2e  (max|C| %.3f)  old %.2f s  new %.3f s -> %s\n", ch, W.n, d, maximum(abs.(Cold)), t2 - t1, t4 - t3,
            d < 1e-10 ? "PASS" : "FAIL")
end
