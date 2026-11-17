#!/usr/bin/env julia
#=
mps_sample_contract.jl -- the "DMRG + sampled MPS" alternative to PP-NQS, for the cost comparison in the appendix.

Same Pauli-propagated operator files W(t) (pp_propagate_save.jl), same local estimator
    C_j(t) = E_{σ~|ψ|²}[K_j(σ)],  K_j(σ) = Σ_S c_S (−i)^{n_Y} Π_{q∈Y∪Z} σ_q  ψ(σ⊕F⊕j)/ψ(σ)      (xx; zz: σ'_j instead of ⊕j)
but ψ is a DMRG ground state (ITensorMPS, U(1)), configurations are drawn by perfect sampling of the MPS (independent
samples, no Markov chain), and every amplitude ratio is a product of D×D matrices.

Amplitude ratios, per sample σ: prefix row vectors L_k = A_1[σ_1]⋯A_k[σ_k] and suffix column vectors R_k are built once
(O(N D²)). For a flip group F (all strings with the same X/Y set, min site a, max site b):
    zz: ψ(σ⊕F) = L_{a−1} A_a[σ'_a]⋯A_b[σ'_b] R_{b+1}                       O((b−a+1) D²)
    xx: forward vectors f_k (F applied) for k ≥ a and backward vectors g_k for k ≤ b, then
        ψ(σ⊕F⊕j) = f_{j−1} A_j[σ''_j] g_{j+1} for every admissible j                O((N + n_j) D²)
This is the cheapest exact way to get the ratios from an MPS; it is still O(N D²) per group against O(αN(|F| + n_j))
for the RBM.

Environment:
    LATTICE (square | j1j2), L, J2, MAXDIMS ("64 128 256"; the last is used), SWEEPS (per stage, 6),
    W_DIR, LABEL_X / LABEL_Z (operator labels; empty = skip that channel), STEPS ("0 1 2 3 4" time steps),
    NSAMPLES, SEED, OUT (csv prefix), EXACT (csv of exact C_j(t) with columns time,site,xx_re,xx_im,zz_re,zz_im; optional)
    GROUP_FRACTION (1; < 1 = timing mode: contract a random fraction of the groups, scale the time, write no correlators)
Output: OUT_timing.csv (stage, seconds), OUT_corr.csv (t, site, channel, re, im, sd), and a summary on stdout.
=#
using ITensors, ITensorMPS, LinearAlgebra, Printf, Random, Statistics, Serialization
BLAS.set_num_threads(1)
include(joinpath(@__DIR__, "lattices.jl"))

envs(k, d) = get(ENV, k, d)
envi(k, d) = parse(Int, envs(k, string(d)))

# ---------------------------------------------------------------- operator files -> flip groups
struct Group
    x::UInt128            # flip mask
    a::Int                # first flipped site
    b::Int                # last flipped site
    nflip::Int
    z::Vector{UInt128}    # phase masks
    ct::Vector{ComplexF64} # c (−i)^{n_Y}
end

function load_groups(path)
    open(path, "r") do io
        String(read(io, 4)) == "PPW1" || error("$path: not a PPW1 file")
        N = read(io, Int64); wb = read(io, Int64); n = read(io, Int64); t = read(io, Float64)
        WT = wb == 1 ? UInt8 : wb == 2 ? UInt16 : wb == 4 ? UInt32 : wb == 8 ? UInt64 : wb == 16 ? UInt128 : error("word $wb")
        z = Vector{WT}(undef, n); x = Vector{WT}(undef, n); c = Vector{ComplexF64}(undef, n)
        read!(io, z); read!(io, x); read!(io, c)
        d = Dict{UInt128,Tuple{Vector{UInt128},Vector{ComplexF64}}}()
        for e in 1:n
            xe = UInt128(x[e]); ze = UInt128(z[e])
            zs, cs = get!(() -> (UInt128[], ComplexF64[]), d, xe)
            push!(zs, ze); push!(cs, c[e] * (-im)^count_ones(xe & ze))
        end
        gs = Group[]
        for (xe, (zs, cs)) in d
            if xe == 0
                push!(gs, Group(xe, 0, 0, 0, zs, cs))
            else
                a = trailing_zeros(xe) + 1; b = 128 - leading_zeros(xe)
                push!(gs, Group(xe, a, b, count_ones(xe), zs, cs))
            end
        end
        return gs, N, n, t
    end
end

# ---------------------------------------------------------------- DMRG and the dense MPS
function heisenberg_mpo(lat, sites)
    os = OpSum()
    for (k, (i, j)) in enumerate(lat.bonds)
        J = lat.J[k]; J == 0 && continue
        os += 4J, "Sz", i, "Sz", j
        os += 2J, "S+", i, "S-", j
        os += 2J, "S-", i, "S+", j
    end
    return MPO(os, sites)
end

"Dense site tensors A[k][s] (D_{k−1} × D_k), s = 1 (up, σ = +1), 2 (down, σ = −1)."
function dense_tensors(psi, sites)
    N = length(psi); A = Vector{Vector{Matrix{Float64}}}(undef, N)
    for k in 1:N
        T = dense(psi[k])
        lk = k > 1 ? commonind(psi[k - 1], psi[k]) : nothing
        rk = k < N ? commonind(psi[k], psi[k + 1]) : nothing
        if lk === nothing
            M = array(T, sites[k], rk); A[k] = [reshape(real(M[s, :]), 1, :) for s in 1:2]
        elseif rk === nothing
            M = array(T, lk, sites[k]); A[k] = [reshape(real(M[:, s]), :, 1) for s in 1:2]
        else
            M = array(T, lk, sites[k], rk); A[k] = [Matrix(real(M[:, s, :])) for s in 1:2]
        end
    end
    return A
end

# ---------------------------------------------------------------- one sample: all groups, all sites
spin(s) = s == 1 ? 1.0 : -1.0
flip(s) = 3 - s

function sample_kernel!(accx, accz, A, s::Vector{Int}, gx, gz, N, buf)
    # prefix / suffix vectors for σ
    L = buf.L; R = buf.R
    L[1] = ones(1); for k in 1:N; L[k + 1] = vec(transpose(L[k]) * A[k][s[k]]); end
    R[N + 1] = ones(1); for k in N:-1:1; R[k] = A[k][s[k]] * R[k + 1]; end
    psi0 = L[N + 1][1]
    dmask = UInt128(0); for k in 1:N; s[k] == 2 && (dmask |= UInt128(1) << (k - 1)); end
    sp = buf.sp
    phase(zs, cs) = (A_ = 0.0im; @inbounds for e in eachindex(zs); A_ += isodd(count_ones(zs[e] & dmask)) ? -cs[e] : cs[e]; end; A_)
    # zz channel
    for g in gz
        ndown = count_ones(g.x & dmask)
        2ndown == g.nflip || continue                       # S^z conservation
        Ag = phase(g.z, g.ct); Ag == 0 && continue
        if g.nflip == 0
            ρ = 1.0
        else
            v = L[g.a]
            for k in g.a:g.b
                sk = (g.x >> (k - 1)) & 1 == 1 ? flip(s[k]) : s[k]
                v = vec(transpose(v) * A[k][sk])
            end
            ρ = dot(v, R[g.b + 1]) / psi0
        end
        Aρ = Ag * ρ
        @inbounds for j in 1:N
            sj = spin(s[j]); (g.x >> (j - 1)) & 1 == 1 && (sj = -sj)
            accz[j] += Aρ * sj
        end
    end
    # xx channel
    f = buf.f; gb = buf.g
    for g in gx
        ndown = count_ones(g.x & dmask); nup = g.nflip - ndown
        abs(nup - ndown) == 1 || continue                   # one more flip must restore S^z
        Ag = phase(g.z, g.ct); Ag == 0 && continue
        for k in 1:N
            sp[k] = (g.x >> (k - 1)) & 1 == 1 ? flip(s[k]) : s[k]
        end
        # forward vectors with F applied
        for k in 1:g.a; f[k] = L[k]; end
        for k in g.a:N; f[k + 1] = vec(transpose(f[k]) * A[k][sp[k]]); end
        for k in g.b+1:N+1; gb[k] = R[k]; end
        for k in g.b:-1:1; gb[k] = A[k][sp[k]] * gb[k + 1]; end
        need = nup > ndown ? 2 : 1                           # F lowered S^z (more ups flipped): flip a down spin back up, and vice versa
        @inbounds for j in 1:N
            sp[j] == need || continue                        # flipping j must restore S^z = 0
            amp = dot(vec(transpose(f[j]) * A[j][flip(sp[j])]), gb[j + 1])
            accx[j] += Ag * amp / psi0
        end
    end
    return nothing
end

function main()
    lat_name = envs("LATTICE", "square"); L = envi("L", 4); J2 = parse(Float64, envs("J2", "0"))
    lat = lat_name == "square" ? square(L) : j1j2_square(L; J2 = J2)
    N = lat.N
    maxdims = parse.(Int, split(envs("MAXDIMS", "64 128 256"))); nsw = envi("SWEEPS", 6)
    out = envs("OUT", "mps_pp"); seed = envi("SEED", 1); ns = envi("NSAMPLES", 200)
    timing = open(out * "_timing.csv", "w"); println(timing, "stage,D,value,seconds")
    # DMRG (or a saved MPS from run6_dmrg.jl: MPS_FILE)
    mpsfile = envs("MPS_FILE", "")
    if isempty(mpsfile)
        sites = siteinds("S=1/2", N; conserve_qns = true)
        psi = MPS(sites, [isodd(k) ? "Up" : "Dn" for k in 1:N])
    else
        psi, sites = deserialize(mpsfile); maxdims = Int[]
        println("loaded ", mpsfile, ", maxlinkdim ", maxlinkdim(psi))
    end
    H = heisenberg_mpo(lat, sites)
    E = isempty(mpsfile) ? 0.0 : real(inner(psi', H, psi)) / real(inner(psi, psi)); tdmrg = 0.0
    for D in maxdims
        sw = Sweeps(nsw); setmaxdim!(sw, D); setcutoff!(sw, 1e-12); setnoise!(sw, 1e-6, 1e-7, 0.0)
        t0 = time(); E, psi = dmrg(H, psi, sw; outputlevel = 0); dt_ = time() - t0; tdmrg += dt_
        @printf("DMRG D = %5d  E/N = %.8f (Pauli)  maxlinkdim %d  %.1f s\n", D, E / N, maxlinkdim(psi), dt_); flush(stdout)
        println(timing, "dmrg,$D,$(E / N),$dt_")
    end
    D = maxlinkdim(psi)
    orthogonalize!(psi, 1); normalize!(psi)
    A = dense_tensors(psi, sites)
    # sampling
    Random.seed!(seed); t0 = time()
    S = [sample(psi) for _ in 1:ns]
    tsamp = (time() - t0) / ns
    @printf("perfect sampling: %.3e s per sample (D = %d)\n", tsamp, D); println(timing, "sample,$D,,$tsamp")
    # sanity: energy-free check of the dense tensors (|ψ(σ)|² from the dense product vs the MPS)
    labels_x = envs("LABEL_X", ""); labels_z = envs("LABEL_Z", ""); wdir = envs("W_DIR", "W")
    steps = parse.(Int, split(envs("STEPS", "0 1 2 3 4")))
    corr = open(out * "_corr.csv", "w"); println(corr, "t,site,channel,re,im,sd")
    nth = Threads.nthreads()
    for st in steps
        gx = isempty(labels_x) ? Group[] : load_groups(joinpath(wdir, "W_$(labels_x)_t$(st).bin"))[1]
        gz = Group[]; nz = 0; t = 0.0
        if !isempty(labels_z)
            gz, _, nz, t = load_groups(joinpath(wdir, "W_$(labels_z)_t$(st).bin"))
        else
            t = load_groups(joinpath(wdir, "W_$(labels_x)_t$(st).bin"))[4]
        end
        frac = parse(Float64, envs("GROUP_FRACTION", "1"))
        ngx, ngz = length(gx), length(gz)
        if frac < 1
            rng = MersenneTwister(seed + st)
            gx = gx[randperm(rng, ngx)[1:max(1, round(Int, frac * ngx))]]
            gz = gz[randperm(rng, ngz)[1:max(1, round(Int, frac * ngz))]]
        end
        valsx = zeros(ComplexF64, N, ns); valsz = zeros(ComplexF64, N, ns)
        t0 = time()
        Threads.@threads for c in 1:nth
            buf = (L = Vector{Vector{Float64}}(undef, N + 1), R = Vector{Vector{Float64}}(undef, N + 1),
                   f = Vector{Vector{Float64}}(undef, N + 1), g = Vector{Vector{Float64}}(undef, N + 1), sp = zeros(Int, N))
            for i in c:nth:ns
                ax = zeros(ComplexF64, N); az = zeros(ComplexF64, N)
                sample_kernel!(ax, az, A, S[i], gx, gz, N, buf)
                valsx[:, i] = ax; valsz[:, i] = az
            end
        end
        tc = time() - t0
        per = tc * nth / ns / (frac < 1 ? frac : 1.0)
        @printf("t = %.3f  groups x %d z %d (fraction %.3g)  contraction %.3e s per sample per thread%s (%d threads, wall %.1f s)\n",
                t, ngx, ngz, frac, per, frac < 1 ? " (scaled to all groups)" : "", nth, tc); flush(stdout)
        println(timing, "contract_t$(st),$D,$(ngx + ngz),$per")
        frac < 1 && continue                                  # timing mode: partial sums are not correlators
        for j in 1:N
            isempty(gx) || println(corr, join((t, j, "xx", real(mean(valsx[j, :])), imag(mean(valsx[j, :])), std(real(valsx[j, :])) / sqrt(ns)), ","))
            isempty(gz) || println(corr, join((t, j, "zz", real(mean(valsz[j, :])), imag(mean(valsz[j, :])), std(real(valsz[j, :])) / sqrt(ns)), ","))
        end
        flush(corr)
    end
    close(corr); close(timing)
    @printf("DMRG total %.1f s, D = %d, E/N = %.8f\n", tdmrg, D, E / N)
end

main()
