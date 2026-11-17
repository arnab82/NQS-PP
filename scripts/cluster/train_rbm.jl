#!/usr/bin/env julia
#=
train_rbm.jl -- VMC ground state of the nx×ny PBC Heisenberg model, H = Σ (XX + YY + ZZ), with a
real RBM + Marshall sign, trained by minSR (sample-space SR; affordable for ~10⁴ parameters).

Environment (all optional except where noted):
    NX, NY            lattice (default 10×10)
    ALPHA             hidden-unit density (default 2)
    ITERS             SR iterations (default 2000)
    N_SAMPLES         samples per iteration in the first 60% (default 4000; ×2 afterwards)
    ETA               initial learning rate (default 0.02, 0.01 if SYMMETRIC; ×0.4 after 20%, ×0.1 after 60%)
    DIAG_SHIFT        minSR diagonal shift (default 1e-3)
    NCHAINS, NBURN, THIN   Metropolis settings (defaults 64, 20, 2 sweeps)
    SEED              (default 1)
    RBM_FILE          output parameters (default rbm_<nx>x<ny>_alpha<α>.bin in OUTDIR)
    OUTDIR            (default ./nqs_data)
    CHECKPOINT_EVERY  iterations between parameter checkpoints (default 50); training resumes
                      from RBM_FILE.ckpt if present (RESUME=1, default)
    LATTICE, LX, LY, J, JPERP, J1, J2, ...   any lattice of lattices.jl (see lattice_from_env); per-bond
                      couplings, Marshall sublattice and unit-cell translations come from the lattice.
                      Unset: the NX×NY square lattice as before. α = hidden units per site (F = α·m filters).
    COMPLEX           1 = complex parameters (frustrated models): ψ = Marshall prior × complex RBM, the network
                      learns the sign corrections. Default 0 (real, exact sign on bipartite lattices).
    MAX_STEP          trust region: largest norm of one parameter update (default 0.05)
    STOP_AT           stop after this iteration (default ITERS) but keep the learning-rate schedule of the full ITERS run:
                      for staged training, e.g. ITERS=2400 STOP_AT=250, evaluate, then rerun with STOP_AT=500 (resumes)
    SIGMA0            initial filter scale of the symmetric RBM (default min(0.02, 0.2/√N): each hidden field θ = Σ_q w σ_q sums N
                      terms, so a fixed scale makes the starting state rough on large lattices. 24×24 with 0.02: acceptance 0.04,
                      var/N 177 at iteration 1 and endless reverts; with 0.0083: acceptance 0.83, var/N 8.9. 0.05 diverged at 10×10.)
    Divergence guard: a step is rejected (parameters reset to the last healthy ones, η halved) if E is non-finite,
    below the variational bound −3 Σ|J|, more than 10% above the best energy so far, or acceptance < 0.02.
    S2_LAMBDA         spin penalty: minimise ⟨H⟩ + λ⟨S²_tot⟩ (λ in Pauli energy units; default 0 = off). An unpenalised RBM is
                      not a singlet (8×8 α = 4: ⟨S²⟩ = 0.53 although E/N is 0.2 % above QMC). ⟨S²⟩ is measured every
                      iteration when λ > 0, otherwise on printed iterations, and logged (column S2).
    S2_SUBSET         > 0: compute the (exact, all-pairs) S² on this many random samples per iteration and reweight the penalty
                      force by N_samples/S2_SUBSET (unbiased). Recommended for L ≥ 10: the all-pairs cost grows as N³.
    S2_PAIRS          > 0: estimate S² from random pairs instead of all (N/2)² (unbiased but NOT recommended: for a near-singlet
                      the signed pair ratios cancel, and 64 of 1024 pairs on 8×8 is ~50× noisier per sample)
    PLATEAU_PATIENCE  > 0: adaptive schedule instead of the fixed one. The learning rate steps 1 → 0.4 → 0.1 → 0.03 (× ETA; samples
                      doubled from the third step) each time the PLATEAU_WINDOW (20)-iteration running means of E, var(E) and ⟨S²⟩
                      show no improvement for PLATEAU_PATIENCE iterations (improvement: E by > 2 standard errors, var by > 2 %,
                      S² by > max(0.005, 2 errors)); a plateau at the last step ends training. ITERS is then only the upper limit.
    INIT_FROM         warm start: parameters of an existing RBM (the .sym file for SYMMETRIC=1, else the dense .bin) when
                      no checkpoint exists, e.g. to add the spin penalty to an RBM trained without it
    SYMMETRIC         1 = translation- and spin-flip-symmetric RBM (shared weights, α·N parameters;
                      recommended). RBM_FILE still holds the expanded dense parameters, so the
                      correlation stage is unchanged; the shared weights go to RBM_FILE.sym

Prints E/N in Pauli units (H as above) and in spin units (S·S = Pauli/4), e.g. for
comparison with QMC (10×10 PBC: E/N ≈ −0.67155 in S·S units).
=#
using PauliNQS, PauliOperators, LinearAlgebra, Random, Printf, Statistics
using Dates

function main()
    lat = lattice_from_env()
    nx = env_int("NX", 10); ny = env_int("NY", 10)
    lat === nothing || ((nx, ny) = lat.Lcell)
    N = lat === nothing ? nx * ny : lat.N
    α = env_int("ALPHA", 2); iters = env_int("ITERS", 2000); ns0 = env_int("N_SAMPLES", 4000)
    # shared weights collect gradient from all N translations: smaller default step
    η0 = env_float("ETA", env_bool("SYMMETRIC", false) ? 0.01 : 0.02); shift = env_float("DIAG_SHIFT", 1e-3)
    nchains = env_int("NCHAINS", 64); nburn = env_int("NBURN", 20); thin = env_int("THIN", 2)
    seed = env_int("SEED", 1); ck_every = env_int("CHECKPOINT_EVERY", 50)
    outdir = env_str("OUTDIR", joinpath(pwd(), "nqs_data")); mkpath(outdir)
    rbm_file = env_str("RBM_FILE", joinpath(outdir, lat === nothing ? "rbm_$(nx)x$(ny)_alpha$(α).bin" : "rbm_$(lattice_tag(lat))_alpha$(α).bin"))
    ckpt = rbm_file * ".ckpt"; logf = rbm_file * ".log.csv"

    bonds = lat === nothing ? square_bonds(nx, ny) : lat.bonds
    couplings = lat === nothing ? nothing : lat.J
    rng = Xoshiro(seed)
    T = env_bool("COMPLEX", false) ? ComplexF64 : Float64
    r = RBM(N, α, lat === nothing ? square_sublattice(nx, ny) : lat.A; σ0 = 0.01, rng = rng, T = T)
    sym = !env_bool("SYMMETRIC", false) ? nothing :
          lat === nothing ? SymRBM([snake_coord_pp(q, nx) for q in 1:N], nx, ny, α; σ0 = env_float("SIGMA0", min(0.02, 0.2 / sqrt(N))), rng = rng, T = T) :
                            SymRBM(lat, α * lat.m; σ0 = env_float("SIGMA0", min(0.02, 0.2 / sqrt(N))), rng = rng, T = T)
    sym === nothing || expand!(r, sym)
    trainable() = sym === nothing ? getparams(r) : sym.p
    it0 = 0
    s2λ = env_float("S2_LAMBDA", 0.0)
    initf = env_str("INIT_FROM", "")
    if !isempty(initf) && !(env_bool("RESUME", true) && isfile(ckpt))
        p = similar(trainable()); open(initf) do io; read!(io, p); end
        all(isfinite, p) || error("INIT_FROM=$initf has non-finite parameters")
        sym === nothing ? setparams!(r, p) : (sym.p .= p; expand!(r, sym))
        println("warm start from $initf")
    end
    if env_bool("RESUME", true) && isfile(ckpt)
        p = similar(trainable()); open(ckpt) do io
            it0 = read(io, Int); read!(io, p)
        end
        if all(isfinite, p)
            sym === nothing ? setparams!(r, p) : (sym.p .= p; expand!(r, sym))
            println("resumed from $ckpt at iteration $it0")
        else                                              # a diverged run left a NaN checkpoint: start over
            println("checkpoint $ckpt has non-finite parameters: ignoring it, starting fresh"); it0 = 0
        end
    end
    @printf("STARTED %s | %s, N = %d, %d bonds | %s RBM α = %d, %d trainable params | minSR, %d threads\n",
            Dates.format(now(), "yyyy-mm-dd HH:MM:SS"), lat === nothing ? "$(nx)x$(ny) PBC Heisenberg" : lat.name, N, length(bonds), sym === nothing ? "dense" : "symmetric",
            α, length(trainable()), Threads.nthreads())
    s2λ != 0 && @printf("spin penalty: minimising ⟨H⟩ + %.4g ⟨S²_tot⟩\n", s2λ)
    @printf("%6s %12s %10s %10s %10s %6s %9s %7s\n", "iter", "E/N(Pauli)", "±", "E/N(S·S)", "var(E)/N", "acc", "⟨S²⟩", "sec")
    flush(stdout)
    io = open(logf, it0 == 0 ? "w" : "a"); it0 == 0 && println(io, "iter,E,err,varE,acc,S2,S2err")
    good = copy(trainable()); good_it = it0; ηscale = 1.0; nrev = 0; Ebest = Inf
    Elow = -3 * (lat === nothing ? length(bonds) : sum(abs, lat.J))    # variational bound: every bond a singlet
    maxstep = env_float("MAX_STEP", 0.05)
    maxrev = env_int("MAX_REVERTS", 20)                                # give up after this many reverts (large L: 50–100)
    ηfloor = env_float("ETA_FLOOR", 1 / 64)                            # reverts never shrink η below ηfloor · ETA
    recover = env_int("ETA_RECOVER", 50)                               # after this many good steps in a row, double η back
    ngood = 0
    # S² jump guard: once E/N is within S2_JUMP_EWIN (2 %) of E_REF (best literature value, Pauli units; without one, of
    # the best sampled energy so far), a step whose ⟨S²⟩ jumps from below 1 (last accepted value) to S2_JUMP (4) or more
    # is undone like any other bad step
    eref = env_float("E_REF", NaN); s2jump = env_float("S2_JUMP", 4.0); ewin = env_float("S2_JUMP_EWIN", 0.02); lastS2 = NaN
    @printf("S² jump guard: revert if ⟨S²⟩ goes from < 1 to ≥ %.3g while E/N is within %.3g %% of %s\n", s2jump, 100ewin,
            isfinite(eref) ? @sprintf("E_REF = %.6f", eref) : "the best sampled energy")
    patience = env_int("PLATEAU_PATIENCE", 0); pwin = env_int("PLATEAU_WINDOW", 20)
    stages = (1.0, 0.4, 0.1, 0.03); stage = 1; since = 0
    hE = Float64[]; hV = Float64[]; hS = Float64[]; bE = Inf; bV = Inf; bS = Inf
    patience > 0 && @printf("adaptive schedule: plateau window %d, patience %d, η stages %s (ITERS = %d is the cap)\n", pwin, patience, stages, iters)
    function install!(p)
        sym === nothing ? setparams!(r, p) : (sym.p .= p; expand!(r, sym))
    end
    function write_checkpoint(path, it, p)
        open(path * ".tmp", "w") do f
            write(f, it); write(f, p)
        end
        mv(path * ".tmp", path; force = true)
    end
    recoverable(err) = err isa DomainError || err isa LinearAlgebra.PosDefException ||
                       err isa LinearAlgebra.SingularException || err isa LinearAlgebra.LAPACKException
    stop_at = min(iters, env_int("STOP_AT", iters))
    for it in (it0 + 1):stop_at
        t0 = time()
        frac = it / iters
        η = patience > 0 ? ηscale * η0 * stages[stage] : ηscale * η0 * (frac < 0.2 ? 1.0 : frac < 0.6 ? 0.4 : 0.1)
        ns = patience > 0 ? (stage >= 3 ? 2ns0 : ns0) : (frac < 0.6 ? ns0 : 2ns0)
        snap = copy(trainable())                                       # parameters these samples come from
        result = try
            sr_step!(r, bonds; nsamples = ns, η = η, diag_shift = shift, nchains = nchains,
                     nburn = nburn, thin = thin, rng = rng, minsr = true, sym = sym,
                     couplings = couplings, max_step = maxstep, s2_lambda = s2λ,
                     measure_s2 = s2λ != 0 || it == 1 || it % 10 == 0 || it == stop_at, s2_pairs = env_int("S2_PAIRS", 0),
                     s2_subset = env_int("S2_SUBSET", 0))
        catch err
            recoverable(err) || rethrow()
            nrev += 1; ηscale = max(ηscale / 2, ηfloor); ngood = 0; install!(good)
            @printf("%6d  REVERT (%s): numerical minSR failure, η scale %.4f (%d reverts)\n",
                    it, nameof(typeof(err)), ηscale, nrev)
            flush(stdout)
            nrev > maxrev && error("training keeps diverging ($maxrev reverts): lower ETA, raise DIAG_SHIFT or MAX_REVERTS")
            continue
        end
        E, dE, varE, acc, S2, S2e = result
        # divergence guard: a non-finite energy or non-finite parameters (minSR blow-up) would otherwise be saved and used
        # downstream (10×10 / 12×12 campaign: NaN RBM -> NaN correlations); go back to the last good parameters, halve η
        s2bad = isfinite(S2) && (S2 < -0.5 || S2 > N / 2 * (N / 2 + 1) || (isfinite(S2e) && S2e > 1.0))   # S² ∈ [0, S_max(S_max+1)]
        eanchor = isfinite(eref) ? eref : (isfinite(Ebest) ? Ebest / N : NaN)
        s2jumped = isfinite(eanchor) && abs(E / N - eanchor) <= ewin * abs(eanchor) && isfinite(S2) && isfinite(lastS2) &&
                   lastS2 < 1 && S2 >= s2jump
        s2jumped && @printf("%6d  S² jump %.3f → %.3f with E/N %.6f within %.3g %% of %.6f\n", it, lastS2, S2, E / N, 100ewin, eanchor)
        bad = !all(isfinite, (E, dE, varE, acc)) || !all(isfinite, trainable()) || acc < 0.02 || E < Elow || s2bad || s2jumped ||
              (isfinite(Ebest) && E > Ebest + 0.1 * abs(Ebest))
        if bad
            nrev += 1; ηscale = max(ηscale / 2, ηfloor); ngood = 0
            install!(good)
            @printf("%6d  REVERT (E = %s, acc %.3f%s): back to last good parameters, η scale %.4f (%d reverts)\n", it, E, acc,
                    s2bad ? @sprintf(", S² = %.3g ± %.3g", S2, S2e) : "", ηscale, nrev)
            flush(stdout)
            nrev > maxrev && error("training keeps diverging ($maxrev reverts): lower ETA, raise DIAG_SHIFT or MAX_REVERTS")
            continue
        end
        good .= snap; good_it = it; Ebest = min(Ebest, E)             # snap passed the health check
        isfinite(S2) && (lastS2 = S2)
        ngood += 1
        if ηscale < 1 && ngood >= recover                              # a transient bad batch should not slow training for good
            ηscale = min(1.0, 2ηscale); ngood = 0
        end
        println(io, join((it, E, dE, varE, acc, S2, S2e), ",")); flush(io)
        if patience > 0                                                # plateau detection on running means
            push!(hE, E); push!(hV, varE); isfinite(S2) && push!(hS, S2)
            if length(hE) >= pwin
                wE = @view hE[end-pwin+1:end]; mE = sum(wE) / pwin
                seE = sqrt(sum(abs2, wE .- mE) / (pwin - 1) / pwin); mV = sum(@view hV[end-pwin+1:end]) / pwin
                nS = min(length(hS), pwin); mS = nS >= 3 ? sum(@view hS[end-nS+1:end]) / nS : NaN
                seS = nS >= 3 ? sqrt(sum(abs2, (@view hS[end-nS+1:end]) .- mS) / (nS - 1) / nS) : Inf
                improved = false
                mE < bE - 2seE && (bE = mE; improved = true)
                mV < 0.98 * bV && (bV = mV; improved = true)
                isfinite(mS) && mS < bS - max(0.005, 2seS) && (bS = mS; improved = true)
                # (the reference moves only on a real improvement, so a slow steady descent accumulates until it counts)
                since = improved ? 0 : since + 1
                if since >= patience
                    if stage < length(stages)
                        stage += 1; since = 0
                        @printf("%6d  plateau (%d its): η → %.3g × ETA%s | running means E/N %.6f var/N %.4f S² %.4f\n", it, patience,
                                stages[stage], stage >= 3 ? ", samples ×2" : "", mE / N, mV / N, mS)
                    else
                        @printf("%6d  plateau at the last η step: stopping | running means E/N %.6f var/N %.4f S² %.4f\n", it, mE / N, mV / N, mS)
                        flush(stdout); write_checkpoint(ckpt, good_it, good); break
                    end
                    flush(stdout)
                end
            end
        end
        if it == 1 || it % 10 == 0
            @printf("%6d %12.6f %10.6f %10.6f %10.5f %6.2f %9.4f %7.1f\n", it, E / N, dE / N, E / 4N, varE / N, acc, S2, time() - t0)
            flush(stdout)
        end
        if it % ck_every == 0 || it == iters || it == stop_at
            write_checkpoint(ckpt, good_it, good)                      # never checkpoint the unmeasured post-step state
        end
    end
    close(io)
    install!(good)                                                     # the final update has not been sampled; keep the last validated state
    all(isfinite, getparams(r)) || error("final parameters are not finite: not writing $rbm_file")
    open(rbm_file * ".tmp", "w") do f; write(f, getparams(r)); end
    mv(rbm_file * ".tmp", rbm_file; force = true)
    if sym !== nothing
        open(rbm_file * ".sym.tmp", "w") do f; write(f, sym.p); end
        mv(rbm_file * ".sym.tmp", rbm_file * ".sym"; force = true)
    end
    open(rbm_file * ".meta", "w") do f
        lat === nothing || println(f, "LATTICE=$(lat.name)\nN=$N")
        println(f, "COMPLEX=$(T <: Complex ? 1 : 0)")
        println(f, "NX=$nx\nNY=$ny\nALPHA=$α\nMARSHALL=1\nSYMMETRIC=$(sym === nothing ? 0 : 1)\nS2_LAMBDA=$s2λ\nNPARAMS=$(nparams(r))\nITERS=$iters\nTRAINED_ITERS=$good_it")
    end
    println("wrote ", rbm_file)
    @printf("COMPLETED %s\n", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"))
end

main()
