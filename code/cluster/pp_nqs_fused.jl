#!/usr/bin/env julia
#=
pp_nqs_fused.jl -- PP-NQS for an L×L PBC Heisenberg lattice in one process, no trajectory CSV:
propagate W(t) = X_c(t) (2nd-order Trotter, PauliOperators SparsePauliVector) and, after every
step, contract it with the RBM ground state for every site j:  C_j(t) = ⟨ψ|X_c(t) X_j|ψ⟩.

One SLURM array task = one independent sample chunk (seed SEED + 1000·chunk). Propagation is
cheap and is simply repeated in every task; the chunks are pooled by combine_nqs_corr.jl.

Environment:
    NX (=NY)                 lattice size L                                  (default 8)
    LATTICE, LX, LY, ...     any lattice of lattices.jl instead (lattice_from_env); the RBM must come from
                             train_rbm.jl with the same settings. Writes OUTDIR/geometry_<RUN_LABEL>.csv.
    OBSERVABLE               xtx: ⟨X_c(t) X_j⟩   ztz: ⟨Z_c(t) Z_j⟩             (xtx)
                             (an SU(2)-broken RBM needs both: C_iso = (2 C^xx + C^zz)/3, see isotropic_corr.py)
    SOURCE_SITE              site c of X_c                                   (default 1)
    PAULI_CUTOFF, WEIGHT_TRUNCATION   truncation (WEIGHT_TRUNCATION=0: coefficient only)  (1e-6, 6)
    TRUNCATION               general spec (overrides the two above), parts joined by '+': coeff=, weight=, xweight=,
                             majorana=, damped=α:thr, xdamped=α:thr, adaptive=max:min, stochastic=ε, sample=n
                             (see truncation_from_spec in lattices_pauli.jl)
    T_MAX, DT                times 0, DT, …, T_MAX                            (0.4, 0.05)
    RBM_FILE, ALPHA          parameters from train_rbm.jl                     (required, 4)
    COMPLEX                  1 = complex RBM (train_rbm.jl COMPLEX=1)         (0)
    PROJECTED                1 = C4v-projected RBM (../train_projected.jl; square-type L×L lattices)  (0)
    PROJ_FAST                1 = fast projected contraction: one site per point-group orbit around the source (the
                             others copy it), table-based ratios; 0 = generic path over all sites (1)
    N_SAMPLES, SEED          samples per task                                 (20000, 1)
    SAMPLE_N_CHUNKS          array size (task id from SLURM_ARRAY_TASK_ID / TASK_ID)   (1)
    NCHAINS, NBURN, THIN     Metropolis settings                              (64, 100, 2)
    RESAMPLE                 1 = fresh samples at every time (seed + 7919·step): the sampling error becomes
                             independent between times (white), which rank ≥ 2 PSD-Prony tolerates; with one
                             shared sample set it is smooth in t and fakes extra poles               (0)
    MAX_TERMS                stop cleanly if |W| exceeds this (0 = no limit) (0)
    W_DIR, W_LABEL           read W(t) saved by pp_propagate_save.jl (W_DIR/W_<W_LABEL>_t<step>.bin, W_LABEL default
                             RUN_LABEL) instead of propagating: stops at the first time with no saved operator ("")
    OUTDIR, RUN_LABEL        output folder and label                          (./nqs_results, pp_nqs)
Output (resumable: finished times are skipped, their propagation is redone):
    OUTDIR/nqs_corr_<RUN_LABEL>_t1_s<chunk>.csv     same columns as nqs_corr.jl (combine_nqs_corr.jl input)
    OUTDIR/timing_<RUN_LABEL>_s<chunk>.csv          t, n_terms, n_groups, prop_s, group_s, contract_s, rss_GB
Conventions = PP-MPS: snake sites, PBC, H = Σ(XX+YY+ZZ), Hamiltonian terms ordered by I/X/Y/Z string.
=#
include(joinpath(@__DIR__, "pp_nqs_lib.jl"))
using PauliOperators
using Dates

include(joinpath(@__DIR__, "lattices_pauli.jl"))   # pauli_text, pauli_hamiltonian
include(joinpath(@__DIR__, "pauli_w_io.jl"))       # W_DIR: read the operator saved by pp_propagate_save.jl

"Flip groups straight from the SparsePauliVector (any word width)."
function spv_groups_any(W, N)
    g = Dict{Vector{Int16},FlipGroupPP}()
    o = one(eltype(W.x))
    @inbounds for e in 1:W.n
        x = W.x[e]; z = W.z[e]
        F = Int16[]; Z = Int16[]; ny = 0
        for q in 1:N
            xb = (x >> (q - 1)) & o == o; zb = (z >> (q - 1)) & o == o
            xb && push!(F, q); zb && push!(Z, q); (xb && zb) && (ny += 1)
        end
        grp = get!(() -> FlipGroupPP(F, Int16[], Int32[1], ComplexF64[]), g, F)
        append!(grp.zsites, Z); push!(grp.zoff, Int32(length(grp.zsites) + 1)); push!(grp.ct, W.c[e] * (-im)^ny)
    end
    return collect(values(g))
end

"One Strang step: every term forward then in reverse, truncating after each rotation (= trotter_core.jl)."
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
    channel = obs == "xtx" ? :xx : obs == "yty" ? :yy : :zz
    cutoff = env_float("PAULI_CUTOFF", 1e-6); wmax = env_int("WEIGHT_TRUNCATION", 6)
    tmax = env_float("T_MAX", 0.4); dt = env_float("DT", 0.05)
    rbm_file = env_str("RBM_FILE", ""); isfile(rbm_file) || error("RBM_FILE not found: '$rbm_file'")
    ppfile = replace(rbm_file, r"\.bin$" => ".pp"); haspp = isfile(ppfile)    # RBM × pair product (train_projected.jl PP=1)
    α = env_int("ALPHA", 4)
    ns = env_int("N_SAMPLES", 20000); seed0 = env_int("SEED", 1)
    nS = env_int("SAMPLE_N_CHUNKS", 1); chunk = env_int("TASK_ID", env_int("SLURM_ARRAY_TASK_ID", 1))
    chunk <= nS || error("task $chunk > SAMPLE_N_CHUNKS = $nS")
    maxterms = env_float("MAX_TERMS", 0.0)
    wdir = env_str("W_DIR", "")
    outdir = env_str("OUTDIR", joinpath(pwd(), "nqs_results")); mkpath(outdir)
    label = env_str("RUN_LABEL", "pp_nqs"); wlabel = env_str("W_LABEL", label)
    outf = joinpath(outdir, "nqs_corr_$(label)_t1_s$(chunk).csv")
    timf = joinpath(outdir, "timing_$(label)_s$(chunk).csv")

    done = Set{Float64}()
    if isfile(outf)
        invalid_existing = false
        row_counts = Dict{Float64,Int}()
        for line in Iterators.drop(eachline(outf), 1)
            p = split(line, ',')
            if length(p) < 13
                invalid_existing = true; break
            end
            re = tryparse(Float64, p[12]); imv = tryparse(Float64, p[13])
            if re === nothing || imv === nothing || !isfinite(re) || !isfinite(imv)
                invalid_existing = true; break
            end
            tround = round(parse(Float64, p[1]), digits = 6)
            row_counts[tround] = get(row_counts, tround, 0) + 1
        end
        if invalid_existing
            stamp = Dates.format(now(), "yyyymmdd-HHMMSS")
            backup = outf * ".invalid-" * stamp
            mv(outf, backup)
            isfile(timf) && mv(timf, timf * ".invalid-" * stamp)
            empty!(done)
            println("archived non-finite prior output as $backup; recomputing from t=0")
        else
            union!(done, (t for (t, count) in row_counts if count == N))
        end
    end

    if lat === nothing
        H = PauliSum(N)
        for (a, b) in square_bonds(L, L)
            H += Pauli(N, X = [a, b]) + Pauli(N, Y = [a, b]) + Pauli(N, Z = [a, b])
        end
        H_terms = sort(collect(H), by = p -> pauli_text(p.first, N))
    else
        H_terms = pauli_hamiltonian(lat)
        chunk == 1 && write_geometry(joinpath(outdir, "geometry_$(label).csv"), lat)   # one writer per array
    end
    # TRUNCATION (any spec of truncation_from_spec, e.g. "coeff=1e-6+weight=8+damped=0.3:1e-7") overrides
    # PAULI_CUTOFF / WEIGHT_TRUNCATION
    tr = haskey(ENV, "TRUNCATION") && !isempty(strip(ENV["TRUNCATION"])) ? truncation_from_spec(ENV["TRUNCATION"]) :
         wmax > 0 ? CompositeTruncation([CoeffTruncation(cutoff), WeightTruncation(wmax)]) : CoeffTruncation(cutoff)

    T = env_bool("COMPLEX", false) ? ComplexF64 : Float64          # COMPLEX=1: RBM trained with COMPLEX=1 (frustrated models)
    r = RBM(N, α, lat === nothing ? square_sublattice(L, L) : lat.A; T = T); p = Vector{T}(undef, nparams(r)); read!(rbm_file, p); setparams!(r, p)
    all(isfinite, p) || error("RBM parameters in $rbm_file contain NaN/Inf (diverged training): retrain with FORCE_TRAIN=1")
    tab = FlipTables(r)
    projected = env_bool("PROJECTED", false)
    projfast = env_bool("PROJ_FAST", true)       # symmetry-distinct sites + table ratios (projected.jl); 0 = generic all-site path
    if projected
        include(joinpath(@__DIR__, "..", "projected.jl")); perms = Base.invokelatest(best_point_group, lat)
        irrf = filter(isfile, [rbm_file * ".irrep", replace(rbm_file, r"\.bin$" => "") * ".irrep"])   # train_projected.jl writes <stem>.irrep
        if (!haskey(ENV, "PG_CHARS") || ENV["PG_CHARS"] in ("scan", "auto")) && !isempty(irrf)        # irrep chosen at training
            ENV["PG_CHARS"] = strip(read(irrf[1], String))
        end
        get(ENV, "PG_CHARS", "") in ("scan", "auto") && error("PG_CHARS=$(ENV["PG_CHARS"]) but no .irrep file next to $(rbm_file): train with train_projected.jl first")
        perms = Base.invokelatest(load_spin_parity, perms, replace(rbm_file, r"\.bin$" => ""))   # <stem>.spinparity (train_projected.jl SPIN_PARITY)
        Main.SAMPLER_BONDS[] = lat.bonds; Main.BOND_MOVE_P[] = env_float("BOND_MOVES", 0.0)   # bond moves in psample (0 = off; Shastry–Sutherland: 0.5)
        Main.TERM_SIGN[] |> isempty || println("spin-parity projection: ", length(perms), " terms")
        println("point group |G| = $(length(perms)), irrep characters ", get(ENV, "PG_CHARS", "all +1"))
    end
    if haspp           # det F factor: supported by the fast projected contraction only (test/test_pp_contraction_4x4.jl)
        (projected && projfast) || error("$ppfile exists: the pair-product factor needs PROJECTED=1 PROJ_FAST=1")
        Main.PPF[] = Base.invokelatest(load_pp!, Base.invokelatest(PairProduct, lat), ppfile)
        metaf = replace(rbm_file, r"\.bin$" => ".ppmeta")
        isfile(metaf) && occursin("MARSHALL=0", read(metaf, String)) && (r.A .= false)     # trained without the Marshall prior
        println("pair-product factor loaded from $ppfile", all(!, r.A) ? " (no Marshall prior)" : "")
    end
    jasfile = replace(rbm_file, r"\.bin$" => ".jas")
    if isfile(jasfile)  # long-range Jastrow (train_projected.jl JASTROW=1): fast projected contraction only
        (projected && projfast) || error("$jasfile exists: the Jastrow factor needs PROJECTED=1 PROJ_FAST=1")
        Main.JASF[] = Base.invokelatest(load_jas!, Base.invokelatest(ProjJastrow, lat), jasfile)
        println("Jastrow factor loaded from $jasfile")
    end
    drawσ0(seed) = projected ? Base.invokelatest(psample, r, perms, ns; nchains = env_int("NCHAINS", 64), nburn = env_int("NBURN", 100),
                                                 thin = env_int("THIN", 2), rng = Xoshiro(seed)) :
                               sample(r, ns; nchains = env_int("NCHAINS", 64), nburn = env_int("NBURN", 100), thin = env_int("THIN", 2),
                                      rng = Xoshiro(seed))
    # DISCARD_BAD_CHAINS=1 (2026-11-14): drop chains sampling the spin-contaminated region of |ψ|² (projected.jl chain_filter;
    # BAD_CHAIN_DE per site above the median chain, default 0.5 Pauli, or BAD_CHAIN_EMAX absolute per site). Needs a lattice.
    function drawσ(seed)
        σa, acca = drawσ0(seed)
        (env_bool("DISCARD_BAD_CHAINS", false) && projected && lat !== nothing) || return σa, acca
        keep, ec, nk = Base.invokelatest(chain_filter, r, perms, σa, env_int("NCHAINS", 64), lat.bonds, lat.J;
                                         de = env_float("BAD_CHAIN_DE", 0.5), emax = env_float("BAD_CHAIN_EMAX", NaN))
        @printf("chain filter (seed %d): kept %d of %d chains; chain E/N median %.4f, kept max %.4f, dropped min %s\n", seed, nk, length(ec),
                sort(ec)[cld(length(ec), 2)], maximum(ec[ec .<= sort(ec)[cld(length(ec), 2)] + env_float("BAD_CHAIN_DE", 0.5)]),
                nk < length(ec) ? @sprintf("%.4f", minimum(ec[ec .> sort(ec)[cld(length(ec), 2)] + env_float("BAD_CHAIN_DE", 0.5)])) : "none")
        flush(stdout)
        return σa[:, keep], acca
    end
    seed = seed0 + 1000 * chunk
    t0 = time()
    σs, acc = drawσ(seed)
    tsamp = time() - t0
    Ns = size(σs, 2)
    (!isfinite(acc) || acc < 1e-3) && error("Metropolis acceptance $(acc): the RBM cannot be sampled (diverged or degenerate parameters)")
    nprobe = min(Ns, 128)
    stable_samples = if projected
        all(s -> isfinite(Base.invokelatest(plog, Base.invokelatest(pstate, r, perms, σs[:, s]))), 1:nprobe)
    else
        all(s -> isfinite(logpsi(r, σs[:, s])), 1:nprobe)
    end
    stable_samples || error("sampled RBM amplitudes contain NaN/Inf; retrain this network from a fresh checkpoint")
    resample = env_bool("RESAMPLE", false)
    draw(step) = drawσ(seed + 7919 * step)

    WT = PauliOperators.word_type(N)
    W0 = PauliSum(N, ComplexF64)
    bc = WT(1) << (c - 1)
    obs == "xtx" ? (W0[PauliBasis{N,WT}(WT(0), bc)] = 1.0) :                   # X_c: x-bit
    obs == "yty" ? (W0[PauliBasis{N,WT}(bc, bc)] = 1.0) :                      # Y_c: z- and x-bit
                   (W0[PauliBasis{N,WT}(bc, WT(0))] = 1.0)                     # Z_c: z-bit
    W = SparsePauliVector(W0; capacity_factor = 8.0)

    @printf("STARTED %s | %s %s, source %d | %s | t ≤ %.2f dt %.2f | RBM α=%d %s | chunk %d/%d, %d samples (seed %d) in %.1fs, acc %.3f | %d threads\n",
            Dates.format(now(), "yyyy-mm-dd HH:MM:SS"), lat === nothing ? "$(L)x$(L)" : lat.name, obs, c, string(tr), tmax, dt, α, basename(rbm_file), chunk, nS,
            Ns, seed, tsamp, acc, Threads.nthreads())
    println("OUT=$outf"); flush(stdout)
    newf = !isfile(outf); io = open(outf, "a")
    newf && println(io, "time,source_site,site,observable,method,alpha,n_samples,sample_chunk,seed,n_terms,n_groups,Re,Im,sd_Re,sd_Im,err_Re,err_Im")
    newt = !isfile(timf); tio = open(timf, "a")
    newt && println(tio, "t,n_terms,n_groups,prop_s,group_s,contract_s,rss_GB,threads,samples,sample_s")
    @printf("%6s %10s %8s %8s %8s %9s %22s %7s\n", "t", "|W|", "groups", "prop", "group", "contract", "C_c(t)", "RSS GB")
    for step in 0:round(Int, tmax / dt)
        t = step * dt
        tp = 0.0
        if step > 0 && isempty(wdir)
            t1 = time(); strang_step!(W, H_terms, dt, tr); tp = time() - t1
        end
        if round(t, digits = 6) in done
            @printf("%6.3f %10d   (already done, skipped)\n", t, isempty(wdir) ? W.n : -1); continue
        end
        parts = (isempty(wdir) || isfile(wfile(wdir, wlabel, step))) ? String[] : w_part_files(wdir, wlabel, step)
        if !isempty(wdir) && !isfile(wfile(wdir, wlabel, step)) && isempty(parts)
            println("no saved operator for t = $t ($(wfile(wdir, wlabel, step))): the propagation stopped earlier; done"); break
        end
        if resample && step > 0
            t1 = time(); σs, acc = draw(step); tsamp = time() - t1
        end
        est(g) = projected ? (projfast ? Base.invokelatest(estimate_corr_projected_fast, r, perms, σs, g; tab = tab, channel = channel, c = c) :
                                         Base.invokelatest(estimate_corr_projected, r, perms, σs, g; tab = tab, channel = channel)) :
                             estimate_corr_all_j(r, σs, g; tab = tab, channel = channel)
        if isempty(parts)
            t1 = time()
            groups, nterms = isempty(wdir) ? (spv_groups_any(W, N), W.n) : load_w_groups(wfile(wdir, wlabel, step), N)[1:2]
            tg = time() - t1; ngroups = length(groups)
            t1 = time(); μ, sdr, sdi = est(groups); tc = time() - t1
        else
            # W(t) saved in parts (pp_propagate_save.jl NPARTS): contract each part with the same samples and add. The
            # means add exactly; the per-sample spread of the sum is not available part by part, so sd is combined as
            # √(Σ sd²) (exact for uncorrelated parts; use the spread over tasks for error bars).
            μ = zeros(ComplexF64, N); v_r = zeros(N); v_i = zeros(N); nterms = 0; ngroups = 0; tg = 0.0; tc = 0.0
            for f in parts
                t1 = time(); g, nt = load_w_groups(f, N)[1:2]; tg += time() - t1
                t1 = time(); μp, sdrp, sdip = est(g); tc += time() - t1
                μ .+= μp; v_r .+= sdrp .^ 2; v_i .+= sdip .^ 2; nterms += nt; ngroups += length(g); g = nothing; GC.gc()
            end
            sdr = sqrt.(v_r); sdi = sqrt.(v_i); groups = nothing
        end
        all(isfinite, μ) && all(isfinite, sdr) && all(isfinite, sdi) ||
            error("non-finite $obs correlation at t=$t; the RBM is numerically unstable and must be retrained")
        step == 0 && abs(μ[c] - 1) > 1e-8 &&
            error("failed the t=0 identity check: C_source(0)=$(μ[c]), expected 1; do not use this RBM")
        for j in 1:N
            @printf(io, "%.6f,%d,%d,%s,nqs_rbm,%d,%d,%d,%d,%d,%d,%.12g,%.12g,%.6g,%.6g,%.6g,%.6g\n",
                    t, c, j, obs, α, Ns, chunk, resample ? seed + 7919 * step : seed, nterms, ngroups, real(μ[j]), imag(μ[j]),
                    sdr[j], sdi[j], sdr[j] / sqrt(Ns), sdi[j] / sqrt(Ns))
        end
        rss = Sys.maxrss() / 2^30
        println(tio, join((t, nterms, ngroups, tp, tg, tc, rss, Threads.nthreads(), Ns, tsamp), ","))
        flush(io); flush(tio)
        @printf("%6.3f %10d %8d %7.1fs %7.1fs %8.1fs %10.5f%+10.5fi %7.1f\n", t, nterms, ngroups, tp, tg, tc,
                real(μ[c]), imag(μ[c]), rss)
        flush(stdout)
        groups = nothing; GC.gc()
        if maxterms > 0 && nterms > maxterms
            @printf("|W| = %d exceeds MAX_TERMS = %.0f: stopping after t = %.3f\n", nterms, maxterms, t); break
        end
    end
    close(io); close(tio)
    @printf("COMPLETED %s\n", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"))
end

main()
