#!/usr/bin/env julia
#=
nqs_corr.jl -- one array task of the PP-NQS correlation stage.

Reads the X_c(t) trajectory CSV written by the PP-MPS build stage, samples the RBM ground
state, and writes C_j(t) = ⟨ψ|X_c(t) X_j|ψ⟩ for every site j and every time of this task.

Task decomposition (SLURM array):  task = (time chunk, sample chunk)
    TIME_N_CHUNKS × SAMPLE_N_CHUNKS tasks; with SLURM_ARRAY_TASK_ID = k (1-based):
        time chunk   = (k − 1) ÷ SAMPLE_N_CHUNKS + 1
        sample chunk = (k − 1) % SAMPLE_N_CHUNKS + 1
    Each task draws N_SAMPLES fresh samples with seed SEED + 1000·sample_chunk + time_chunk,
    so every (time, chunk) has independent errors; combine_nqs_corr.jl pools the chunks.

Environment:
    NX, NY, SOURCE_SITE        lattice and the site c of X_c (checked against the t = 0 row)
    PAULI_CSV                  required: xt_evolution_<nx>x<ny>_N<N>_cut<label>.csv
    RBM_FILE, ALPHA            required: parameters from train_rbm.jl
    N_SAMPLES (20000), SEED (1), NCHAINS (64), NBURN (50), THIN (2)
    TIME_MIN (0), TIME_MAX (1e9), TIME_N_CHUNKS (1), SAMPLE_N_CHUNKS (1)
    OUTDIR (./nqs_results), RUN_LABEL (nqs)
Output: OUTDIR/nqs_corr_<RUN_LABEL>_t<chunk>_s<chunk>.csv (resumable: finished times are skipped)
=#
using PauliNQS, PauliOperators, LinearAlgebra, Random, Printf, Statistics
using Dates

function main()
    nx = env_int("NX", 10); ny = env_int("NY", 10); N = nx * ny
    c = env_int("SOURCE_SITE", 1)
    csv = env_str("PAULI_CSV", ""); isfile(csv) || error("PAULI_CSV not found: '$csv'")
    rbm_file = env_str("RBM_FILE", ""); isfile(rbm_file) || error("RBM_FILE not found: '$rbm_file'")
    α = env_int("ALPHA", 2)
    ns = env_int("N_SAMPLES", 20000); seed0 = env_int("SEED", 1)
    nchains = env_int("NCHAINS", 64); nburn = env_int("NBURN", 50); thin = env_int("THIN", 2)
    nT = env_int("TIME_N_CHUNKS", 1); nS = env_int("SAMPLE_N_CHUNKS", 1)
    task = env_int("TASK_ID", env_int("SLURM_ARRAY_TASK_ID", 1))
    tchunk = (task - 1) ÷ nS + 1; schunk = (task - 1) % nS + 1
    tchunk <= nT || error("task $task exceeds TIME_N_CHUNKS × SAMPLE_N_CHUNKS = $(nT * nS)")
    outdir = env_str("OUTDIR", joinpath(pwd(), "nqs_results")); mkpath(outdir)
    label = env_str("RUN_LABEL", "nqs")
    outf = joinpath(outdir, "nqs_corr_$(label)_t$(tchunk)_s$(schunk).csv")

    ts_all = filter(t -> env_float("TIME_MIN", 0.0) - 1e-9 <= t <= env_float("TIME_MAX", 1e9) + 1e-9, csv_times(csv))
    isempty(ts_all) && error("no times in range in $csv")
    ts = ts_all[chunk_range(length(ts_all), tchunk, nT)]
    done = Set{Float64}()
    if isfile(outf)
        for line in Iterators.drop(eachline(outf), 1)
            p = split(line, ',')
            length(p) > 1 && push!(done, round(parse(Float64, p[1]), digits = 6))
        end
    end
    @printf("STARTED %s | %dx%d, X_%d(t), task %d -> time chunk %d/%d %s, sample chunk %d/%d | %d threads\n",
            Dates.format(now(), "yyyy-mm-dd HH:MM:SS"), nx, ny, c, task, tchunk, nT, string(ts), schunk, nS,
            Threads.nthreads())
    println("PAULI_CSV=$csv\nRBM_FILE=$rbm_file\nOUT=$outf"); flush(stdout)

    r = RBM(N, α, square_sublattice(nx, ny))
    p = Vector{Float64}(undef, nparams(r)); read!(rbm_file, p); setparams!(r, p)
    tab = FlipTables(r)
    seed = seed0 + 1000 * schunk + tchunk
    t0 = time()
    σs, acc = sample(r, ns; nchains = nchains, nburn = nburn, thin = thin, rng = Xoshiro(seed))
    @printf("sampled %d configurations (seed %d) in %.1fs, acceptance %.3f\n", size(σs, 2), seed, time() - t0, acc)
    flush(stdout)

    newfile = !isfile(outf)
    io = open(outf, "a")
    newfile && println(io, "time,source_site,site,observable,method,alpha,n_samples,sample_chunk,seed,n_terms,n_groups,Re,Im,sd_Re,sd_Im,err_Re,err_Im")
    for t in ts
        round(t, digits = 6) in done && (println("t=$t already done, skipping"); continue)
        t1 = time()
        groups, n, tl = read_time_slice(csv, t)
        if tl == 0
            (n == 1 && groups[1].flips == Int16[c]) || error("t = 0 row is not X_$c: check SOURCE_SITE")
        end
        tr = time() - t1
        μ, sdr, sdi = estimate_corr_all_j(r, σs, groups; tab = tab)
        Ns = size(σs, 2)
        for j in 1:N
            @printf(io, "%.6f,%d,%d,xtx,nqs_rbm,%d,%d,%d,%d,%d,%d,%.12g,%.12g,%.6g,%.6g,%.6g,%.6g\n",
                    tl, c, j, α, Ns, schunk, seed, n, length(groups), real(μ[j]), imag(μ[j]),
                    sdr[j], sdi[j], sdr[j] / sqrt(Ns), sdi[j] / sqrt(Ns))
        end
        flush(io)
        @printf("t=%.4f | %d strings, %d flip groups | read %.1fs, contract %.1fs | C_c = %.5f%+.5fi | RSS %.1f GB\n",
                tl, n, length(groups), tr, time() - t1 - tr, real(μ[c]), imag(μ[c]), Sys.maxrss() / 2^30)
        flush(stdout)
        groups = nothing; GC.gc()
    end
    close(io)
    @printf("COMPLETED %s\n", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"))
end

main()
