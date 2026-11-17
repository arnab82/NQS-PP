#!/usr/bin/env julia
# dmrg_tri_aniso.jl -- DMRG reference energies for the anisotropic triangular lattice (lattices.jl triangular_aniso) on
# the periodic Lx×Ly torus, for J′ points where exact diagonalisation is out of reach (6×6). U(1) (S^z) conserving
# ITensorMPS DMRG on the lattices.jl site order, bond dimension increased in stages; prints E/N (Pauli and S·S) at the end of every
# stage and a rough 1/m extrapolation from the last two stages. Validate on the ends: J′ = 0 (square 6×6, −0.678872 S·S, Schulz–Ziman–Poilblanc 1996) and J′ = 1
# (triangular 6×6, −2.2414936 Pauli).
#   LX=6 LY=6 JP_LIST="1.0 0.9" MAXDIMS="200 400 800 1200" julia --project=<env with ITensorMPS> -t 1 dmrg_tri_aniso.jl > out.txt
using ITensors, ITensorMPS, Printf, LinearAlgebra
BLAS.set_num_threads(parse(Int, get(ENV, "BLAS_THREADS", "4")))
include(joinpath(@__DIR__, "..", "..", "src", "lattices.jl"))      # lattice only: runs in any env with ITensorMPS
Lx = parse(Int, get(ENV, "LX", "6")); Ly = parse(Int, get(ENV, "LY", "6"))
jps = parse.(Float64, split(get(ENV, "JP_LIST", "1.0")))
maxdims = parse.(Int, split(get(ENV, "MAXDIMS", "200 400 800 1200")))
nsweep = parse(Int, get(ENV, "SWEEPS_PER_STAGE", "4"))
for jp in jps
    l = triangular_aniso(Lx, Ly; Jp = jp, prior = :none); N = l.N
    s = siteinds("S=1/2", N; conserve_qns = true)
    os = OpSum()
    for ((a, b), J) in zip(l.bonds, l.J)          # Pauli units: J (XX + YY + ZZ) = 4J S·S
        J == 0 && continue
        os += 4J, "Sz", a, "Sz", b; os += 2J, "S+", a, "S-", b; os += 2J, "S-", a, "S+", b
    end
    H = MPO(os, s)
    ψ = random_mps(s, [isodd(q) ? "Up" : "Dn" for q in 1:N]; linkdims = 20)
    res = Tuple{Int,Float64,Float64}[]
    for (k, m) in enumerate(maxdims)
        E, ψ = dmrg(H, ψ; nsweeps = nsweep, maxdim = m, cutoff = 1e-10, noise = (k < length(maxdims) ? 1e-7 : 0.0), outputlevel = 0)
        push!(res, (m, E, 0.0))
        @printf("J'=%.3f m=%5d  E/N = %.6f (Pauli)  %.6f (S·S)  maxlinkdim %d\n", jp, m, E / N, E / 4N, maxlinkdim(ψ)); flush(stdout)
    end
    if length(res) >= 2                              # extrapolate in 1/m (two largest m), a rough bound
        (m1, E1, _), (m2, E2, _) = res[end-1], res[end]
        E∞ = E2 + (E2 - E1) * (1 / m2) / (1 / m1 - 1 / m2)
        @printf("J'=%.3f  E/N(m=%d) = %.6f  1/m-extrapolated %.6f (Pauli)\n", jp, m2, E2 / N, E∞ / N); flush(stdout)
    end
end
