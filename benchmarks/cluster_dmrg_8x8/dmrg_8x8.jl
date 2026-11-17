#!/usr/bin/env julia
#=
dmrg_8x8.jl -- DMRG ground state of the 8×8 periodic square Heisenberg model, for the cost comparison with the NQS
(appendix: "DMRG ground state + sampled MPS + Pauli propagation" vs PP-NQS).

Same lattice, site order (PP-MPS snake) and Hamiltonian as the stored Pauli-propagated operators: H = Σ_b (XX+YY+ZZ)
(Pauli units; E/N in S·S units is 1/4 of the printed value). U(1) (S^z) conserving ITensorMPS DMRG; the bond dimension is
raised in stages, SWEEPS sweeps per stage (default 200 400 800 1200 1600 2000 × 6).

Resumable: after every stage the MPS is written to OUTDIR/mps_D<D>.jls (Serialization) and a line to OUTDIR/dmrg_8x8.csv
(D, E/N Pauli, E/N S·S, ΔE vs Sandvik 1997, max truncation error of the last sweep, stage seconds, cumulative seconds).
A rerun skips finished stages and continues from the last saved MPS, so the job can be resubmitted after a walltime limit.

Environment: OUTDIR (.), MAXDIMS ("200 400 800 1200 1600 2000"), SWEEPS (6), CUTOFF (1e-10), BLAS_THREADS (16),
BLOCKSPARSE_THREADS (1 = ITensors threaded block-sparse contractions; run with julia -t <n>).
Reference: E/N = −0.673487(4) (S·S), Sandvik, PRB 56, 11678 (1997), L = 8.
=#
using ITensors, ITensorMPS, LinearAlgebra, Printf, Serialization, Dates
include(joinpath(@__DIR__, "lattices.jl"))

mutable struct TruncObs <: AbstractObserver
    sweep::Int
    maxerr::Float64
end
function ITensorMPS.measure!(o::TruncObs; kwargs...)
    sw = kwargs[:sweep]; sw != o.sweep && (o.sweep = sw; o.maxerr = 0.0)
    sp = get(kwargs, :spec, nothing); sp === nothing || (o.maxerr = max(o.maxerr, truncerror(sp)))
    return nothing
end

function main()
    BLAS.set_num_threads(parse(Int, get(ENV, "BLAS_THREADS", "16")))
    get(ENV, "BLOCKSPARSE_THREADS", "1") == "1" && ITensors.enable_threaded_blocksparse(true)
    out = get(ENV, "OUTDIR", "."); mkpath(out)
    maxdims = parse.(Int, split(get(ENV, "MAXDIMS", "200 400 800 1200 1600 2000")))
    nsw = parse(Int, get(ENV, "SWEEPS", "6")); cut = parse(Float64, get(ENV, "CUTOFF", "1e-10"))
    lat = square(8); N = lat.N; Eref = -0.673487 * 4
    logf = joinpath(out, "dmrg_8x8.csv")
    isfile(logf) || open(f -> println(f, "D,sweeps,E_pauli,E_ss,dE_rel_vs_Sandvik1997,max_trunc_err,stage_s,cum_s,finished"), logf, "w")
    done = [parse(Int, split(l, ",")[1]) for l in readlines(logf)[2:end]]
    cum = isempty(done) ? 0.0 : parse(Float64, split(readlines(logf)[end], ",")[8])
    # start: last saved MPS, or a Néel product state
    if isempty(done)
        sites = siteinds("S=1/2", N; conserve_qns = true)
        A = lat.A
        psi = MPS(sites, [A[k] ? "Up" : "Dn" for k in 1:N])
    else
        psi, sites = deserialize(joinpath(out, "mps_D$(maximum(done)).jls"))
        println("resuming after D = $(maximum(done)) (cumulative $(round(cum, digits = 1)) s)")
    end
    os = OpSum()
    for (k, (i, j)) in enumerate(lat.bonds)
        J = lat.J[k]
        os += 4J, "Sz", i, "Sz", j; os += 2J, "S+", i, "S-", j; os += 2J, "S-", i, "S+", j
    end
    H = MPO(os, sites)
    @printf("%s | 8x8 square Heisenberg, N = %d, %d bonds | stages %s × %d sweeps | %d Julia threads, %d BLAS threads\n",
            Dates.format(now(), "yyyy-mm-dd HH:MM"), N, length(lat.bonds), join(maxdims, " "), nsw, Threads.nthreads(),
            BLAS.get_num_threads()); flush(stdout)
    for D in maxdims
        D in done && continue
        sw = Sweeps(nsw); setmaxdim!(sw, D); setcutoff!(sw, cut); setnoise!(sw, 1e-6, 1e-7, 1e-8, 0.0)
        obs = TruncObs(0, 0.0)
        t0 = time(); E, psi = dmrg(H, psi, sw; observer = obs, outputlevel = 1); dt = time() - t0; cum += dt
        serialize(joinpath(out, "mps_D$(D).jls"), (psi, sites))
        e = E / N
        open(logf, "a") do f
            println(f, join((D, nsw, e, e / 4, (e - Eref) / abs(Eref), obs.maxerr, dt, cum, Dates.format(now(), "yyyy-mm-ddTHH:MM")), ","))
        end
        @printf("STAGE D = %5d: E/N = %.7f (Pauli) = %.7f (S·S), %+.4f %% vs Sandvik 1997, trunc %.2e, %.1f h (cum %.1f h)\n",
                D, e, e / 4, 100 * (e - Eref) / abs(Eref), obs.maxerr, dt / 3600, cum / 3600); flush(stdout)
    end
    println("DMRG_COMPLETE")
end

main()
