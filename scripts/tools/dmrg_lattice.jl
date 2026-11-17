#!/usr/bin/env julia
# dmrg_lattice.jl -- DMRG reference energies on the periodic clusters of lattices.jl, for sizes beyond exact
# diagonalization (Shastry–Sutherland 6×6, triangular_aniso 6×6, ...). U(1) (S^z) conserving ITensorMPS DMRG in the
# lattices.jl site order; the bond dimension m is raised in stages. After each stage: E/N (Pauli and S·S) and the
# largest truncation error ε of that stage's last sweep. At the end: a linear fit E(ε) over the last three stages,
# extrapolated to ε = 0 (the standard 2D-DMRG estimate), with the spread of the two-stage fits as a rough error.
#   LATTICE=shastry_sutherland LX=3 LY=3 J1=1 COUPLINGS="0.72 0.80" MAXDIMS="200 400 800 1200 1600" \
#     BLAS_THREADS=4 julia --project=<env with ITensorMPS> dmrg_lattice.jl > out.txt
# COUPLINGS: J′ (shastry_sutherland, J = J1 on the dimers, prior neel), or J′ (triangular_aniso).
# Validation points: shastry_sutherland J′/J = 0.63 is the dimer product, −1.5 exactly (Pauli); 16-site clusters (LX=LY=2)
# against exact diagonalization.
using ITensors, ITensorMPS, Printf, LinearAlgebra
BLAS.set_num_threads(parse(Int, get(ENV, "BLAS_THREADS", "4")))
include(joinpath(@__DIR__, "..", "..", "src", "lattices.jl"))      # lattice only: runs in any env with ITensorMPS
name = get(ENV, "LATTICE", "shastry_sutherland"); Lx = parse(Int, get(ENV, "LX", "3")); Ly = parse(Int, get(ENV, "LY", "3"))
J1 = parse(Float64, get(ENV, "J1", "1.0"))
cps = parse.(Float64, split(get(ENV, "COUPLINGS", "0.80")))
maxdims = parse.(Int, split(get(ENV, "MAXDIMS", "200 400 800 1200")))
nsweep = parse(Int, get(ENV, "SWEEPS_PER_STAGE", "6"))
build(c) = name == "shastry_sutherland" ? shastry_sutherland(Lx, Ly; J = J1, Jp = c, prior = :neel) :
           name == "triangular_aniso" ? triangular_aniso(Lx, Ly; J = J1, Jp = c, prior = :none) : error("LATTICE $name not wired")

"Largest truncation error of the most recent sweep."
mutable struct TruncObs <: AbstractObserver
    sweep::Int
    maxerr::Float64
end
function ITensorMPS.measure!(o::TruncObs; kwargs...)
    sw = kwargs[:sweep]; sw != o.sweep && (o.sweep = sw; o.maxerr = 0.0)
    sp = get(kwargs, :spec, nothing); sp === nothing || (o.maxerr = max(o.maxerr, truncerror(sp)))
end
ITensorMPS.checkdone!(o::TruncObs; kwargs...) = false

for c in cps
    l = build(c); N = l.N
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
        last = k == length(maxdims); obs = TruncObs(0, 0.0)
        E, ψ = dmrg(H, ψ; nsweeps = nsweep, maxdim = m, cutoff = 1e-12, noise = last ? 0.0 : 1e-7, outputlevel = 0, observer = obs)
        push!(res, (m, E, obs.maxerr))
        @printf("%s %dx%d J'=%.3f m=%5d  E/N = %.7f (Pauli)  %.7f (S·S)  ε = %.2e  maxlinkdim %d\n",
                name, Lx, Ly, c, m, E / N, E / 4N, obs.maxerr, maxlinkdim(ψ)); flush(stdout)
    end
    if length(res) >= 3
        ε = [r[3] for r in res[end-2:end]]; E = [r[2] for r in res[end-2:end]] ./ N
        A = hcat(ones(3), ε); c0 = A \ E                            # E/N = E∞ + b ε, last three stages
        e2 = [E[i] - (E[i+1] - E[i]) / (ε[i+1] - ε[i]) * ε[i] for i in 1:2]   # two-stage fits
        @printf("%s %dx%d J'=%.3f  E/N(m=%d) = %.7f  extrapolated (ε→0) %.7f  two-stage fits %.7f, %.7f (Pauli)\n",
                name, Lx, Ly, c, res[end][1], E[end], c0[1], e2...); flush(stdout)
    end
end
