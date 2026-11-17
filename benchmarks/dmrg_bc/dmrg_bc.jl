# dmrg_bc.jl -- 6×6 square Heisenberg, DMRG (ITensors, U(1)) with periodic vs open boundaries, same snake order and sweeps:
# energy, discarded weight (largest truncation error of the last sweep) and wall time per bond dimension.
using ITensors, ITensorMPS, Printf, LinearAlgebra
include(joinpath(@__DIR__, "..", "..", "code", "cluster", "lattices.jl"))
mutable struct TO <: AbstractObserver; sweep::Int; err::Float64; end
function ITensorMPS.measure!(o::TO; kwargs...)
    sw = kwargs[:sweep]; sw != o.sweep && (o.sweep = sw; o.err = 0.0)
    sp = get(kwargs, :spec, nothing); sp === nothing || (o.err = max(o.err, truncerror(sp))); nothing
end
function main()
    BLAS.set_num_threads(parse(Int, get(ENV, "BLAS_THREADS", "4")))
    L = parse(Int, get(ENV, "L", "6")); lat = square(L); N = lat.N
    open_bonds = [(i, j) for (i, j) in lat.bonds if maximum(abs.(lat.pos[i] .- lat.pos[j])) < 1.5]
    out = open("dmrg_bc_$(L)x$(L).csv", "w"); println(out, "bc,D,E_per_site,max_trunc_err,seconds,nbonds")
    for (bc, bonds) in (("periodic", lat.bonds), ("open", open_bonds))
        sites = siteinds("S=1/2", N; conserve_qns = true)
        os = OpSum(); for (i, j) in bonds; os += 4, "Sz", i, "Sz", j; os += 2, "S+", i, "S-", j; os += 2, "S-", i, "S+", j; end
        H = MPO(os, sites); psi = MPS(sites, [lat.A[k] ? "Up" : "Dn" for k in 1:N])
        @printf("%s: %d bonds, MPO maxlinkdim %d\n", bc, length(bonds), maxlinkdim(H)); flush(stdout)
        for D in parse.(Int, split(get(ENV, "MAXDIMS", "64 128 256")))
            sw = Sweeps(6); setmaxdim!(sw, D); setcutoff!(sw, 1e-12); setnoise!(sw, 1e-6, 1e-7, 0.0); o = TO(0, 0.0)
            t0 = time(); E, psi = dmrg(H, psi, sw; observer = o, outputlevel = 0); dt = time() - t0
            @printf("%-8s D %4d  E/N %.7f  trunc %.2e  %.1f s\n", bc, D, E / N, o.err, dt); flush(stdout)
            println(out, join((bc, D, E / N, o.err, dt, length(bonds)), ",")); flush(out)
        end
    end
    close(out)
end
main()
