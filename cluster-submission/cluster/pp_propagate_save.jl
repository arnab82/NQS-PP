#!/usr/bin/env julia
#=
pp_propagate_save.jl -- propagate W(t) = σ^a_c(t) once and save it after every time step (pauli_w_io.jl format), for
contraction chunks that read it (pp_nqs_fused.jl with W_DIR). Same Hamiltonian, Trotter step and truncation as
pp_nqs_fused.jl; no RBM, no samples.

Environment: LATTICE/LX/LY/... (or NX), OBSERVABLE, SOURCE_SITE, PAULI_CUTOFF, WEIGHT_TRUNCATION, TRUNCATION, T_MAX, DT,
MAX_TERMS (stop after the first step above it), W_DIR (output folder), RUN_LABEL.
Writes W_DIR/W_<RUN_LABEL>_t<step>.bin, W_DIR/propagate_<RUN_LABEL>.csv (t, n_terms, prop_s, write_s, rss_GB, norm =
Σ|c|² retained, norm_at_cap = part of it on strings at the weight cap), and
W_DIR/DONE_<RUN_LABEL> (last step written) at the end. Steps already on disk are recomputed (propagation is not resumed).

Restart and split (2026-11-13). START_STEP=s reads the saved W(t_s) (IN_DIR, default W_DIR; IN_LABEL, default RUN_LABEL)
instead of starting from σ^a_c, and continues from step s+1. With NPARTS=k and PART=i (1..k) only the strings whose
hash(z, x) mod k = i − 1 are kept: W(t_s) = Σ_i W_i exactly, and since the evolution is linear, W(t) = Σ_i U†W_i U. Each
part is evolved on its own node (memory ≈ 1/k at the restart; strings generated from different parts can coincide later,
so the saving shrinks with time). Truncation acts per part: the weight cap is per string and therefore identical; the
coefficient cutoff drops a string from a part when |c_i| < ε even if the merged coefficient would be larger (error per
string ≤ k ε, the order of the cutoff itself). Part files are named W_<RUN_LABEL>_t<step>.bin as usual; use
RUN_LABEL=<label>_p<i>of<k> so that pp_nqs_fused.jl finds and sums them (same samples per task and step).
    START_STEP=7 IN_LABEL=xtx_6x6_J20.5_cut1e-6_w10_a8 NPARTS=2 PART=1 RUN_LABEL=xtx_6x6_J20.5_cut1e-6_w10_a8_p1of2 T_MAX=0.45 ...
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

"""
    load_w_part(path, N, WT, k, i) -> SparsePauliVector

Saved operator, keeping only the strings with hash(z, x) mod k == i − 1 (all of them for k = 1). The file is sorted by
(z, x) and a subset of a sorted list is sorted, so the live arrays are filled directly (no sort, no merge).
"""
function load_w_part(path, N, WT, k, i)
    open(path, "r") do io
        Nf, wb, n, t = read_w_header(io)
        Nf == N && wb == sizeof(WT) || error("$path: N = $Nf, word bytes $wb; expected N = $N, $(sizeof(WT))")
        z = Vector{WT}(undef, n); x = Vector{WT}(undef, n); c = Vector{ComplexF64}(undef, n)
        read!(io, z); read!(io, x); read!(io, c)
        keep = k == 1 ? trues(n) : BitVector([mod(hash((z[e], x[e])), k) == i - 1 for e in 1:n])
        m = count(keep); cap = max(16, ceil(Int, 2.0 * m))
        v = PauliOperators._alloc_spv(N, WT, ComplexF64, cap, cap)
        v.z[1:m] .= z[keep]; v.x[1:m] .= x[keep]; v.c[1:m] .= c[keep]; v.n = m
        return v
    end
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
    s0 = env_int("START_STEP", 0); nparts = env_int("NPARTS", 1); part = env_int("PART", 1)
    if s0 > 0
        W = load_w_part(wfile(env_str("IN_DIR", wdir), env_str("IN_LABEL", label), s0), N, WT, nparts, part)
        @printf("restart from step %d (t = %.3f): part %d of %d, %d strings\n", s0, s0 * dt, part, nparts, W.n); flush(stdout)
    end
    rm(joinpath(wdir, "DONE_$label"); force = true)
    @printf("STARTED %s | %s %s, source %d | %s | t ≤ %.2f dt %.2f | %d threads -> %s\n", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"),
            lat === nothing ? "$(L)x$(L)" : lat.name, obs, c, string(tr), tmax, dt, Threads.nthreads(), wdir); flush(stdout)
    log = open(joinpath(wdir, "propagate_$label.csv"), "w"); println(log, "t,n_terms,prop_s,write_s,rss_GB,norm,norm_at_cap")
    last = -1
    for step in s0:round(Int, tmax / dt)
        t = step * dt; tp = 0.0
        step > s0 && (t1 = time(); strang_step!(W, H_terms, dt, tr); tp = time() - t1)
        (s0 > 0 && step == s0) && continue          # the restart step is the input file itself
        t1 = time(); save_w(wfile(wdir, label, step), W, N, t); tw = time() - t1
        rss = Sys.maxrss() / 2^30; last = step
        # retained Hilbert–Schmidt norm Σ|c|² (= 1 − weight discarded so far, since W(0) is one string and rotations are
        # unitary) and the part of it sitting at the weight cap (strings that the next rotations can push over the cap)
        nrm = 0.0; ncap = 0.0; wcap = env_int("WEIGHT_TRUNCATION", 6)
        @inbounds for e in 1:W.n
            a2 = abs2(W.c[e]); nrm += a2
            wcap > 0 && count_ones(W.x[e] | W.z[e]) >= wcap && (ncap += a2)
        end
        println(log, join((t, W.n, tp, tw, rss, nrm, ncap), ",")); flush(log)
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
