# train_plaquette.jl -- VMC (stochastic reconfiguration) for the L×L J1–J2 model in the vDBF plaquette frame
# (plaquette_frame.jl). Cell-translation-symmetric complex RBM (F filters) + plaquette one-body term g(c_p).
#
#   L=6 J2=0.5 F=32 ITERS=1000 NS=4000 OUT=<stem> julia -t 8 --project=../../code/env train_plaquette.jl
#
# Env: CHAINS (Markov chains, default max(32, threads)), L, J2, F (filters; hidden units F·L²/4, so F = 4α matches a full-translation RBM of density α), ITERS, NS
# (samples/iteration), SWEEP (Metropolis steps between samples, default N), ETA (0.02), ETA_END (0.002, cosine decay),
# SHIFT (SR diagonal shift, 1e-3 → SHIFT_END 1e-4), SEED, E_REF (E/N in S·S units, optional), RESUME=1 (from <stem>.pf),
# INIT=<other stem>.pf (warm start, same L and F; e.g. J2 = 0.45 → 0.5), EXACT=1 (L = 4: exact energy at the end).
# U_FILE=<16×16 text> (frame optimised at this J2), SIGN_FILE=<16 ints> (plaquette sign rule), G_REF, SIGN_INIT=1.
# Outputs: <stem>.pf (best parameters), <stem>.pfcur (current), <stem>.log.csv. Energies printed in S·S units per site.
include(joinpath(@__DIR__, "plaquette_frame.jl"))   # failed_approaches/plaquette_frame/
using Base.Threads, Statistics

envf(k, d) = parse(Float64, get(ENV, k, string(d))); envi(k, d) = parse(Int, get(ENV, k, string(d)))
L = envi("L", 4); J2 = envf("J2", 0.5); F = envi("F", 16); ITERS = envi("ITERS", 500); NS = envi("NS", 2000)
ETA0 = envf("ETA", 0.02); ETA1 = envf("ETA_END", 0.002); SH0 = envf("SHIFT", 1e-3); SH1 = envf("SHIFT_END", 1e-4)
SEED = envi("SEED", 1); EREF = envf("E_REF", NaN); OUT = get(ENV, "OUT", "pf_L$(L)_J2_$(J2)_F$(F)")

function main()
    # U_FILE: 16×16 plaquette unitary (row-major text) optimised at this J2 (e.g. J2 = 0.2: Néel-like plaquettes, not singlets)
    umat = haskey(ENV, "U_FILE") ? permutedims(reshape(parse.(Float64, split(read(ENV["U_FILE"], String))), 16, 16)) : nothing
    l = PFLattice(L, J2; umat = umat); N = l.N
    r = PFRBM(l, F; scale = 0.01, rng = Xoshiro(SEED))
    # start near the frame's reference (Néel in every plaquette = product of plaquette singlets): G_REF = g(Néel) − g(other)
    r.g[0b0110+1] = envf("G_REF", 0.0)
    # optional plaquette sign rule (best translation-invariant rule for the exact 4×4 J2 = 0.5 state, 93 % of the weight)
    if get(ENV, "SIGN_INIT", "0") == "1"
        s = haskey(ENV, "SIGN_FILE") ? parse.(Int, split(read(ENV["SIGN_FILE"], String))) :
            (-1, 1, 1, -1, -1, -1, -1, -1, -1, 1, -1, -1, 1, 1, 1, -1)
        for c in 0:15; s[c+1] < 0 && (r.g[c+1] += im * π); end
    end
    tables!(r, l)
    it0 = 0
    if get(ENV, "RESUME", "0") == "1" && isfile(OUT * ".pfcur")
        v = Vector{ComplexF64}(undef, nparams(r)); read!(OUT * ".pfcur", v); setp!(r, l, v)
        it0 = isfile(OUT * ".it") ? parse(Int, readline(OUT * ".it")) : 0; println("resumed at iteration $it0")
    elseif haskey(ENV, "INIT")
        v = Vector{ComplexF64}(undef, nparams(r)); read!(ENV["INIT"], v); setp!(r, l, v); println("warm start from ", ENV["INIT"])
    end
    SWEEP = envi("SWEEP", 4N); nth = nthreads(); nch = envi("CHAINS", max(32, nth))   # many short chains: the frame is peaked
    chains = [PFChain(r, l, Xoshiro(SEED * 1000 + k)) for k in 1:nch]
    @threads for ch in chains; for _ in 1:100N; mstep!(ch, r, l); end; end      # burn-in
    P = nparams(r); per = cld(NS, nch); ns = per * nch
    O = zeros(ComplexF64, ns, P); El = zeros(ComplexF64, ns)
    @printf("plaquette frame L=%d J2=%.3f: E_ref/N = %.6f (plaquette singlets); F=%d, %d hidden, %d params, %d samples, %d threads\n",
            L, J2, pf_reference_energy(l), F, F * l.Np, P, ns, nth); println("$nch chains, $SWEEP Metropolis steps between samples")
    log = open(OUT * ".log.csv", it0 == 0 ? "w" : "a"); it0 == 0 && println(log, "it,E,err,var,acc,eta,sec")
    best = (Inf, getp(r)); t00 = time()
    for it in it0+1:ITERS
        t0 = time(); x = (it - 1) / max(ITERS - 1, 1)
        η = ETA1 + (ETA0 - ETA1) * (1 + cos(π * x)) / 2; sh = SH0 * (SH1 / SH0)^x
        @threads for k in 1:nch
            ch = chains[k]; ch.acc = 0; ch.tried = 0; Ok = zeros(ComplexF64, P); B = PFBuf(F * l.Np)
            for s in 1:per
                for _ in 1:SWEEP; mstep!(ch, r, l); end
                i = (k - 1) * per + s
                El[i] = local_energy(r, l, ch.θ, ch.LC, ch.cfg, B)
                logderivs!(Ok, r, l, ch.θ, ch.cfg); @views O[i, :] .= Ok
            end
        end
        E = mean(El); varE = mean(abs2, El .- E); err = sqrt(varE / ns)
        acc = sum(c.acc for c in chains) / max(1, sum(c.tried for c in chains))
        if !isfinite(E) || !isfinite(varE)
            println("non-finite energy at iteration $it: restoring best"); setp!(r, l, best[2]); foreach(c -> refresh!(c, r), chains); continue
        end
        real(E) < best[1] && (best = (real(E), getp(r)))
        Om = mean(O; dims = 1); Oc = O .- Om
        S = (Oc' * Oc) ./ ns; Fv = (Oc' * (El .- E)) ./ ns
        S[diagind(S)] .+= sh .* (1 .+ real.(diag(S)))                         # relative + absolute shift
        δ = S \ Fv
        setp!(r, l, getp(r) .- η .* δ); foreach(c -> refresh!(c, r), chains)
        dt = time() - t0
        @printf(log, "%d,%.8f,%.8f,%.6f,%.3f,%.5f,%.2f\n", it, real(E) / N, err / N, varE / N, acc, η, dt); flush(log)
        if it % 10 == 0 || it == it0 + 1
            @printf("%5d  E/N = %.6f ± %.6f%s  var/N %.4f  acc %.2f  %.2fs\n", it, real(E) / N, err / N,
                    isfinite(EREF) ? @sprintf(" (%+.3f %%)", 100 * (real(E) / N - EREF) / abs(EREF)) : "", varE / N, acc, dt)
        end
        if it % 25 == 0 || it == ITERS
            write(OUT * ".pfcur", getp(r)); write(OUT * ".pf", best[2]); open(f -> println(f, it), OUT * ".it", "w")
        end
    end
    close(log)
    @printf("done in %.1f min; best sampled E/N = %.6f\n", (time() - t00) / 60, best[1] / N)
    if get(ENV, "EXACT", "0") == "1" && N <= 20
        Ee = pf_exact_energy(r, l)
        @printf("EXACT (full sum, final parameters): E/N = %.6f%s\n", Ee, isfinite(EREF) ? @sprintf("  (%+.3f %% vs %.6f)", 100 * (Ee - EREF) / abs(EREF), EREF) : "")
    end
end
main()
