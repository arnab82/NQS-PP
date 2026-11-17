# DMRG at 6x6 (square, J1-J2 0.5): energy and wall time vs bond dimension; saves the MPS for the sampling benchmark.
using ITensors, ITensorMPS, Printf, LinearAlgebra, Serialization
BLAS.set_num_threads(parse(Int, get(ENV, "BLAS_THREADS", "4")))
include(joinpath(@__DIR__, "..", "..", "code", "cluster", "lattices.jl"))
function main()
    lat = get(ENV, "LATTICE", "square") == "square" ? square(6) : j1j2_square(6; J2 = parse(Float64, get(ENV, "J2", "0.5")))
    N = lat.N; tag = get(ENV, "TAG", "sq6")
    sites = siteinds("S=1/2", N; conserve_qns = true)
    os = OpSum()
    for (k, (i, j)) in enumerate(lat.bonds)
        J = lat.J[k]; J == 0 && continue
        os += 4J, "Sz", i, "Sz", j; os += 2J, "S+", i, "S-", j; os += 2J, "S-", i, "S+", j
    end
    H = MPO(os, sites)
    psi = MPS(sites, [isodd(k + (div(k - 1, 6) % 2)) ? "Up" : "Dn" for k in 1:N])
    log = open("dmrg_$(tag).csv", "w"); println(log, "D,E_per_site_pauli,maxlinkdim,trunc_err,seconds,cum_seconds")
    cum = 0.0
    for D in parse.(Int, split(get(ENV, "MAXDIMS", "128 256 512 1024")))
        sw = Sweeps(parse(Int, get(ENV, "SWEEPS", "8"))); setmaxdim!(sw, D); setcutoff!(sw, 1e-10); setnoise!(sw, 1e-6, 1e-7, 1e-8, 0.0)
        t0 = time(); E, psi = dmrg(H, psi, sw; outputlevel = 0); dt = time() - t0; cum += dt
        @printf("D %5d  E/N %.8f  maxlinkdim %d  %.1f s (cum %.1f s)\n", D, E / N, maxlinkdim(psi), dt, cum); flush(stdout)
        println(log, "$D,$(E / N),$(maxlinkdim(psi)),,$dt,$cum"); flush(log)
        serialize("mps_$(tag)_D$(D).jls", (psi, sites))
    end
    close(log)
end
main()
