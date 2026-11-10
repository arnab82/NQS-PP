# plaquette_frame.jl -- RBM ground states of the L×L J1–J2 model in the vDBF plaquette frame.
#
# Frame (Shrikhande, Bachhar, Rodríguez-Jiménez, Valeev & Mayhall, PRX Quantum 7, 043022 (2026), Eq. 23): on every 2×2
# plaquette apply u = e^{iθ5 G5} e^{iθ4 G4} e^{iθ3 G3} e^{iθ2 G2} e^{iθ1 G1} with the paper's generators made Sz-conserving,
#     G1 = [Y1X2]_Sz, G2 = [Y3X4]_Sz, G3 = [Y1X3]_Sz, G4 = [Y2X4]_Sz,  [Y_iX_j]_Sz = (Y_iX_j − X_iY_j)/2,
#     G5 = P0 X1X2X3Y4 P0      (P0: plaquette S^z = 0 projector),
# (identical action on the plaquette Néel state and its S^z = 0 images; u is real orthogonal). The optimal angles
#     θ = (π/2, −π/2 − atan(1/√5), −atan 2, −π/2, 3π/4)
# take the Néel product state to the product of plaquette singlets (E/N = −0.4375 S·S at any J2 < 1, since the
# plaquette diagonal couplings commute with the plaquette ring). U = ⊗_p u. We train ψ̃ = U†Ψ on H̃ = U†HU:
#     ⟨Ψ|H|Ψ⟩ = ⟨ψ̃|H̃|ψ̃⟩, exact, variational. Every bond term of H becomes a 16×16 block (inside a plaquette) or a
# 256×256 block (between two plaquettes); blocks are stored as sparse rows and shared between equivalent bonds.
#
# Ansatz in the frame: RBM with 2×2-cell translation symmetry (the symmetry U keeps) plus a learnable plaquette
# one-body term g(c_p) (16 complex numbers; carries the plaquette sign rule and visible biases):
#     log ψ̃(σ) = Σ_{f,t} log cosh(b_f + Σ_i W_f[τ_t(i)] σ_i) + Σ_p g(c_p),
# t runs over the (L/2)² cell translations, τ_t maps a site to its image shifted by −t. Ratios use per-plaquette tables
#     V[m, c, p] = Σ_{k∈p} W_f[τ_t(k)] σ_k(c),   m = (f, t),
# so a move or a local-energy matrix element that changes plaquettes p, q costs O(M) (M = F·L²/4 hidden units).
#
# Sites: plaquette p = a + (L/2) b (origin (2a, 2b)), corner c = (x mod 2) + 2 (y mod 2); local config index
# c_p ∈ 0..15 with corner k at bit (3 − k), bit 0 = spin up (σ = +1). Energies in S·S units unless stated.

using LinearAlgebra, Random, Printf

const PF_THETA = (π / 2, -π / 2 - atan(1 / sqrt(5)), -atan(2.0), -π / 2, 3π / 4)

kron_list(ms) = reduce(kron, ms)
function op4(d::Dict{Int,Matrix{ComplexF64}})
    I2 = ComplexF64[1 0; 0 1]; kron_list([get(d, k, I2) for k in 0:3])
end
"""plaquette unitary u (16×16 real orthogonal) for angles θ"""
function plaquette_u(θ = PF_THETA)
    X = ComplexF64[0 1; 1 0]; Y = ComplexF64[0 -im; im 0]
    gp(i, j) = (op4(Dict(i => Y, j => X)) - op4(Dict(i => X, j => Y))) / 2
    nd = [count_ones(a) for a in 0:15]; P0 = Diagonal(ComplexF64.(nd .== 2))
    G = [gp(0, 1), gp(2, 3), gp(0, 2), gp(1, 3), P0 * op4(Dict(0 => X, 1 => X, 2 => X, 3 => Y)) * P0]
    u = Matrix{ComplexF64}(I, 16, 16)
    for (t, g) in zip(θ, G); u = exp(im * t * Matrix(g)) * u; end
    maximum(abs, imag(u)) < 1e-12 || error("plaquette u is not real")
    return real(u)
end

struct PFLattice
    L::Int; N::Int; Np::Int; Lc::Int
    xy::Vector{Tuple{Int,Int}}            # site → (x, y)
    J2::Float64
    blocks::Vector{Tuple{Int,Int,Int}}    # (p, q, matrix id); q == 0: intra-plaquette block
    rows::Vector{Vector{Vector{Tuple{Int,Float64}}}}   # matrix id → row (0-based index + 1) → [(col, value)]
    u::Matrix{Float64}
    shift::Matrix{Int}                    # shift[p, t]: plaquette p translated by −t (cell units)
end
pf_site(L, x, y) = 4 * (mod(x, L) ÷ 2 + (L ÷ 2) * (mod(y, L) ÷ 2)) + mod(x, 2) + 2 * mod(y, 2) + 1
pf_bit(c::Integer, k::Integer) = (c >> (3 - k)) & 1            # 1 = down
pf_sigma(c::Integer, k::Integer) = 1 - 2 * pf_bit(c, k)

function embed_ss(nsites, i, j)           # S_i·S_j on an nsites block, positions i ≠ j (0 = most significant)
    D = 2^nsites; m = zeros(D, D)
    for a in 0:D-1
        bi = (a >> (nsites - 1 - i)) & 1; bj = (a >> (nsites - 1 - j)) & 1
        if bi == bj; m[a+1, a+1] += 0.25
        else
            m[a+1, a+1] -= 0.25
            b = a ⊻ (1 << (nsites - 1 - i)) ⊻ (1 << (nsites - 1 - j)); m[b+1, a+1] += 0.5
        end
    end
    m
end

function PFLattice(L::Int, J2::Float64; θ = PF_THETA, umat = nothing, tol = 1e-12)
    iseven(L) && L >= 4 || error("plaquette frame needs even L ≥ 4")
    N = L * L; Np = N ÷ 4; Lc = L ÷ 2
    xy = Vector{Tuple{Int,Int}}(undef, N)
    for y in 0:L-1, x in 0:L-1; xy[pf_site(L, x, y)] = (x, y); end
    u = umat === nothing ? plaquette_u(θ) : Matrix{Float64}(umat); uu = kron(u, u)
    norm(u' * u - I) < 1e-10 || error("plaquette u is not orthogonal")
    # bonds grouped by plaquette pair; block signature = sorted list of (local position i, j, J)
    groups = Dict{Tuple{Int,Int},Vector{Tuple{Int,Int,Float64}}}()
    for y in 0:L-1, x in 0:L-1
        i = pf_site(L, x, y)
        for (dx, dy, J) in ((1, 0, 1.0), (0, 1, 1.0), (1, 1, J2), (1, -1, J2))
            J == 0 && continue
            j = pf_site(L, x + dx, y + dy); p = (i - 1) ÷ 4 + 1; q = (j - 1) ÷ 4 + 1
            if p == q; push!(get!(groups, (p, 0), Tuple{Int,Int,Float64}[]), ((i - 1) % 4, (j - 1) % 4, J))
            else
                (a, b) = p < q ? (p, q) : (q, p); ii = (i - 1) % 4 + (p == a ? 0 : 4); jj = (j - 1) % 4 + (q == a ? 0 : 4)
                push!(get!(groups, (a, b), Tuple{Int,Int,Float64}[]), (min(ii, jj), max(ii, jj), J))
            end
        end
    end
    sigs = Dict{Any,Int}(); rows = Vector{Vector{Vector{Tuple{Int,Float64}}}}(); blocks = Tuple{Int,Int,Int}[]
    for (key, bl) in sort(collect(groups); by = first)
        sig = (key[2] == 0, sort(bl))
        mid = get!(sigs, sig) do
            ns = key[2] == 0 ? 4 : 8
            h = sum(J * embed_ss(ns, i, j) for (i, j, J) in bl)
            ht = key[2] == 0 ? u' * h * u : uu' * h * uu
            push!(rows, [[(c, ht[c+1, r+1]) for c in 0:size(ht, 1)-1 if abs(ht[c+1, r+1]) > tol] for r in 0:size(ht, 1)-1])
            length(rows)
        end
        push!(blocks, (key[1], key[2], mid))
    end
    shift = Matrix{Int}(undef, Np, Np)       # t = (tx, ty) index tx + Lc ty + 1
    for p in 1:Np, t in 1:Np
        a = (p - 1) % Lc; b = (p - 1) ÷ Lc; tx = (t - 1) % Lc; ty = (t - 1) ÷ Lc
        shift[p, t] = mod(a - tx, Lc) + Lc * mod(b - ty, Lc) + 1
    end
    PFLattice(L, N, Np, Lc, xy, J2, blocks, rows, u, shift)
end

"""energy per site of the plaquette-frame reference product state U|Néel⟩ (checks the frame: −0.4375 for the singlets)"""
function pf_reference_energy(l::PFLattice)
    neel = 0b0110; E = 0.0
    for (p, q, mid) in l.blocks
        r = q == 0 ? neel : neel * 16 + neel
        for (c, v) in l.rows[mid][r+1]; c == r && (E += v); end
    end
    E / l.N
end

# ------------------------------------------------------------------ ansatz
mutable struct PFRBM
    F::Int
    W::Matrix{ComplexF64}     # F × N
    b::Vector{ComplexF64}     # F
    g::Vector{ComplexF64}     # 16
    V::Array{ComplexF64,3}    # M × 16 × Np tables
    bt::Vector{ComplexF64}    # M (b_f repeated over t)
    EV::Array{ComplexF64,3}   # exp(V)
    EVi::Array{ComplexF64,3}  # exp(−V)
end
nparams(r::PFRBM) = length(r.W) + length(r.b) + length(r.g)
getp(r::PFRBM) = vcat(vec(r.W), r.b, r.g)
function setp!(r::PFRBM, l::PFLattice, v)
    nW = length(r.W); F = r.F
    r.W .= reshape(v[1:nW], size(r.W)); r.b .= v[nW+1:nW+F]; r.g .= v[nW+F+1:end]; tables!(r, l); r
end
function PFRBM(l::PFLattice, F::Int; scale = 0.01, rng = Xoshiro(1))
    M = F * l.Np
    r = PFRBM(F, scale .* complex.(randn(rng, F, l.N), randn(rng, F, l.N)), zeros(ComplexF64, F), zeros(ComplexF64, 16),
              zeros(ComplexF64, M, 16, l.Np), zeros(ComplexF64, M), zeros(ComplexF64, M, 16, l.Np), zeros(ComplexF64, M, 16, l.Np))
    tables!(r, l)
end
# hidden unit m = f + F (t − 1); weight on site (p, k) for unit (f, t): W[f, 4 (shift[p, t] − 1) + k + 1]
function tables!(r::PFRBM, l::PFLattice)
    F = r.F; fill!(r.V, 0)
    @inbounds for p in 1:l.Np, t in 1:l.Np, k in 0:3
        sp = 4 * (l.shift[p, t] - 1) + k + 1
        for c in 0:15, f in 1:F
            r.V[f+F*(t-1), c+1, p] += r.W[f, sp] * pf_sigma(c, k)
        end
    end
    for t in 1:l.Np, f in 1:F; r.bt[f+F*(t-1)] = r.b[f]; end
    r.EV .= exp.(r.V); r.EVi .= exp.(.-r.V)
    r
end
@inline function logcosh(z::ComplexF64)
    s = real(z) < 0 ? -z : z
    s + log1p(exp(-2s)) - log(2.0)
end
theta!(θ, r::PFRBM, cfg) = (θ .= r.bt; for p in eachindex(cfg); θ .+= @view r.V[:, cfg[p]+1, p]; end; θ)
sumlogcosh(θ) = (s = zero(ComplexF64); @inbounds for x in θ; s += logcosh(x); end; s)
logpsi(r::PFRBM, θ, cfg) = sumlogcosh(θ) + sum(r.g[c+1] for c in cfg)

"""log ψ(σ′)/ψ(σ) for σ′ = σ with plaquettes p → cp′ and q → cq′ (q = 0: only p changes); LC = Σ log cosh θ"""
@inline function logratio(r::PFRBM, θ, LC, cfg, p, cpn, q, cqn)
    s = zero(ComplexF64); cp = cfg[p]
    if q == 0
        @inbounds @simd for m in eachindex(θ); s += logcosh(θ[m] + r.V[m, cpn+1, p] - r.V[m, cp+1, p]); end
        return s - LC + r.g[cpn+1] - r.g[cp+1]
    end
    cq = cfg[q]
    @inbounds @simd for m in eachindex(θ)
        s += logcosh(θ[m] + r.V[m, cpn+1, p] - r.V[m, cp+1, p] + r.V[m, cqn+1, q] - r.V[m, cq+1, q])
    end
    s - LC + r.g[cpn+1] - r.g[cp+1] + r.g[cqn+1] - r.g[cq+1]
end

# Fast local energy. cosh(θ + Δ)/cosh θ = ½(1 + tanh θ) e^Δ + ½(1 − tanh θ) e^−Δ with e^Δ = EV[c′]·EVi[c] per plaquette,
# so each matrix element costs 4 complex products per hidden unit (no exp/log), logs taken every 16 factors.
struct PFBuf; a::Vector{ComplexF64}; b::Vector{ComplexF64}; α::Vector{ComplexF64}; β::Vector{ComplexF64}; end
PFBuf(M::Int) = PFBuf(zeros(ComplexF64, M), zeros(ComplexF64, M), zeros(ComplexF64, M), zeros(ComplexF64, M))
@inline function prodratio1(B::PFBuf, EV, EVi, c, p)
    s = zero(ComplexF64); pr = one(ComplexF64); M = length(B.α)
    @inbounds for m in 1:M
        pr *= B.α[m] * EV[m, c+1, p] + B.β[m] * EVi[m, c+1, p]
        m & 15 == 0 && (s += log(pr); pr = one(ComplexF64))
    end
    s + log(pr)
end
@inline function prodratio2(B::PFBuf, EV, EVi, c1, p, c2, q)
    s = zero(ComplexF64); pr = one(ComplexF64); M = length(B.α)
    @inbounds for m in 1:M
        pr *= B.α[m] * EV[m, c1+1, p] * EV[m, c2+1, q] + B.β[m] * EVi[m, c1+1, p] * EVi[m, c2+1, q]
        m & 15 == 0 && (s += log(pr); pr = one(ComplexF64))
    end
    s + log(pr)
end
function local_energy(r::PFRBM, l::PFLattice, θ, LC, cfg, B::PFBuf)
    @inbounds for m in eachindex(θ); t = tanh(θ[m]); B.a[m] = (1 + t) / 2; B.b[m] = (1 - t) / 2; end
    E = zero(ComplexF64); EV = r.EV; EVi = r.EVi
    @inbounds for (p, q, mid) in l.blocks
        if q == 0
            cp = cfg[p]
            for m in eachindex(θ); B.α[m] = B.a[m] * EVi[m, cp+1, p]; B.β[m] = B.b[m] * EV[m, cp+1, p]; end
            for (c, v) in l.rows[mid][cp+1]
                E += c == cp ? v : v * exp(prodratio1(B, EV, EVi, c, p) + r.g[c+1] - r.g[cp+1])
            end
        else
            cp = cfg[p]; cq = cfg[q]; rr = cp * 16 + cq
            for m in eachindex(θ)
                B.α[m] = B.a[m] * EVi[m, cp+1, p] * EVi[m, cq+1, q]; B.β[m] = B.b[m] * EV[m, cp+1, p] * EV[m, cq+1, q]
            end
            for (c, v) in l.rows[mid][rr+1]
                c == rr && (E += v; continue)
                c1 = c >> 4; c2 = c & 15
                E += v * exp(prodratio2(B, EV, EVi, c1, p, c2, q) + r.g[c1+1] - r.g[cp+1] + r.g[c2+1] - r.g[cq+1])
            end
        end
    end
    E
end

function local_energy(r::PFRBM, l::PFLattice, θ, LC, cfg)
    E = zero(ComplexF64)
    @inbounds for (p, q, mid) in l.blocks
        if q == 0
            rr = cfg[p]
            for (c, v) in l.rows[mid][rr+1]
                E += c == rr ? v : v * exp(logratio(r, θ, LC, cfg, p, c, 0, 0))
            end
        else
            rr = cfg[p] * 16 + cfg[q]
            for (c, v) in l.rows[mid][rr+1]
                E += c == rr ? v : v * exp(logratio(r, θ, LC, cfg, p, c >> 4, q, c & 15))
            end
        end
    end
    E
end

"""log-derivatives O (length nparams) at θ, cfg"""
function logderivs!(O, r::PFRBM, l::PFLattice, θ, cfg)
    F = r.F; N = l.N; fill!(O, 0)
    @inbounds for t in 1:l.Np, f in 1:F
        th = tanh(θ[f+F*(t-1)])
        O[length(r.W)+f] += th
        for p in 1:l.Np
            sp0 = 4 * (l.shift[p, t] - 1); c = cfg[p]
            for k in 0:3; O[f+F*(sp0+k)] += th * pf_sigma(c, k); end   # W[f, s] at f + F (s − 1)
        end
    end
    nWb = length(r.W) + F
    @inbounds for c in cfg; O[nWb+c+1] += 1; end
    O
end

# ------------------------------------------------------------------ Metropolis (S^z-conserving)
mutable struct PFChain
    cfg::Vector{Int}; θ::Vector{ComplexF64}; LC::ComplexF64; rng::Xoshiro; acc::Int; tried::Int
end
function PFChain(r::PFRBM, l::PFLattice, rng)
    cfg = fill(0b0110, l.Np)                  # Néel in every plaquette = the frame's reference (S^z = 0)
    θ = zeros(ComplexF64, length(r.bt)); theta!(θ, r, cfg)
    PFChain(cfg, θ, sumlogcosh(θ), rng, 0, 0)
end
refresh!(ch::PFChain, r::PFRBM) = (theta!(ch.θ, r, ch.cfg); ch.LC = sumlogcosh(ch.θ); ch)
const PF_SECTOR = [[c for c in 0:15 if count_ones(c) == n] for n in 0:4]
function accept!(ch::PFChain, r::PFRBM, p, cpn, q, cqn, lr)
    @inbounds for m in eachindex(ch.θ)
        ch.θ[m] += r.V[m, cpn+1, p] - r.V[m, ch.cfg[p]+1, p]
        q == 0 || (ch.θ[m] += r.V[m, cqn+1, q] - r.V[m, ch.cfg[q]+1, q])
    end
    ch.cfg[p] = cpn; q == 0 || (ch.cfg[q] = cqn)
    ch.LC = sumlogcosh(ch.θ); ch.acc += 1
end
"""one Metropolis step: with prob. ½ exchange two opposite spins anywhere, else redraw one plaquette in its S^z sector"""
function mstep!(ch::PFChain, r::PFRBM, l::PFLattice)
    rng = ch.rng; ch.tried += 1
    if rand(rng) < 0.5
        i = rand(rng, 1:l.N); pi_ = (i - 1) ÷ 4 + 1; ki = (i - 1) % 4; bi = pf_bit(ch.cfg[pi_], ki)
        j = i; pj = pi_; kj = ki
        for _ in 1:64
            j = rand(rng, 1:l.N); pj = (j - 1) ÷ 4 + 1; kj = (j - 1) % 4
            pf_bit(ch.cfg[pj], kj) != bi && break
        end
        pf_bit(ch.cfg[pj], kj) == bi && return
        if pi_ == pj
            cn = ch.cfg[pi_] ⊻ (1 << (3 - ki)) ⊻ (1 << (3 - kj)); lr = logratio(r, ch.θ, ch.LC, ch.cfg, pi_, cn, 0, 0)
            rand(rng) < exp(2 * real(lr)) && accept!(ch, r, pi_, cn, 0, 0, lr)
        else
            ci = ch.cfg[pi_] ⊻ (1 << (3 - ki)); cj = ch.cfg[pj] ⊻ (1 << (3 - kj))
            lr = logratio(r, ch.θ, ch.LC, ch.cfg, pi_, ci, pj, cj)
            rand(rng) < exp(2 * real(lr)) && accept!(ch, r, pi_, ci, pj, cj, lr)
        end
    else
        p = rand(rng, 1:l.Np); sec = PF_SECTOR[count_ones(ch.cfg[p])+1]; cn = rand(rng, sec)
        cn == ch.cfg[p] && return
        lr = logratio(r, ch.θ, ch.LC, ch.cfg, p, cn, 0, 0)
        rand(rng) < exp(2 * real(lr)) && accept!(ch, r, p, cn, 0, 0, lr)
    end
end

# ------------------------------------------------------------------ exact full sum (small L): S^z = 0 sector
function pf_exact_energy(r::PFRBM, l::PFLattice)
    l.N <= 20 || error("exact sum only for N ≤ 20")
    θ = zeros(ComplexF64, length(r.bt)); lps = ComplexF64[]; els = ComplexF64[]
    cfg = zeros(Int, l.Np)
    for s in 0:(1 << l.N)-1
        count_ones(s) == l.N ÷ 2 || continue
        for p in 1:l.Np; cfg[p] = (s >> (4 * (l.Np - p))) & 15; end
        theta!(θ, r, cfg); LC = sumlogcosh(θ)
        push!(lps, LC + sum(r.g[c+1] for c in cfg)); push!(els, local_energy(r, l, θ, LC, cfg))
    end
    w = exp.(2 .* real.(lps .- maximum(real, lps))); real(sum(w .* els) / sum(w)) / l.N
end
