#!/usr/bin/env julia
#=
pp_qmc_contract.jl -- PP-QMC contraction chunk: the saved W(t) of pp_propagate_save.jl (W_DIR/W_<label>_t<step>.bin)
contracted with valence-bond projector QMC samples of the ground state (sign-free bipartite Heisenberg models: square,
bilayer). The QMC counterpart of the contraction stage of pp_nqs_fused.jl; output in the same CSV format, so
combine_nqs_corr.jl pools the chunks unchanged (method = "vb_qmc").

    LATTICE=bilayer LX=6 LY=6 J1=1 J2=1 W_DIR=<dir> W_LABEL=<label> OBSERVABLE=xtx SOURCE_SITE=1 N_SAMPLES=500 \
    QMC_M=<projection length, default 10 N> SAMPLE_CHUNK=$SLURM_ARRAY_TASK_ID T_MAX=0.4 \
        julia --project=<env> -t 64 pp_qmc_contract.jl <out.csv>

Per chunk: own VB loop-update Markov chain (seed = 1000 + chunk, projection QMC_M = 20 N per side by default; 4×4: no bias
at m = 10–40 N), QMC_THERM sweeps of equilibration, N_SAMPLES configurations QMC_EVERY sweeps apart; per-chunk sd from NBIN internal bins (sd = std of bin means × √(bin size)). Kernel: contract_vb_fast! (closed form, O(weight) bit operations per string and
configuration; equal to contract_vb! to rounding, qmc/test_fast_kernel_4x4.jl). x-channel: the strings
are relabelled X→Z→Y→X and contracted with σᶻ_j (exact: every VB configuration is a product of singlets, check
qmc/test_relabel_4x4.jl). The ground state must be a singlet on a bipartite lattice (A–B bonds only).
=#
include(joinpath(@__DIR__, "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "pauli_w_io.jl")); include(joinpath(@__DIR__, "..", "qmc", "vb_pp_qmc.jl"))
using PauliOperators, Printf, Dates
const PPW_HEADER = 36
out = ARGS[1]
l = lattice_from_env(); l === nothing && error("set LATTICE"); N = l.N
wdir = env_str("W_DIR", ""); label = env_str("W_LABEL", ""); obs = env_str("OBSERVABLE", "ztz")
c = env_int("SOURCE_SITE", 1); ns = env_int("N_SAMPLES", 500); chunk = env_int("SAMPLE_CHUNK", 1)
m = env_int("QMC_M", 20N); therm = env_int("QMC_THERM", 2000); every = env_int("QMC_EVERY", 1); nbin = env_int("NBIN", 10)
tmax = env_float("T_MAX", 10.0); dt = env_float("DT", 0.05); block = env_int("W_BLOCK", 1 << 22)
obs in ("xtx", "ztz") || error("OBSERVABLE must be xtx or ztz")
WT = PauliOperators.word_type(N)
@printf("STARTED %s | PP-QMC %s %s, source %d, chunk %d: %d samples (m = %d, %d bins) | W_DIR %s | %d threads\n",
        Dates.format(now(), "yyyy-mm-dd HH:MM:SS"), l.name, obs, c, chunk, ns, m, nbin, wdir, Threads.nthreads()); flush(stdout)
t0 = time(); S = vb_samples_loop(l; m = m, n = ns, therm = therm, every = every, seed = 1000 + chunk)   # loop updates (Sandvik & Evertz 2010)
@printf("VB samples: %.1f s\n", time() - t0); flush(stdout)
bins = [vb_prep(l, S[(b-1)*(ns÷nbin)+1:b*(ns÷nbin)], WT) for b in 1:nbin]   # closed-form kernel, prepared once per job
"contract one saved operator file, streamed in blocks; returns per-bin C_j"
function contract_file(path)
    Cb = [zeros(ComplexF64, N) for _ in 1:nbin]; n = 0; t = 0.0
    open(path, "r") do io
        String(read(io, 4)) == "PPW1" || error("$path: not a PPW1 file")
        Nf = read(io, Int64); wb = read(io, Int64); n = read(io, Int64); t = read(io, Float64)
        (Nf == N && wb == sizeof(WT)) || error("$path: N = $Nf, word bytes $wb")
        h = position(io); oz = h; ox = h + n * sizeof(WT); oc = ox + n * sizeof(WT)
        zb = Vector{WT}(undef, min(block, max(n, 1))); xb = similar(zb); cb = Vector{ComplexF64}(undef, length(zb))
        for s in 0:block:n-1
            k = min(block, n - s)
            seek(io, oz + s * sizeof(WT)); read!(io, view(zb, 1:k))
            seek(io, ox + s * sizeof(WT)); read!(io, view(xb, 1:k))
            seek(io, oc + s * 16);         read!(io, view(cb, 1:k))
            if obs == "xtx"
                @inbounds for e in 1:k; xb[e], zb[e] = relabel_xzy(xb[e], zb[e]); end
            end
            Wb = (n = k, x = xb, z = zb, c = cb)
            for b in 1:nbin; contract_vb_fast!(Cb[b], Wb, bins[b], l); end
        end
    end
    Cb, n, t
end
open(out, "w") do io
    println(io, "time,source_site,site,observable,method,alpha,n_samples,sample_chunk,seed,n_terms,n_groups,Re,Im,sd_Re,sd_Im,err_Re,err_Im")
    for step in 0:round(Int, tmax / dt)
        path = wfile(wdir, label, step)
        isfile(path) || (@printf("no %s: stopping at step %d\n", path, step - 1); break)
        t1 = time(); Cb, n, t = contract_file(path)
        Cm = sum(Cb) ./ nbin; bs = ns ÷ nbin
        for j in 1:N
            v = [Cb[b][j] for b in 1:nbin]
            sdr = sqrt(sum(abs2, real.(v) .- real(Cm[j])) / (nbin - 1)) * sqrt(bs); sdi = sqrt(sum(abs2, imag.(v) .- imag(Cm[j])) / (nbin - 1)) * sqrt(bs)
            @printf(io, "%.6f,%d,%d,%s,vb_qmc,0,%d,%d,%d,%d,0,%.12g,%.12g,%.6g,%.6g,%.6g,%.6g\n", step * dt, c, j, obs, ns, chunk, 1000 + chunk, n,
                    real(Cm[j]), imag(Cm[j]), sdr, sdi, sdr / sqrt(ns), sdi / sqrt(ns))
        end
        flush(io)
        @printf("t=%.2f  |W| = %d  C_c = %+.5f  %.1f s\n", step * dt, n, real(Cm[c]), time() - t1); flush(stdout)
    end
end
@printf("COMPLETED %s\n", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"))
