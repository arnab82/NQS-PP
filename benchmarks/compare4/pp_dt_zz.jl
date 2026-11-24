#!/usr/bin/env julia
#=
pp_dt_zz.jl -- 4x4 W(t) = Z_c(t) at a small Trotter step for the TDVP comparison (same Strang order and truncation as
pp_propagate_save.jl / test_lattice_pp_exact.jl, zz channel only).  Every SAVE_EVERY steps (t on the 0.05 grid):
  (1) saves W to W_DIR/W_<RUN_LABEL>_t<k>.bin with k = step / SAVE_EVERY, so pp_nqs_fused.jl (DT = 0.05) reads it unchanged;
  (2) contracts W with the EXACT ground state (no NQS, no sampling: truncation and Trotter error only) -> OUT csv.
    LATTICE=j1j2 LX=4 LY=4 J2=0.5 PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=10 DT=0.005 SAVE_EVERY=10 T_MAX=0.3 \
      W_DIR=Wdt005 RUN_LABEL=ztz_j1j2_4x4_J20.5_w10_dt005 OUT=ppexact_dt005_j1j2.csv julia -t 4 --project=env pp_dt_zz.jl
Writes OUT: time,site,zz_re,zz_im,n_terms
=#
using PauliNQS, PauliOperators, LinearAlgebra, Printf, Dates

function strang_step!(W, H_terms, dt, tr)
    for (P, h) in H_terms; evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    for (P, h) in Iterators.reverse(H_terms); evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    return W
end

l = lattice_from_env(); l === nothing && error("set LATTICE"); N = l.N; c = env_int("SOURCE_SITE", 1)
dt = env_float("DT", 0.005); every = env_int("SAVE_EVERY", 10); tmax = env_float("T_MAX", 0.3)
cutoff = env_float("PAULI_CUTOFF", 1e-6); wmax = env_int("WEIGHT_TRUNCATION", 8); maxterms = env_float("MAX_TERMS", 0.0)   # stop guard (memory)
tr = wmax > 0 ? CompositeTruncation([CoeffTruncation(cutoff), WeightTruncation(wmax)]) : CoeffTruncation(cutoff)
wdir = env_str("W_DIR", ""); isempty(wdir) && error("set W_DIR"); mkpath(wdir); label = env_str("RUN_LABEL", "pp"); out = env_str("OUT", "ppexact.csv")
H_terms = pauli_hamiltonian(l)
WT = PauliOperators.word_type(N); W0 = PauliSum(N, ComplexF64); W0[PauliBasis{N,WT}(WT(1) << (c - 1), WT(0))] = 1.0
W = SparsePauliVector(W0; capacity_factor = 8.0)
E0, ψd = exact_ground_state(l); ψ = ComplexF64.(ψd)
@printf("STARTED %s | %s | %s | dt %.4f, save every %d steps, t <= %.2f | %d threads\n", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"),
        l.name, string(tr), dt, every, tmax, Threads.nthreads()); flush(stdout)
open(out, "w") do io
    println(io, "time,site,zz_re,zz_im,n_terms")
    t0 = time()
    for step in 0:round(Int, tmax / dt)
        step > 0 && strang_step!(W, H_terms, dt, tr)
        step % every == 0 || continue
        k = step ÷ every; t = step * dt
        save_w(wfile(wdir, label, k), W, N, t)
        terms = [(Int(W.z[e]), Int(W.x[e]), W.c[e]) for e in 1:W.n]
        nrm = sum(abs2, view(W.c, 1:W.n))
        for j in 1:N
            Cz = contract_dense_wht(ψ, ψ, terms; zV = 1 << (j - 1))
            @printf(io, "%.6f,%d,%.12g,%.12g,%d\n", t, j, real(Cz), imag(Cz), W.n)
        end
        flush(io); @printf("t = %.3f  |W| = %d  norm %.8f  RSS %.1f GB  wall %.0f s\n", t, W.n, nrm, Sys.maxrss() / 2^30, time() - t0); flush(stdout)
        if maxterms > 0 && W.n > maxterms
            @printf("|W| = %d > MAX_TERMS = %.0f: stopping after t = %.3f\n", W.n, maxterms, t); break
        end
    end
end
open(f -> println(f, round(Int, tmax / dt) ÷ every), joinpath(wdir, "DONE_$label"), "w")
println("COMPLETED ", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"))
