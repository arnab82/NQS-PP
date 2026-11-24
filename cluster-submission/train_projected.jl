#!/usr/bin/env julia
#=
train_projected.jl -- C4v-projected, translation-symmetric (complex) RBM for L×L J1–J2, minSR.

    LATTICE=j1j2 LX=4 LY=4 J2=0.5 ALPHA=4 COMPLEX=1 ITERS=800 N_SAMPLES=2000 OUT=<stem> julia -t 4 NQS/train_projected.jl

PG_CHARS selects the point-group irrep (ψ = Σ_g χ(g) ψ_RBM(g·σ)): unset = A1 (all +1); "auto" = from ED (N ≤ 20);
"scan" = train every 1D irrep for SCAN_ITERS (100) and keep the lowest energy; or explicit "1,1,-1,...".
INIT_SYM=<stem>.sym starts from previously trained filters (warm start along a coupling path; this matters near level
crossings, e.g. 18-site J1–J2 honeycomb at J2/J1 = 0.3, where a cold start settles in the nearly degenerate excited
singlet of the same symmetry). For the square lattices (LATTICE=square / j1j2) the file may come from a smaller even
L′ ≤ L: the filters are embedded by minimum-image displacement (INIT_L = L′ is inferred from the file size).
ELOC_CLIP=k (default 0 = off; 5 is the NetKet value) caps |E_loc − median| at k · mean|E_loc − median| for the minSR
force (samples close to a zero of the complex RBM give rare huge local energies). The revert guards and the choice of the
best parameters then use the capped mean, so one spike neither reverts a good step nor becomes the saved state; the
logged and printed E is always the unclipped estimator. Any step with |E| above the physical bound 3 Σ|J| is reverted.
PP=1 multiplies the RBM by a pair-product factor det F (pairproduct.jl; Nomura & Imada 2021), initialised from the
Gutzwiller-projected d-wave state (PP_DELTA, PP_DS) and trained with the filters; MARSHALL=0 drops the Marshall sign prior
of the RBM (the pair product carries its own sign structure). Writes <stem>.pp (best φ), <stem>.ppcur (current φ) and
<stem>.ppmeta (MARSHALL=…), read by check_projected.jl.
The choice is written to <stem>.irrep and picked up by pp_nqs_fused.jl (PROJECTED=1) when PG_CHARS is not set.
RESUME=1 continues an interrupted run (walltime) from <stem>.cur/<stem>.resume, written at every checkpoint, with the
same iteration schedule; a finished run leaves <stem>.done and a resumed job then exits at once, so the same command
can be chained (sbatch --dependency=afterany) until the run is complete. SR_MODE = auto (default; P × P SR when
samples > parameters, identical update to minSR) | minsr | sr.

Writes <stem>.bin (dense RBM parameters), <stem>.sym (shared filters), <stem>.log.csv. For N ≤ 20 it also
prints the exact energy and fidelity of the projected state against Lanczos ED.
=#
include(joinpath(@__DIR__, "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "projected.jl"))
using Printf, Dates

"""
    embed_square_filters(p0, sym, l) -> filters for l

Filters trained on a smaller even L′×L′ square / J1–J2 lattice (one site per cell), placed on L×L by minimum-image
displacement from the origin cell; displacements that do not exist on L′ stay zero. F = length(sym.p) ÷ N filters.
"""
function embed_square_filters(p0, sym, l)
    (l.m == 1 && l.Lcell[1] == l.Lcell[2]) || error("INIT_SYM from a different lattice size: only square / j1j2 L×L")
    L = l.Lcell[1]; F = length(sym.p) ÷ l.N; Np = length(p0) ÷ F; Lp = isqrt(Np)
    (Lp * Lp == Np && F * Np == length(p0)) || error("INIT_SYM has $(length(p0)) weights: not $F filters of an L′×L′ lattice")
    (Lp <= L && iseven(Lp) && iseven(L)) || error("INIT_SYM is $(Lp)×$(Lp); need an even L′ ≤ L = $L")
    src = startswith(l.name, "square") ? square(Lp) : startswith(l.name, "J1J2") ? j1j2_square(Lp) :
          error("INIT_SYM embedding is implemented for LATTICE=square and j1j2 only")
    dst = Dict((c[1] - 1, c[2] - 1) => q for (q, c) in enumerate(l.cell))
    p = zeros(eltype(sym.p), length(sym.p))
    for f in 1:F, s in 1:Np
        dx, dy = src.cell[s][1] - 1, src.cell[s][2] - 1
        dx > Lp ÷ 2 && (dx -= Lp); dy > Lp ÷ 2 && (dy -= Lp)
        p[(f - 1) * l.N + dst[(mod(dx, L), mod(dy, L))]] = p0[(f - 1) * Np + s]
    end
    return p
end

recoverable(err) = err isa DomainError || err isa LinearAlgebra.PosDefException ||
                   err isa LinearAlgebra.SingularException || err isa LinearAlgebra.LAPACKException
function atomic_write(path, values)
    open(path * ".tmp", "w") do f; write(f, values); flush(f); end
    filesize(path * ".tmp") == sizeof(values) ||                 # full disk: close() can fail silently
        error("short write of $path ($(filesize(path * ".tmp")) of $(sizeof(values)) bytes): disk full?")
    mv(path * ".tmp", path; force = true)
end

l = lattice_from_env(); l === nothing && error("set LATTICE")
VPRIOR[] = phase_prior(l)                # PRIOR=120 (triangular): fixed 120° phase in the visible biases
α = env_int("ALPHA", 4); T = env_bool("COMPLEX", true) ? ComplexF64 : Float64
iters = env_int("ITERS", 800); ns = env_int("N_SAMPLES", 2000); η0 = env_float("ETA", 0.01)
out = env_str("OUT", "rbm_projected"); rng = Xoshiro(env_int("SEED", 1))
resume = env_bool("RESUME", false) && isfile(out * ".resume") && isfile(out * ".cur")
if env_bool("RESUME", false) && isfile(out * ".done")
    println("already finished: ", out, ".done exists"); exit(0)
end
resume && isfile(out * ".irrep") && (ENV["PG_CHARS"] = strip(read(out * ".irrep", String)))   # keep the irrep chosen at start
# initial weight scale: the |G| point-group terms of ψ_P start with phases spread ∝ σ0² N^(3/2); at σ0 = 0.02 this is
# 9.6 rad on the 12×12 bilayer (random phases → the projected sum cancels, Metropolis acceptance 0.01–0.08). Default
# σ0 = 0.02·min(1, 64/N) keeps the spread ≈ 0.3 rad at every size (acceptance > 0.9 at the start). Fresh starts only.
σinit = env_float("SIGMA0", 0.02 * min(1.0, 64 / l.N))
SAMPLER_BONDS[] = l.bonds; BOND_MOVE_P[] = env_float("BOND_MOVES", 0.0)   # bond moves in psample (0 = off)
# Markov chains per training iteration (each restarts from a random configuration) and their burn-in sweeps. The default
# (one chain per thread, 30 sweeps) leaves 64-thread cluster jobs with ~60 samples per chain, many before equilibration:
# Shastry–Sutherland 0.72 / 0.80 trained there to +2–4 % and ⟨S²⟩ 0.15–0.57 vs +0.4 % locally with 16 chains (2026-11-11).
const TRAIN_NCHAINS = env_int("TRAIN_NCHAINS", 16)      # 2026-11-13: was max(16, nthreads) — see note above
const TRAIN_NBURN = env_int("TRAIN_NBURN", 100)
# PERSIST_CHAINS=1 (2026-11-14): chains continue across iterations (projected.jl PCHAIN) with PERSIST_NBURN (10) sweeps
# per iteration; the first iteration of a segment burns PERSIST_BURN0 (2000) sweeps from random starts unless the chains
# were saved (<stem>.chains, written at every checkpoint). Reason: 8×8 J1–J2 J2 = 0.5 states trained with fresh random
# starts + 100 sweeps looked fine (+1.7 %, ⟨S²⟩ 0.15) but a 64-chain × 3000-sweep check put most of |ψ|² in a
# spin-contaminated region (+14 %, ⟨S²⟩ 2.1) that training never sampled. With persistent chains the revert guards would
# keep undoing steps whose samples reach such a region; so a guard that fires again on the parameters it just restored
# (the spike is a property of the state, not of the step) re-anchors instead: the step is accepted, the var/⟨S²⟩
# histories and the best energy restart from it (REANCHOR in the log). Hard failures (non-finite, |E| bound, acc < 0.02)
# still revert.
const PERSIST = env_bool("PERSIST_CHAINS", false)
const PERSIST_NBURN = env_int("PERSIST_NBURN", 10); const PERSIST_BURN0 = env_int("PERSIST_BURN0", 2000)
PERSIST && println("PERSISTENT CHAINS on: $(TRAIN_NCHAINS) chains, $(PERSIST_BURN0) sweeps from random starts, then $(PERSIST_NBURN) per iteration")
env_str("DISCARD_BAD_CHAINS", "0") == "1" && println("TRAPPED-CHAIN FILTER on: chains with mean E_loc/N above the median chain + ", env_float("BAD_CHAIN_DE", 0.5), " are dropped before each SR step (persistent chains re-seeded)")
perms = best_point_group(l)              # full point group of the cluster (C4v square, C6v kagome, ...)
if env_str("PG_CHARS", "") == "auto"     # small clusters: take the irrep of the exact ground state
    E0x, ψx = exact_ground_state(l); PG_CHARS[] = round.(ground_state_chars(ψx, perms, l.N))
    ENV["PG_CHARS"] = join(Int.(PG_CHARS[]), ",")
end
if (mk = match(r"^irrep(\d+)$", env_str("PG_CHARS", ""))) !== nothing   # PG_CHARS=irrep<k>: the k-th 1D irrep of one_d_irreps
    irr = one_d_irreps(perms; l = l); k = parse(Int, mk.captures[1]); 1 <= k <= length(irr) || error("PG_CHARS=irrep$k: only $(length(irr)) 1D irreps")
    PG_CHARS[] = irr[k]; ENV["PG_CHARS"] = join(Int.(PG_CHARS[]), ",")
end
if env_str("PG_CHARS", "") == "scan"     # large clusters: try every 1D irrep briefly, keep the lowest energy
    irr = one_d_irreps(perms; l = l); nscan = env_int("SCAN_ITERS", 100); res = Float64[]
    @printf("irrep scan: %d one-dimensional irreps, %d iterations each\n", length(irr), nscan)
    for χ in irr
        PG_CHARS[] = χ
        sy = SymRBM(l, α * l.m; σ0 = σinit, rng = Xoshiro(env_int("SEED", 1)), T = T); rr = rbm_for(l, α * l.m; T = T); expand!(rr, sy)
        Es = Float64[]
        for it in 1:nscan
            snap = copy(sy.p)
            result = try
                psr_step!(rr, sy, perms, l.bonds, l.J; nsamples = ns, η = η0, rng = rng, max_step = env_float("MAX_STEP", 0.05))
            catch err
                recoverable(err) || rethrow()
                nothing
            end
            if result === nothing || !all(isfinite, result[1:4]) || !all(isfinite, sy.p)
                sy.p .= snap; expand!(rr, sy); push!(Es, Inf); break
            end
            push!(Es, result[1])
        end
        nkeep = min(20, length(Es)); push!(res, nkeep == 0 ? Inf : sum(@view Es[end-nkeep+1:end]) / nkeep)
        @printf("   χ = %s : E/N = %.5f (S·S %.5f)\n", join(Int.(χ), " "), res[end] / l.N, res[end] / 4l.N); flush(stdout)
    end
    PG_CHARS[] = irr[argmin(res)]; ENV["PG_CHARS"] = join(Int.(PG_CHARS[]), ",")
end
ENV["PG_CHARS"] = join(Int.(pchars(length(perms))), ",")
open(f -> println(f, ENV["PG_CHARS"]), out * ".irrep", "w")              # read by pp_nqs_fused.jl
@printf("irrep characters: %s\n", join(Int.(pchars(length(perms))), " "))
spar = env_int("SPIN_PARITY", 0)                # ±1: spin-parity projection ψ(gσ) ± ψ(−gσ) (Nomura & Imada 2021); 0 = off
# 2026-11-14: a resume must keep the projection the state was trained with. The 8×8 J2 = 0.5 `pp_sp` run was resumed
# twice without SPIN_PARITY, so the trainer continued the plain 8-term ψ from parameters trained as the 16-term ψ and the
# saved state ended at +14 % (⟨S²⟩ 2.1), while the 12 Nov copy (spin parity on) checks at +1.77 %. Now: on RESUME
# without SPIN_PARITY the stored <stem>.spinparity is used; an explicit SPIN_PARITY that contradicts it is an error.
if resume && isfile(out * ".spinparity")
    sp_saved = parse(Int, strip(read(out * ".spinparity", String)))
    if !haskey(ENV, "SPIN_PARITY")
        spar = sp_saved; println("RESUME: spin parity $(spar) taken from $(out).spinparity")
    elseif spar != sp_saved
        error("SPIN_PARITY=$spar contradicts the saved state's $(out).spinparity = $sp_saved")
    end
end
if spar != 0
    perms = with_spin_parity(perms, spar); open(f -> println(f, spar), out * ".spinparity", "w")
    @printf("spin-parity projection p = %+d: %d terms\n", spar, length(perms))
else
    rm(out * ".spinparity"; force = true)
end
sym = SymRBM(l, α * l.m; σ0 = σinit, rng = rng, T = T); r = rbm_for(l, α * l.m; T = T); expand!(r, sym)
usepp = env_bool("PP", false)
if usepp
    T <: Complex || error("PP=1 needs COMPLEX=1")
    psing = lowercase(env_str("PP_SINGLET", "0"))
    PP_SINGLET[] = psing in ("1", "true", "marshall")    # 1: singlet pairing f(x,y) = f(y,x) kept through training (4×4 J2 = 0.5: +5.2 % vs +0.68 % free; off)
    if psing == "marshall"                                # singlet of the full state with the Marshall prior ON (warm start from a prior-trained RBM)
        env_bool("MARSHALL", true) || error("PP_SINGLET=marshall needs the Marshall prior (MARSHALL=1)")
        PP_PAIRSIGN[] = [l.A[q] ? -1.0 : 1.0 for q in 1:l.N]
        println("pair product: Marshall-singlet constraint f̃(y,x) = s(x)s(y) f̃(x,y), s = −1 on the A sublattice")
    end
    PPF[] = PairProduct(l; Δ0 = env_float("PP_DELTA", 1.0), δs = env_float("PP_DS", 0.0), noise = env_float("PP_NOISE", 0.05),
                        singlet = PP_SINGLET[])
    if lowercase(env_str("PP_INIT", "dwave")) == "dimer"     # valence-bond start (Shastry–Sutherland): dimers 1, J′ bonds PP_BOND_AMP
        dimer_pp_init!(PPF[], l; Jdimer = env_float("J1", 1.0), amp_bond = env_float("PP_BOND_AMP", 0.15), noise = env_float("PP_NOISE", 0.02))
        PP_SINGLET[] && (PP_PAIRSIGN[] = Float64[]; symmetrize_singlet!(PPF[]))     # symmetric singlet amplitude first
        psing == "marshall" && (PP_PAIRSIGN[] = [l.A[q] ? -1.0 : 1.0 for q in 1:l.N]; apply_pair_sign!(PPF[]); symmetrize_singlet!(PPF[]))
        println("pair product: dimer (valence-bond) start, J′-bond amplitude ", env_float("PP_BOND_AMP", 0.15))
    end
    env_bool("MARSHALL", true) || (r.A .= false)
    open(f -> (println(f, "MARSHALL=", env_bool("MARSHALL", true) ? 1 : 0); println(f, "SINGLET=", PP_SINGLET[] ? 1 : 0)), out * ".ppmeta", "w")
    @printf("pair product: %d complex parameters (d-wave start, Δ0 = %.2f, δs = %.2f), Marshall prior %s\n", length(PPF[].φ),
            env_float("PP_DELTA", 1.0), env_float("PP_DS", 0.0), env_bool("MARSHALL", true) ? "on" : "off")
end
# JASTROW=1: long-range two-body Jastrow factor (projected.jl ProjJastrow), one real parameter per distance class
if env_bool("JASTROW", false)
    JASF[] = ProjJastrow(l; v0 = env_float("JAS_V0", 0.0))
    @printf("Jastrow factor: %d distance classes (d = %s)\n", length(JASF[].v), join(round.(JASF[].dist; digits = 3), ", "))
end
Pr = length(sym.p)
getP() = vcat(sym.p, PPF[] === nothing ? similar(sym.p, 0) : PPF[].φ, JASF[] === nothing ? similar(sym.p, 0) : eltype(sym.p) <: Real ? real.(JASF[].v) : JASF[].v)   # all trained parameters
function setP!(v)
    sym.p .= @view v[1:Pr]; PPF[] === nothing || (PPF[].φ .= @view v[Pr+1:Pr+npp()])
    JASF[] === nothing || (JASF[].v .= @view v[Pr+npp()+1:end]; jas_sync!(JASF[]))
    expand!(r, sym)
end
it0 = 0
if resume                                 # continue: current parameters, best so far, iteration, η scale, revert count
    rs = split(read(out * ".resume", String)); it0 = parse(Int, rs[1])
    pc = Vector{T}(undef, length(sym.p)); nb = length(pc) * sizeof(T)
    src = filesize(out * ".cur") == nb ? out * ".cur" : filesize(out * ".sym") == nb ? out * ".sym" :
          error("$out.cur ($(filesize(out * ".cur")) B) and .sym are both truncated (expected $nb B): restart without RESUME")
    src == out * ".cur" || @printf("WARNING: %s.cur is truncated (%d B, expected %d): resuming from the best parameters (.sym)\n", out, filesize(out * ".cur"), nb)
    read!(src, pc); sym.p .= pc; expand!(r, sym)
    if PPF[] !== nothing
        ppsrc = src == out * ".cur" && isfile(out * ".ppcur") ? out * ".ppcur" : out * ".pp"
        load_pp!(PPF[], ppsrc)
    end
    if JASF[] !== nothing
        jsrc = src == out * ".cur" && isfile(out * ".jascur") ? out * ".jascur" : out * ".jas"
        isfile(jsrc) && load_jas!(JASF[], jsrc)
    end
    rng = Xoshiro(env_int("SEED", 1) + it0)
    @printf("RESUME from iteration %d (η scale %s, best E/N %s)\n", it0, rs[2], rs[3])
    if PERSIST && isfile(out * ".chains") && filesize(out * ".chains") == l.N * TRAIN_NCHAINS
        ch = Vector{Int8}(undef, l.N * TRAIN_NCHAINS); read!(out * ".chains", ch)
        PCHAIN[] = Float64.(reshape(ch, l.N, TRAIN_NCHAINS)); println("persistent chains loaded from $(out).chains")
    end
elseif haskey(ENV, "INIT_SYM")            # warm start (e.g. from a neighbouring coupling): continue a ground-state branch
    nin = filesize(ENV["INIT_SYM"]) ÷ sizeof(T)
    if nin == length(sym.p)
        p0 = Vector{T}(undef, nin); read!(ENV["INIT_SYM"], p0); sym.p .= p0
    else                                  # square lattice, smaller even L′: embed by minimum-image displacement
        p0 = Vector{T}(undef, nin); read!(ENV["INIT_SYM"], p0); sym.p .= embed_square_filters(p0, sym, l)
    end
    expand!(r, sym)
    println("warm start from ", ENV["INIT_SYM"], nin == length(sym.p) ? "" : " (embedded from a smaller lattice)")
    if PPF[] !== nothing && haskey(ENV, "INIT_PP")   # pair-product warm start (same lattice only, e.g. J2 = 0.45 → 0.5)
        load_pp!(PPF[], ENV["INIT_PP"]); println("pair product warm start from ", ENV["INIT_PP"])
    end
    if JASF[] !== nothing && haskey(ENV, "INIT_JAS")
        load_jas!(JASF[], ENV["INIT_JAS"]); println("Jastrow warm start from ", ENV["INIT_JAS"])
    end
end
if env_bool("INIT_DIMER", false) && !resume          # Shastry–Sutherland: start from the exact dimer-singlet product
    T <: Complex || error("INIT_DIMER needs COMPLEX=1")
    # the dimer product is a 1D irrep of the point group, not always A1: a C4 rotation reverses the singlet orientation
    # of some dimers, a factor −1 each (16 sites: 4 dimers, A1; 36 sites: 9, χ(C4) = −1). Its characters, read off the
    # g-terms of the exact product on a valid configuration (one site of each dimer up), become the projection irrep.
    ex = SymRBM(sym.idx, copy(sym.p)); dimer_init!(ex, l; Jdimer = env_float("J1", 1.0), ε = 0.0, noise = 0.0)
    rx = rbm_for(l, α * l.m; T = T); expand!(rx, ex)
    σv = zeros(l.N); for (k, (a, b)) in enumerate(l.bonds); abs(l.J[k] - env_float("J1", 1.0)) < 1e-12 && (σv[a] = 1; σv[b] = -1); end
    all(!iszero, σv) || error("INIT_DIMER: dimers do not cover the lattice")
    Lg = pstate(rx, perms, σv).L; χd = [real(exp(Lg[k] - Lg[1])) for k in eachindex(Lg)]
    all(x -> abs(abs(x) - 1) < 1e-6, χd) || error("INIT_DIMER: g-terms of the dimer product are not ±1: $χd")
    χd = round.(χd)
    if env_bool("INIT_DIMER_KEEP_IRREP", false)          # e.g. a warm start in another sector (0.72 plaquette)
        println("INIT_DIMER: keeping PG_CHARS = ", ENV["PG_CHARS"], " (dimer product: ", join(Int.(χd), " "), ")")
    else
        PG_CHARS[] = χd; ENV["PG_CHARS"] = join(Int.(χd), ","); open(f -> println(f, ENV["PG_CHARS"]), out * ".irrep", "w")
        println("INIT_DIMER: projection irrep set to the dimer product's characters ", join(Int.(χd), " "))
    end
    dimer_init!(sym, l; Jdimer = env_float("J1", 1.0), ε = env_float("INIT_DIMER_EPS", 1e-3), noise = env_float("INIT_DIMER_NOISE", 1.0))
    expand!(r, sym); println("dimer-product start (filters 1, 2; other filters × ", env_float("INIT_DIMER_NOISE", 1.0), ")")
end
@printf("STARTED %s | %s, N = %d | point-group-projected symmetric RBM α = %d (%s), %d params, |G| = %d, initial σ0 = %.4f\n",
        Dates.format(now(), "HH:MM:SS"), l.name, l.N, α, T, length(sym.p), length(perms), σinit)
io = resume ? open(out * ".log.csv", "a") : open(out * ".log.csv", "w"); resume || println(io, "iter,E,err,varE,acc,S2")
s2λ = env_float("S2_LAMBDA", 0.0); s2sub = env_int("S2_SUBSET", 0)
s2λ != 0 && @printf("spin penalty: minimising ⟨H⟩ + %.4g ⟨S²_tot⟩ (S2_SUBSET = %d)\n", s2λ, s2sub)
# prev = the parameters the next samples are drawn from; good = the last parameters whose samples passed every check
# (the revert target); best = lowest sampled E among passed checks (the saved output). Reverts restore `good` and reset
# `prev` to it, so an energy is never attributed to parameters it was not measured on.
best = (Inf, getP()); prev = getP(); good = getP(); ηscale = 1.0; nrev = 0; consec = 0
const SAVE_STATE = env_str("SAVE_STATE", "good"); SAVE_STATE in ("good", "best") || error("SAVE_STATE=good|best")
savep() = SAVE_STATE == "best" ? best[2] : good
dshift0 = env_float("DIAG_SHIFT", 1e-3); dshift = dshift0      # SR diagonal shift: ×2 per revert (≤ 0.1), relaxes ×0.9
maxcons = env_int("MAX_CONSEC_REVERTS", 30)                   # give up only after this many reverts in a row
if resume                                 # start from the current parameters; revert counts are per segment
    rs = split(read(out * ".resume", String)); ηscale = parse(Float64, rs[2])
    length(rs) >= 5 && (dshift = parse(Float64, rs[5]))
end
srmode = Symbol(env_str("SR_MODE", "auto"))
vhist = Float64[]; shist = Float64[]                       # recent accepted var(E) and ⟨S²⟩ (spike guard)
spikef = env_float("VAR_SPIKE", 10.0)
# S² jump rule: once the energy is within S2_JUMP_EWIN (2 %) of the reference E_REF (E/N, Pauli units; without a
# reference, of the best sampled energy so far), a step whose ⟨S²⟩ jumps from below 1 (last accepted value) to
# S2_JUMP (4) or more is undone
eref = env_float("E_REF", NaN); s2jump = env_float("S2_JUMP", 4.0); ewin = env_float("S2_JUMP_EWIN", 0.02)
@printf("S² jump rule: revert if ⟨S²⟩ goes from < 1 to ≥ %.3g while E/N is within %.3g %% of %s\n", s2jump, 100ewin,
        isfinite(eref) ? @sprintf("E_REF = %.6f", eref) : "the best sampled energy")
ηfloor = env_float("ETA_FLOOR", 1 / 32)          # reverts halve η down to this floor; accepted steps recover it (×1.05)
# delayed spin penalty: λ⟨S²⟩ stays off (⟨S²⟩ only measured every 10 iterations) until the best sampled E/N is within
# S2_START_EWIN (e.g. 0.02 = 2 %) of E_REF, or until iteration S2_START_IT; then it stays on
s2start_ewin = env_float("S2_START_EWIN", NaN); s2start_it = env_int("S2_START_IT", 0)
s2on = s2λ == 0 || (!isfinite(s2start_ewin) && s2start_it == 0)
s2on || @printf("spin penalty delayed: on at %s\n", join(filter(!isempty, [isfinite(s2start_ewin) && isfinite(eref) ? @sprintf("E/N within %.3g %% of E_REF", 100s2start_ewin) : "",
                                                                          s2start_it > 0 ? "iteration $s2start_it" : ""]), " or "))
Elow = -3 * sum(abs, l.J)
for it in it0+1:iters
    t0 = time(); fr = it / iters
    if !s2on && ((s2start_it > 0 && it >= s2start_it) ||
                 (isfinite(s2start_ewin) && isfinite(eref) && isfinite(best[1]) && (best[1] / l.N - eref) / abs(eref) < s2start_ewin))
        global s2on = true; @printf("%5d  spin penalty switched on (λ = %.3g)\n", it, s2λ); flush(stdout)
    end
    λit = s2on ? s2λ : 0.0
    η = ηscale * η0 * (fr < 0.3 ? 1.0 : fr < 0.7 ? 0.4 : 0.15)
    result = try
        psr_step!(r, sym, perms, l.bonds, l.J; nsamples = fr < 0.6 ? ns : 2ns, η = η, rng = rng,
                  nchains = TRAIN_NCHAINS, nburn = PERSIST ? PERSIST_BURN0 : TRAIN_NBURN,
                  persist = PERSIST, nburn_persist = PERSIST_NBURN,
                  max_step = env_float("MAX_STEP", 0.05), diag_shift = dshift, eloc_clip = env_float("ELOC_CLIP", 0.0),
                  s2_lambda = λit, s2_subset = s2sub, measure_s2 = λit != 0 || it == 1 || it % 10 == 0, sr_mode = srmode,
                  chain_de = env_str("DISCARD_BAD_CHAINS", "0") == "1" ? env_float("BAD_CHAIN_DE", 0.5) : 0.0)
    catch err
        recoverable(err) || rethrow()
        nothing
    end
    if result === nothing
        global nrev += 1; global consec += 1; setP!(good); global prev = copy(good)
        global ηscale = max(ηfloor, ηscale / 2); global dshift = min(0.1, 2dshift)
        @printf("%5d  REVERT: numerical minSR failure, η scale %.3f, diag shift %.1e\n", it, ηscale, dshift); flush(stdout)
        consec > maxcons && error("projected training: $maxcons reverts in a row: lower ETA or raise DIAG_SHIFT")
        continue
    end
    E, dE, varE, acc, S2 = result
    Eraw = E                                                # logged value; guards below use the capped mean (ELOC_CLIP)
    clip = env_float("ELOC_CLIP", 0.0) > 0
    clip && (E = ECLIP[]; varE = VCLIP[])
    # collapse guard: energies are measured on the parameters before this step; if they are far above the best so far
    # (or sampling froze), go back to the best parameters and halve the learning rate
    # spike guard (VAR_SPIKE, default 10; 6 also caught heavy-tailed var(E) noise at 6–16× the median): a step whose var(E) or ⟨S²⟩ jumps far above the recent median is also a bad
    # step even when E itself looks fine (e.g. 4×4 J1–J2 it 220: var/N 0.02 → 0.43 with E within 0.2 %); revert it too
    vmed = length(vhist) >= 10 ? sort(vhist)[cld(length(vhist), 2)] : Inf
    smed = length(shist) >= 5 ? sort(shist)[cld(length(shist), 2)] : Inf
    vspike = varE > spikef * vmed
    sspike = isfinite(S2) && (S2 > max(0.05, spikef * smed) || S2 < -0.5)     # exact ⟨S²⟩ ≥ 0: a negative estimate is noise
    eanchor = isfinite(eref) ? eref : (isfinite(best[1]) ? best[1] / l.N : NaN)
    inwin = isfinite(eanchor) && abs(E / l.N - eanchor) <= ewin * abs(eanchor)
    sref = length(shist) >= 5 ? smed : (isempty(shist) ? NaN : shist[end])  # recent typical ⟨S²⟩, not one (possibly noisy) value
    sjump = inwin && isfinite(S2) && isfinite(sref) && 0 <= sref < 1 && S2 >= s2jump
    sspike |= sjump
    hard = !all(isfinite, (E, dE, varE, acc)) || !all(isfinite, getP()) || acc < 0.02 || E < Elow || E > -Elow
    soft = (isfinite(best[1]) && E > best[1] + max(10dE, 0.02 * abs(best[1]))) || vspike || sspike
    if PERSIST && !hard && soft && consec >= 1 && prev == good    # same parameters as the last (reverted) step: re-anchor
        @printf("%5d  REANCHOR (E/N %.6f, var/N %.4f, S² %.4f measured again on the restored parameters): accepted; best and spike histories restart\n",
                it, E / l.N, varE / l.N, S2); flush(stdout)
        global best = (Inf, copy(prev)); empty!(vhist); empty!(shist); soft = false
    end
    if hard || soft
        global nrev += 1; global consec += 1; setP!(good); global prev = copy(good)
        global ηscale = max(ηfloor, ηscale / 2); global dshift = min(0.1, 2dshift)
        sjump && @printf("%5d  S² jump %.3f → %.3f with E/N %.6f within %.3g %% of %.6f\n", it, sref, S2, E / l.N, 100ewin, eanchor)
        @printf("%5d  REVERT (E = %.4f, acc %.3f, var/N %.4f vs median %.4f, S² %.4f vs median %.4f): back to last good parameters, η scale %.3f, diag shift %.1e (%d in a row, %d total)\n",
                it, E, acc, varE / l.N, vmed / l.N, S2, smed, ηscale, dshift, consec, nrev); flush(stdout)
        consec > maxcons && error("projected training: $maxcons reverts in a row: lower ETA or raise DIAG_SHIFT / VAR_SPIKE")
        continue
    end
    global ηscale = min(1.0, 1.05ηscale); global dshift = max(dshift0, 0.9dshift); global consec = 0
    global good = copy(prev)                              # these samples came from prev and passed: new revert target
    push!(vhist, varE); length(vhist) > 20 && popfirst!(vhist)
    isfinite(S2) && (push!(shist, S2); length(shist) > 10 && popfirst!(shist))
    E < best[1] && (global best = (E, copy(prev)))       # prev = the parameters these samples came from
    global prev = getP()
    println(io, join((it, Eraw, dE, varE, acc, S2), ",")); flush(io)
    if it % env_int("CHECKPOINT_EVERY", 25) == 0             # saved state so far, usable before the run ends
        # SAVE_STATE (2026-11-14): "good" (default) = the last accepted parameters, i.e. those whose samples were measured
        # and passed every guard; "best" = the parameters with the lowest sampled energy (the old rule). The lowest of
        # ~3000 noisy estimates is a biased pick, and on 8×8 J1–J2 J2 = 0.5 the saved "best" state checked at +14 %
        # (⟨S²⟩ 2.1) while training reported −1.96 (+1.7 %). Both are written: <stem>.sym/.pp/.bin = SAVE_STATE,
        # <stem>.best.sym/.best.pp = lowest sampled energy (for comparison).
        for (stem, P) in ((out, savep()), (out * ".best", best[2]))
            rb = deepcopy(r); sb = SymRBM(sym.idx, P[1:Pr]); expand!(rb, sb)
            stem == out && atomic_write(stem * ".bin", getparams(rb)); atomic_write(stem * ".sym", sb.p)
            PPF[] === nothing || atomic_write(stem * ".pp", P[Pr+1:Pr+npp()])
            JASF[] === nothing || atomic_write(stem * ".jas", ComplexF64.(P[Pr+npp()+1:end]))
        end
        if isfinite(best[1])                                   # resume point: current parameters + bookkeeping
            atomic_write(out * ".cur", sym.p); PPF[] === nothing || atomic_write(out * ".ppcur", PPF[].φ)
            PERSIST && size(PCHAIN[], 1) == l.N && atomic_write(out * ".chains", Int8.(vec(PCHAIN[])))
            JASF[] === nothing || atomic_write(out * ".jascur", JASF[].v)
            open(out * ".resume.tmp", "w") do f; println(f, it, " ", ηscale, " ", best[1] / l.N, " ", nrev, " ", dshift); end
            mv(out * ".resume.tmp", out * ".resume"; force = true)
        end
    end
    (it == 1 || it % 10 == 0) && (@printf("%5d  E/N = %.6f ± %.6f (S·S %.6f)  var/N %.4f  acc %.2f  S² %.4f  %.1fs%s\n", it, Eraw / l.N, dE / l.N, Eraw / 4l.N, varE / l.N, acc, S2, time() - t0,
                                          (clip ? @sprintf("  clipped %d (capped E/N %.6f)", NCLIP[], E / l.N) : "") *
                                          (NDROP[] > 0 ? @sprintf("  dropped %d trapped chain(s)", NDROP[]) : "")); flush(stdout))
end
close(io)
isfinite(best[1]) && all(isfinite, best[2]) || error("projected training produced no finite RBM; lower ETA or raise DIAG_SHIFT")
begin                                                     # best (lowest sampled E) for comparison; saved state = SAVE_STATE
    rb = deepcopy(r); sb = SymRBM(sym.idx, best[2][1:Pr]); expand!(rb, sb); atomic_write(out * ".best.sym", sb.p)
    PPF[] === nothing || atomic_write(out * ".best.pp", best[2][Pr+1:Pr+npp()])
end
setP!(savep())
@printf("best sampled E/N = %.6f (S·S %.6f); %d reverts; saved state: %s\n", best[1] / l.N, best[1] / 4l.N, nrev,
        SAVE_STATE == "best" ? "lowest sampled energy" : "last accepted parameters")
atomic_write(out * ".bin", getparams(r)); atomic_write(out * ".sym", sym.p)
PPF[] === nothing || atomic_write(out * ".pp", PPF[].φ)
JASF[] === nothing || atomic_write(out * ".jas", JASF[].v)
open(f -> println(f, iters), out * ".done", "w")
if l.N <= 20
    E0, ψ = exact_ground_state(l); v = prbm_vector(r, perms); E = real(dot(v, hmul_lattice(v, l)))
    @printf("EXACT: projected RBM E/N = %.6f (S·S), exact %.6f, rel err %.2e, fidelity %.5f\n", E / 4l.N, E0 / 4l.N, abs((E - E0) / E0), abs2(dot(ψ, v)))
end
