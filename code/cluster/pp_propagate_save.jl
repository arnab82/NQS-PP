#!/usr/bin/env julia
#=
pp_propagate_save.jl -- propagate W(t) = σ^a_c(t) once and save it after every time step (pauli_w_io.jl format), for
contraction chunks that read it (pp_nqs_fused.jl with W_DIR). Same Hamiltonian, Trotter step and truncation as
pp_nqs_fused.jl; no RBM, no samples.

Environment: LATTICE/LX/LY/... (or NX), OBSERVABLE, SOURCE_SITE, PAULI_CUTOFF, WEIGHT_TRUNCATION, TRUNCATION, T_MAX, DT,
MAX_TERMS (stop after the first step above it), W_DIR (output folder), RUN_LABEL.
Writes W_DIR/W_<RUN_LABEL>_t<step>.bin, W_DIR/propagate_<RUN_LABEL>.csv (t, n_terms, prop_s, write_s, rss_GB), and
W_DIR/DONE_<RUN_LABEL> (last step written) at the end. Steps already on disk are recomputed (propagation is not resumed).
=#
include(joinpath(@__DIR__, "pp_nqs_lib.jl"))
using PauliOperators, Dates, Printf
include(joinpath(@__DIR__, "lattices_pauli.jl"))
include(joinpath(@__DIR__, "pauli_w_io.jl"))

function strang_step!(W, H_terms, dt, tr)
    for (P, h) in H_terms
        evolve!(W, P, real(h) * dt); truncate!(W, tr)
    end
    for (P, h) in Iterators.reverse(H_terms)
        evolve!(W, P, real(h) * dt); truncate!(W, tr)
    end
    return W
end

function main()
    lat = lattice_from_env()
    L = env_int("NX", 8); N = lat === nothing ? L * L : lat.N
    c = env_int("SOURCE_SITE", 1)
    obs = lowercase(env_str("OBSERVABLE", "xtx")); obs in ("xtx", "yty", "ztz") || error("OBSERVABLE must be xtx, yty or ztz")
    cutoff = env_float("PAULI_CUTOFF", 1e-6); wmax = env_int("WEIGHT_TRUNCATION", 6)
    tmax = env_float("T_MAX", 0.4); dt = env_float("DT", 0.05); maxterms = env_float("MAX_TERMS", 0.0)
    wdir = env_str("W_DIR", ""); isempty(wdir) && error("set W_DIR"); mkpath(wdir)
    label = env_str("RUN_LABEL", "pp")
    if lat === nothing
        H = PauliSum(N)
        for (a, b) in square_bonds(L, L)
            H += Pauli(N, X = [a, b]) + Pauli(N, Y = [a, b]) + Pauli(N, Z = [a, b])
        end
        H_terms = sort(collect(H), by = p -> pauli_text(p.first, N))
    else
        H_terms = pauli_hamiltonian(lat)
    end
    tr = haskey(ENV, "TRUNCATION") && !isempty(strip(ENV["TRUNCATION"])) ? truncation_from_spec(ENV["TRUNCATION"]) :
         wmax > 0 ? CompositeTruncation([CoeffTruncation(cutoff), WeightTruncation(wmax)]) : CoeffTruncation(cutoff)
    WT = PauliOperators.word_type(N); W0 = PauliSum(N, ComplexF64); bc = WT(1) << (c - 1)
    obs == "xtx" ? (W0[PauliBasis{N,WT}(WT(0), bc)] = 1.0) : obs == "yty" ? (W0[PauliBasis{N,WT}(bc, bc)] = 1.0) :
                   (W0[PauliBasis{N,WT}(bc, WT(0))] = 1.0)
    W = SparsePauliVector(W0; capacity_factor = 8.0)
    rm(joinpath(wdir, "DONE_$label"); force = true)
    @printf("STARTED %s | %s %s, source %d | %s | t ≤ %.2f dt %.2f | %d threads -> %s\n", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"),
            lat === nothing ? "$(L)x$(L)" : lat.name, obs, c, string(tr), tmax, dt, Threads.nthreads(), wdir); flush(stdout)
    log = open(joinpath(wdir, "propagate_$label.csv"), "w"); println(log, "t,n_terms,prop_s,write_s,rss_GB")
    last = -1
    for step in 0:round(Int, tmax / dt)
        t = step * dt; tp = 0.0
        step > 0 && (t1 = time(); strang_step!(W, H_terms, dt, tr); tp = time() - t1)
        t1 = time(); save_w(wfile(wdir, label, step), W, N, t); tw = time() - t1
        rss = Sys.maxrss() / 2^30; last = step
        println(log, join((t, W.n, tp, tw, rss), ",")); flush(log)
        @printf("%6.3f %12d  prop %8.1fs  write %6.1fs  RSS %6.1f GB\n", t, W.n, tp, tw, rss); flush(stdout)
        if maxterms > 0 && W.n > maxterms
            @printf("|W| = %d exceeds MAX_TERMS = %.0f: stopping after t = %.3f\n", W.n, maxterms, t); break
        end
    end
    close(log)
    open(f -> println(f, last), joinpath(wdir, "DONE_$label"), "w")
    @printf("COMPLETED %s (last step %d)\n", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"), last)
end

main()
