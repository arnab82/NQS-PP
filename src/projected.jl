#=
projected.jl -- point-group-projected RBM for frustrated models.

    ψ_P(σ) = Σ_{g ∈ G} ψ_RBM(g·σ),       (g·σ)_q = σ_{g⁻¹(q)}

G = the point group of the lattice (C4v on the square: 8 elements), so ψ_P is exactly invariant
(A1 irrep). Combined with the translation-symmetric (SymRBM) evaluator, ψ_P has the full space-group
symmetry; complex parameters learn the sign structure on top of the Marshall prior.

Implementation: per configuration, cache θ_g = b + W (g·σ) and L_g = log ψ_RBM(g·σ) (with its fixed
sign) for every g. A move flipping sites F in σ flips g(F) in g·σ, so
    ψ_P(σ′)/ψ_P(σ) = Σ_g w_g · ratio_RBM(g·σ; g(F)),      w_g = ψ_RBM(g·σ) / ψ_P(σ)
and ∂ log ψ_P / ∂p = Σ_g w_g O(g·σ). Cost: |G| × the plain RBM.

Fast path (pstate with tables from ptables(r), used by sampling, training and checks): no transcendental functions per
hidden unit. With ρ_h = e^{θ_h}/(e^{θ_h}+e^{−θ_h}) cached per g, and the state-independent tables e^{∓2W},
    cosh(θ_h + d_h)/cosh(θ_h) = ρ_h e^{d_h} + (1 − ρ_h) e^{−d_h},     d_h = −2 Σ_{q∈F} W_hq s_q,
so a two-flip ratio is a product of M factors of 3 complex multiplications (log taken once per 64 factors). The same
identity gives the all-pairs S² sum in (N/2)² · M multiply-adds per g instead of (N/2)² · M log-cosh pairs.
Used by train_projected.jl (training) and estimate_corr_projected (contraction, slow generic path).
=#
using Statistics: median
# (loaded by PauliNQS.jl) include(joinpath(@__DIR__, "pairproduct.jl"))

"State-independent tables for the fast ratios: e^{−2W} and e^{+2W}. Rebuild after every parameter update."
struct PTab{T}
    em::Matrix{T}
    ep::Matrix{T}
end
ptables(r::RBM{T}) where {T} = PTab{T}(exp.(-2 .* r.W), exp.(2 .* r.W))

"ρ = e^θ/(e^θ + e^{−θ}), stable for either sign of Re θ."
@inline ρof(θ) = real(θ) >= 0 ? 1 / (1 + exp(-2θ)) : (e = exp(2θ); e / (1 + e))

struct PState{T}
    gσ::Vector{Vector{Float64}}     # g·σ for each g
    θ::Vector{Vector{T}}            # θ_g
    L::Vector{ComplexF64}           # log ψ_RBM(g·σ) including the Marshall sign as iπ if negative
    ρ::Vector{Vector{T}}            # ρ(θ_g) for the fast path (empty without tables)
    tab::Union{Nothing,PTab{T}}
    pp::Vector{PPState}             # pair-product factor of g·σ (empty without PPF[])
end

"""
Long-range two-body Jastrow factor J(σ) = exp(½ Σ_{i≠j} v(d_ij) σ_i σ_j), one complex parameter per minimum-image distance (complex: holomorphic like the RBM, so the
complex SR step applies unchanged; Im v is a distance-dependent phase)
class d_ij (distances equal to 1e-6). J is invariant under every lattice symmetry (it depends on distances only), so
ψ_P(σ) = J(σ) Σ_g χ(g) ψ(g·σ): it adds log J(σ) to every g-term and multiplies every ratio by J(σ')/J(σ). Exchange
ratios are O(1) with h = Vσ cached: Δ log J = −2σ_i h_i − 2σ_j h_j + 4 V_ij σ_i σ_j. Set by train_projected.jl (JASTROW=1)
or by loading <stem>.jas.
"""
mutable struct ProjJastrow
    cls::Matrix{Int32}          # distance class of (i, j), 0 on the diagonal
    v::Vector{ComplexF64}       # one parameter per class
    V::Matrix{ComplexF64}          # v[cls], synced by jas_sync!
    dist::Vector{Float64}       # class distances (for printing)
end
const JASF = Ref{Union{Nothing,ProjJastrow}}(nothing)
function ProjJastrow(l; v0 = 0.0)
    N = l.N; A1 = l.Lcell[1] .* l.a1; A2 = l.Lcell[2] .* l.a2
    d = zeros(N, N)
    for i in 1:N, j in 1:N
        i == j && continue
        dx0 = l.pos[j] .- l.pos[i]
        d[i, j] = minimum(hypot((dx0 .+ n1 .* A1 .+ n2 .* A2)...) for n1 in -1:1, n2 in -1:1)
    end
    ds = sort(unique(round.(d[d .> 0]; digits = 6)))
    cls = zeros(Int32, N, N)
    for i in 1:N, j in 1:N
        i == j || (cls[i, j] = searchsortedfirst(ds, round(d[i, j]; digits = 6)))
    end
    J = ProjJastrow(cls, fill(complex(v0), length(ds)), zeros(ComplexF64, N, N), ds); jas_sync!(J)
end
jas_sync!(J::ProjJastrow) = (for i in eachindex(J.cls); c = J.cls[i]; J.V[i] = c == 0 ? 0.0im : J.v[c]; end; J)
jas_log(J::ProjJastrow, σ) = 0.5 * dot(σ, J.V * σ)
"Δ log J for flipping the sites F of σ (any set): −2 Σ_{q∈F} σ_q (h_q − Σ_{q'∈F} V_qq' σ_q'), h = Vσ."
function jas_flip(J::ProjJastrow, σ, F)
    Δ = 0.0im
    for q in F
        hq = 0.0im
        @inbounds for k in eachindex(σ); hq += J.V[k, q] * σ[k]; end
        for q2 in F; hq -= J.V[q2, q] * σ[q2]; end
        Δ -= 2 * σ[q] * hq
    end
    Δ
end
"∂ log J / ∂v_c = Σ_{i<j, cls = c} σ_i σ_j, added into O."
function jas_logderivs!(O, J::ProjJastrow, σ)
    N = length(σ)
    @inbounds for i in 1:N, j in i+1:N; O[J.cls[i, j]] += σ[i] * σ[j]; end
    O
end
save_jas(path, J::ProjJastrow) = (open(path * ".tmp", "w") do f; write(f, J.v); end; mv(path * ".tmp", path; force = true))
function load_jas!(J::ProjJastrow, path)
    if filesize(path) == sizeof(J.v); read!(path, J.v)
    elseif filesize(path) == sizeof(J.v) ÷ 2; x = zeros(length(J.v)); read!(path, x); J.v .= x   # real (older runs)
    else error("$path: $(filesize(path)) bytes, expected $(sizeof(J.v))") end
    jas_sync!(J)
end

"Point group of an L×L square with PBC as site permutations perm[g][q] = g(q) (sites in cell order of square lattices)."
function square_point_group(l)
    L = l.Lcell[1]; @assert l.Lcell[1] == l.Lcell[2] && l.m == 1
    site = Dict((l.cell[q][1] - 1, l.cell[q][2] - 1) => q for q in 1:l.N)
    ops = [(x, y) -> (x, y), (x, y) -> (-y, x), (x, y) -> (-x, -y), (x, y) -> (y, -x),
           (x, y) -> (-x, y), (x, y) -> (x, -y), (x, y) -> (y, x), (x, y) -> (-y, -x)]
    return [[site[mod.(op(l.cell[q][1] - 1, l.cell[q][2] - 1), L)] for q in 1:l.N] for op in ops]
end

"C4v acting on the square cells of a bilayer while preserving the layer index."
function bilayer_square_point_group(l)
    Lx,Ly=l.Lcell; Lx==Ly || error("C4v requires a square bilayer cluster")
    l.m==2 || error("bilayer point group expects two sites per cell")
    site=Dict((l.cell[q][1]-1,l.cell[q][2]-1,l.basis[q])=>q for q in 1:l.N)
    ops=[(x,y)->(x,y),(x,y)->(-y,x),(x,y)->(-x,-y),(x,y)->(y,-x),
         (x,y)->(-x,y),(x,y)->(x,-y),(x,y)->(y,x),(x,y)->(-y,-x)]
    [[site[(mod(op(l.cell[q][1]-1,l.cell[q][2]-1)[1],Lx),
            mod(op(l.cell[q][1]-1,l.cell[q][2]-1)[2],Ly),l.basis[q])] for q in 1:l.N] for op in ops]
end

apply(perm, σ) = (out = similar(σ); out[perm] .= σ; out)          # (g·σ)_{g(q)} = σ_q

function logamp(r::RBM{T}, σ, θ) where {T}
    lp = logpsi(r, σ, θ)
    return marshall(r, σ) < 0 ? lp + im * π : complex(lp)
end

"""
Characters χ(g) of the target irrep, in the order of `perms` (default: all +1, the fully symmetric A1). Set
`PG_CHARS[] = [...]` (or env PG_CHARS="1,1,-1,...") for a ground state in another one-dimensional irrep, e.g. the
12-site kagome ground state (χ = −1 for rotations by odd multiples of 60°). Then ψ_P(σ) = Σ_g χ(g) ψ_RBM(g·σ).
"""
const PG_CHARS = Ref{Vector{Float64}}(Float64[])
pchars(G) = isempty(PG_CHARS[]) ? (isempty(strip(get(ENV, "PG_CHARS", ""))) ? ones(G) : (PG_CHARS[] = parse.(Float64, split(ENV["PG_CHARS"], ',')))) : PG_CHARS[]

"Characters of the exact ground state ψ (full 2^N vector) under perms: ⟨ψ|gψ⟩ (±1 for a 1D irrep)."
function ground_state_chars(ψ, perms, N)
    [sum(ψ[i + 1] * conj(ψ[index_of(apply(p, config_of(i, N))) + 1]) for i in 0:length(ψ)-1) / sum(abs2, ψ) for p in perms] .|> real
end

# Spin-parity projection (Nomura & Imada, PRX 11, 031034 (2021)): ψ_P(σ) = Σ_g χ(g) [ψ(gσ) + p ψ(−gσ)], p = ±1
# (even / odd total S). Implemented as |G| extra terms whose configuration is −gσ: TERM_SIGN[] = [1…1, −1…−1] with the
# permutation list duplicated and characters [χ; pχ]. Flipping sites F of σ flips g(F) in −gσ as well, so ratios,
# updates, local energies, S² and log-derivatives need no change. The contraction kernels evaluate term k as
# ⟨U_k σ| U_k (W O) U_k† |ψ⟩; the global flip conjugates X → X, Y → −Y, Z → −Z, so relabel() multiplies each Pauli
# string of a flipped term by (−1)^(number of z bits) and the Z_j observable gets a further −1. Empty = no flipped terms.
const TERM_SIGN = Ref{Vector{Float64}}(Float64[])
@inline tsign(k) = (ts = TERM_SIGN[]; isempty(ts) ? 1.0 : ts[k])
"""
    with_spin_parity(perms, sp) -> perms′

sp = 0: unchanged (TERM_SIGN cleared). sp = ±1: duplicated permutations, TERM_SIGN = [+1…, −1…], PG_CHARS[] = [χ; sp·χ]
(χ = the current point-group characters). Call after the irrep is fixed.
"""
function with_spin_parity(perms, sp)
    sp == 0 && (TERM_SIGN[] = Float64[]; return perms)
    sp in (1, -1) || error("spin parity must be 0, 1 or -1, got $sp")
    G = length(perms); χ = pchars(G); length(χ) == G || error("with_spin_parity: characters for |G| = $G expected")
    PG_CHARS[] = vcat(χ, sp .* χ); TERM_SIGN[] = vcat(ones(G), -ones(G))
    return vcat(perms, perms)
end
"Spin parity saved with a trained state (<stem>.spinparity), 0 if none; applies it to perms."
load_spin_parity(perms, stem) = with_spin_parity(perms, isfile(stem * ".spinparity") ? parse(Int, strip(read(stem * ".spinparity", String))) : 0)

function pstate(r::RBM{T}, perms, σ, tab::Union{Nothing,PTab{T}} = nothing) where {T}
    gσ = [tsign(k) == 1.0 ? apply(p, σ) : -apply(p, σ) for (k, p) in enumerate(perms)]
    θ = [theta(r, s) for s in gσ]
    χ = pchars(length(perms)); length(χ) == length(perms) || error("PG_CHARS has $(length(χ)) entries, |G| = $(length(perms))")
    L = [logamp(r, s, t) + (χ[k] < 0 ? im * π : 0.0) + log(abs(χ[k]) + 1e-300) for (k, (s, t)) in enumerate(zip(gσ, θ))]
    ρ = tab === nothing ? Vector{T}[] : [ρof.(t) for t in θ]
    pps = PPState[]
    if PPF[] !== nothing
        pps = [pp_init(PPF[], s) for s in gσ]; L .+= [ps.logdet for ps in pps]
    end
    JASF[] === nothing || (L .+= jas_log(JASF[], σ))         # Jastrow: the same for every g
    return PState{T}(gσ, θ, L, ρ, tab, pps)
end

"log ψ_P(σ) (complex)."
function plog(st::PState)
    Lm = maximum(real, st.L)
    isfinite(Lm) || return complex(-Inf)                  # every term zero (all singular): ψ_P(σ) = 0, not NaN
    return Lm + log(sum(exp(l - Lm) for l in st.L))
end

"Weights w_g = ψ_RBM(g·σ)/ψ_P(σ)."
function pweights(st::PState)
    lp = plog(st)
    isfinite(real(lp)) || return zeros(ComplexF64, length(st.L))
    return [exp(l - lp) for l in st.L]
end

"""
    flogratio(r, tab, s, ρ, i, j) -> log[ψ_RBM(s ⊕ {i,j}) / ψ_RBM(s)]   (fast path, two flips; complex, sign as iπ)
"""
function flogratio(r::RBM{T}, tab::PTab{T}, s, ρ, i, j) where {T}
    si, sj = s[i], s[j]
    Δ = complex(-2r.a[i] * si - 2r.a[j] * sj); (r.A[i] ⊻ r.A[j]) && (Δ += im * π)
    Ei, Eib = si > 0 ? (tab.em, tab.ep) : (tab.ep, tab.em)
    Ej, Ejb = sj > 0 ? (tab.em, tab.ep) : (tab.ep, tab.em)
    M = length(ρ); h0 = 1
    @inbounds while h0 <= M
        p = one(T)
        for h in h0:min(h0 + 63, M)
            p *= ρ[h] * Ei[h, i] * Ej[h, j] + (1 - ρ[h]) * Eib[h, i] * Ejb[h, j]
        end
        Δ += log(complex(p)); h0 += 64
    end
    return Δ
end

# Singular pair-product terms: when det F = 0 for a term's configuration (exact zeros of the pairing function, e.g. the
# d-wave start, or chance), pp_init returns a placeholder (log det = −Inf, no row/column maps). The term has zero
# amplitude, but after a move it may not, so it is never updated by ratios: its new amplitude is computed directly
# (term_logamp) and pflip! rebuilds it. More of these occur with the spin-parity terms (Big Red smoke test, 2026-11-11).
@inline ppsing(ps) = !isfinite(real(ps.logdet))
"Full log amplitude of term k at configuration s (= its g·σ), with the pair product: used for singular terms."
function term_logamp(r::RBM, s, k, ld)
    χ = pchars(length(PG_CHARS[]) > 0 ? length(PG_CHARS[]) : k)
    θ = theta(r, s); L = logamp(r, s, θ) + ld
    isempty(PG_CHARS[]) || (L += (χ[k] < 0 ? im * π : 0.0) + log(abs(χ[k]) + 1e-300))
    JASF[] === nothing || (L += jas_log(JASF[], s))
    return L
end
"Contribution exp(L_k(σ ⊕ F) − lp) of a singular term k (gF: the flipped sites in its frame)."
function singular_term(r::RBM, st::PState, k, gF, lp)
    s2 = copy(st.gσ[k]); for q in gF; s2[q] = -s2[q]; end
    ld = pp_init(PPF[], s2).logdet
    isfinite(real(ld)) || return zero(ComplexF64)
    return exp(term_logamp(r, s2, k, ld) - lp)
end

"ψ_P(σ ⊕ F)/ψ_P(σ)."
function pratio(r::RBM, perms, st::PState, F)
    if st.tab !== nothing && length(F) == 2
        lp = plog(st); acc = zero(ComplexF64)
        accs = zero(ComplexF64)                                   # singular terms: absolute, Jastrow included
        for (k, p) in enumerate(perms)
            if !isempty(st.pp) && ppsing(st.pp[k])
                accs += singular_term(r, st, k, (p[F[1]], p[F[2]]), lp); continue
            end
            t = exp(st.L[k] - lp + flogratio(r, st.tab, st.gσ[k], st.ρ[k], p[F[1]], p[F[2]]))
            isempty(st.pp) || (t *= pp_ratio(PPF[], st.pp[k], p[F[1]], p[F[2]])[1])
            acc += t
        end
        JASF[] === nothing || (acc *= exp(jas_flip(JASF[], st.gσ[1], (perms[1][F[1]], perms[1][F[2]]))))
        return acc + accs
    end
    w = pweights(st); acc = zero(ComplexF64); accs = zero(ComplexF64); lp = plog(st)
    for (k, p) in enumerate(perms)
        gF = [p[q] for q in F]
        if !isempty(st.pp) && ppsing(st.pp[k])
            accs += singular_term(r, st, k, gF, lp); continue
        end
        t = w[k] * ratio(r, st.gσ[k], st.θ[k], gF)
        isempty(st.pp) || (t *= pp_ratio_general(PPF[], st.pp[k], st.gσ[k], gF))
        acc += t
    end
    JASF[] === nothing || (acc *= exp(jas_flip(JASF[], st.gσ[1], [perms[1][q] for q in F])))
    return acc + accs
end

"Apply the flips F (sites of σ) to the cached state."
function pflip!(r::RBM, perms, st::PState, F)
    fast = st.tab !== nothing && length(F) == 2
    ΔJ = JASF[] === nothing ? 0.0 : jas_flip(JASF[], st.gσ[1], [perms[1][q] for q in F])
    for (k, p) in enumerate(perms)
        gF = fast ? (p[F[1]], p[F[2]]) : [p[q] for q in F]          # tuple: no allocation on the hot path
        if !isempty(st.pp) && (ppsing(st.pp[k]) || length(F) != 2 ||
                               (rq = pp_ratio(PPF[], st.pp[k], gF[1], gF[2]); abs(rq[1]) < 1e-12))
            flip!(r, st.gσ[k], st.θ[k], gF)                      # singular before or after: rebuild this term
            st.pp[k] = pp_init(PPF[], st.gσ[k])
            st.L[k] = term_logamp(r, st.gσ[k], k, st.pp[k].logdet)
            fast && (st.ρ[k] .= ρof.(st.θ[k]))
            continue
        end
        Δ = fast ? flogratio(r, st.tab, st.gσ[k], st.ρ[k], gF[1], gF[2]) : log(complex(ratio(r, st.gσ[k], st.θ[k], gF)))
        if !isempty(st.pp)                                        # exchange: rank-2 update of F⁻¹
            rat, q = rq; pp_apply!(PPF[], st.pp[k], gF[1], gF[2], rat, q); Δ += log(rat)
        end
        flip!(r, st.gσ[k], st.θ[k], gF)
        st.L[k] += Δ + ΔJ
        fast && (st.ρ[k] .= ρof.(st.θ[k]))
    end
    return st
end

# Bond moves: with probability BOND_MOVE_P[] a proposal swaps the two spins of a uniformly chosen bond of
# SAMPLER_BONDS[] (rejected unless antiparallel) instead of a random up–down pair anywhere. Both proposals are
# symmetric, so their mixture keeps detailed balance. They matter near dimer / plaquette states, where a random
# exchange almost always creates a parallel dimer (amplitude ≈ 0): Shastry–Sutherland 6×6 at J′/J = 0.63 trained with
# acceptance 0.07. Set by train_projected.jl / check_projected.jl (BOND_MOVES=p, bonds of the lattice); 0 = off.
const SAMPLER_BONDS = Ref{Vector{Tuple{Int,Int}}}(Tuple{Int,Int}[])
const BOND_MOVE_P = Ref(0.0)
# Persistent chains (PERSIST_CHAINS=1 in train_projected.jl): every chain continues from where it stopped in the previous
# call instead of restarting from a random configuration. The chains then accumulate thousands of sweeps over the
# training, so regions of |ψ|² that a short burn-in from random starts never reaches are sampled and trained on.
# PCHAIN[] (N × nchains) holds the last configuration of every chain; empty = no stored chains yet.
const PCHAIN = Ref(zeros(0, 0))
"Metropolis (exchange moves, optionally bond moves) on |ψ_P|², chains threaded. Returns N × nsamples configurations.
persist = true: start chain c from PCHAIN[][:, c] (if stored, same N × nchains, finite amplitude) with `nburn_persist`
sweeps instead of `nburn`, and store every chain's last configuration back in PCHAIN[]."
function psample(r::RBM, perms, nsamples::Int; nchains = max(16, Threads.nthreads()), nburn = 50, thin = 1,
                 rng = Random.default_rng(), tab = ptables(r), persist = false, nburn_persist = 10)
    N = nvisible(r); per = cld(nsamples, nchains)
    out = Matrix{Float64}(undef, N, per * nchains); seeds = rand(rng, UInt64, nchains); acc = zeros(Int, nchains)
    have = persist && size(PCHAIN[]) == (N, nchains)
    persist && !have && (PCHAIN[] = zeros(N, nchains))
    burns = fill(nburn, nchains)
    Threads.@threads for c in 1:nchains
        crng = Xoshiro(seeds[c])
        σ = random_sector_config(N, crng); st = pstate(r, perms, σ, tab)
        if have
            σp = PCHAIN[][:, c]; stp = pstate(r, perms, σp, tab)
            isfinite(real(plog(stp))) && ((σ, st) = (σp, stp); burns[c] = nburn_persist)
        end
        # a nontrivial irrep makes ψ_P(σ) = 0 exactly on configurations fixed by some g with χ(g) = −1; a chain started
        # there never moves (all ratios NaN), so start only from configurations with a finite, nonzero amplitude
        tries = 0
        while !isfinite(real(plog(st))) && tries < 10_000
            σ = random_sector_config(N, crng); st = pstate(r, perms, σ, tab); tries += 1
        end
        ups = findall(>(0), σ); dns = findall(<(0), σ)
        pos = zeros(Int, N); for (k, q) in enumerate(ups); pos[q] = k; end; for (k, q) in enumerate(dns); pos[q] = k; end
        pb = BOND_MOVE_P[]; bonds = SAMPLER_BONDS[]; (pb > 0 && isempty(bonds)) && error("BOND_MOVE_P > 0 but SAMPLER_BONDS is empty")
        nb = burns[c]
        for s in 1:(nb + per * thin)
            for _ in 1:N
                if pb > 0 && rand(crng) < pb
                    a, b = bonds[rand(crng, eachindex(bonds))]
                    σ[a] == σ[b] && continue                               # parallel bond: rejected proposal
                    iu, id = σ[a] > 0 ? (pos[a], pos[b]) : (pos[b], pos[a])
                else
                    iu = rand(crng, eachindex(ups)); id = rand(crng, eachindex(dns))
                end
                F = (ups[iu], dns[id])
                if rand(crng) < abs2(pratio(r, perms, st, F))
                    pflip!(r, perms, st, F); σ[F[1]] = -σ[F[1]]; σ[F[2]] = -σ[F[2]]
                    ups[iu], dns[id] = F[2], F[1]; pos[F[2]] = iu; pos[F[1]] = id; acc[c] += 1
                end
            end
            if s > nb && (s - nb) % thin == 0
                out[:, (c - 1) * per + (s - nb) ÷ thin] .= σ
            end
        end
        persist && (PCHAIN[][:, c] .= σ)
    end
    return out[:, 1:nsamples], sum(acc) / ((sum(burns) + nchains * per * thin) * N)
end

# Bad-region chain filter (2026-11-14). On frustrated 8×8 states |ψ|² can have two disconnected regions: a good one
# (+1.6–1.9 % in energy, ⟨S²⟩ ≈ 0.1) and a spin-contaminated one (+5–8 %, ⟨S²⟩ ≈ 0.6–1). Metropolis chains never move
# between them, so which region a chain samples depends on its random start (8×8 J1–J2 J2 = 0.45: 2 of 8 seeds, 0.5: 3 of 8).
# chain_filter computes each chain's mean local energy and keeps only the chains within `de` per site (Pauli units, default 0.5: trapped chains sit ≈ 4 above) of the
# median chain (or below an absolute `emax` per site if given). psample stores chain c in columns (c−1)·per+1 … c·per.
"Columns of σs (psample output, `nchains` chains) whose chain passes the energy filter; returns (keep, chain_E_per_site, n_kept)."
function chain_filter(r::RBM, perms, σs::AbstractMatrix, nchains::Int, bonds, Js; de = 0.5, emax = NaN, tab = ptables(r))
    N, Ns = size(σs); per = cld(Ns, nchains); el = zeros(Ns)
    Threads.@threads for s in 1:Ns
        σ = σs[:, s]; el[s] = real(plocal_energy(r, perms, pstate(r, perms, σ, tab), σ, bonds, Js))
    end
    nc = cld(Ns, per); ec = [sum(@view el[(c - 1) * per + 1:min(c * per, Ns)]) / length((c - 1) * per + 1:min(c * per, Ns)) / N for c in 1:nc]
    cut = isfinite(emax) ? emax : sort(ec)[cld(nc, 2)] + de
    okc = ec .<= cut
    keep = [okc[cld(s, per)] for s in 1:Ns]
    return keep, ec, count(okc)
end

function plocal_energy(r::RBM, perms, st::PState, σ, bonds, Js)
    e = zero(ComplexF64)
    if !isempty(st.pp) && st.tab !== nothing && !any(ppsing, st.pp)   # pair product: O(1) exchange ratios from per-g tables
        tabs = [pp_tables(PPF[], ps) for ps in st.pp]; lp = plog(st)
        hJ = JASF[] === nothing ? nothing : JASF[].V * σ
        for k in eachindex(bonds)
            a, b = bonds[k]; J = Js[k]
            σ[a] == σ[b] && (e += J; continue)
            acc = zero(ComplexF64)
            for (g, p) in enumerate(perms)
                Q, Pm, T = tabs[g]
                acc += exp(st.L[g] - lp + flogratio(r, st.tab, st.gσ[g], st.ρ[g], p[a], p[b])) *
                       pp_ratio_tab(PPF[], st.pp[g], Q, Pm, T, p[a], p[b])
            end
            hJ === nothing || (acc *= exp(-2σ[a] * hJ[a] - 2σ[b] * hJ[b] + 4JASF[].V[a, b] * σ[a] * σ[b]))
            e += -J + 2J * acc
        end
        return e
    end
    for k in eachindex(bonds)
        a, b = bonds[k]; J = Js[k]
        e += σ[a] == σ[b] ? J : -J + 2J * pratio(r, perms, st, (a, b))
    end
    return e
end

"""
    ps2_local(r, perms, st, σ) -> ⟨σ|S²_tot|ψ_P⟩ / ψ_P(σ)     (spin units, S^z = 0 sector)

Same identity as s2_local for the plain RBM: S²_loc = N/2 + Σ_{i up, j down} ψ_P(σ^{ij}) / ψ_P(σ), all (N/2)² pairs.
"""
function ps2_local(r::RBM{T}, perms, st::PState, σ) where {T}
    s = complex(length(σ) / 2)
    if st.tab !== nothing && (isempty(st.pp) || !any(ppsing, st.pp))   # fast path: per g, all (up, down) pairs of g·σ
        lp = plog(st); M = length(r.b); α = zeros(T, M); β = zeros(T, M); em, ep = st.tab.em, st.tab.ep
        for k in eachindex(st.L)
            gs = st.gσ[k]; ρ = st.ρ[k]; acc = zero(ComplexF64)
            pt = isempty(st.pp) ? nothing : pp_tables(PPF[], st.pp[k])
            hJ = JASF[] === nothing ? nothing : JASF[].V * gs
            for i in eachindex(gs)
                gs[i] > 0 || continue
                @inbounds for h in 1:M
                    α[h] = ρ[h] * em[h, i]; β[h] = (1 - ρ[h]) * ep[h, i]
                end
                for j in eachindex(gs)
                    gs[j] < 0 || continue
                    Δ = complex(-2r.a[i] + 2r.a[j]); (r.A[i] ⊻ r.A[j]) && (Δ += im * π)
                    h0 = 1
                    @inbounds while h0 <= M
                        p = one(T)
                        for h in h0:min(h0 + 63, M)
                            p *= α[h] * ep[h, j] + β[h] * em[h, j]
                        end
                        Δ += log(complex(p)); h0 += 64
                    end
                    hJ === nothing || (Δ += -2gs[i] * hJ[i] - 2gs[j] * hJ[j] + 4JASF[].V[i, j] * gs[i] * gs[j])
                    acc += pt === nothing ? exp(Δ) : exp(Δ) * pp_ratio_tab(PPF[], st.pp[k], pt[1], pt[2], pt[3], i, j)
                end
            end
            s += exp(st.L[k] - lp) * acc
        end
        return s
    end
    ups = findall(>(0), σ); dns = findall(<(0), σ)
    for i in ups, j in dns
        s += pratio(r, perms, st, [i, j])
    end
    return s
end

"∂ log ψ_P/∂p for the shared (SymRBM) parameters: Σ_g w_g O(g·σ)."
function plogderivs!(O, sym::SymRBM, st::PState, buf)
    fill!(O, 0); w = pweights(st); Pr = length(sym.p); Or = view(O, 1:Pr); bufr = view(buf, 1:Pr)
    for k in eachindex(st.L)
        sym_logderivs!(bufr, sym, st.gσ[k], st.θ[k]); Or .+= w[k] .* bufr
        isempty(st.pp) || pp_logderivs!(view(O, Pr+1:Pr+npp()), PPF[], st.pp[k], w[k])   # pair-product parameters
    end
    JASF[] === nothing || jas_logderivs!(view(O, Pr+npp()+1:length(O)), JASF[], st.gσ[1])   # Jastrow (same for every g)
    return O
end

npp() = PPF[] === nothing ? 0 : length(PPF[].φ)
njas() = JASF[] === nothing ? 0 : length(JASF[].v)

"One minSR step for the projected, translation-symmetric RBM. Returns (E, σE, varE, acc, ⟨S²⟩ or NaN). s2_lambda > 0:
minimise ⟨H⟩ + λ⟨S²⟩ (S² on s2_subset random samples if > 0)."
const NCLIP = Ref(0); const ECLIP = Ref(NaN); const VCLIP = Ref(NaN)   # last psr_step! with ELOC_CLIP: clipped count, mean, variance
const NDROP = Ref(0)                      # last psr_step! with chain_de > 0: chains dropped as trapped
function psr_step!(r::RBM{T}, sym::SymRBM, perms, bonds, Js; nsamples = 2000, η = 0.01, diag_shift = 1e-3,
                   nchains = max(16, Threads.nthreads()), nburn = 30, thin = 2, rng = Random.default_rng(), max_step = 0.05,
                   s2_lambda = 0.0, s2_subset = 0, measure_s2 = false, sr_mode = :auto, eloc_clip = 0.0,
                   persist = false, nburn_persist = 10, chain_de = 0.0) where {T}
    tab = ptables(r)
    σs, acc = psample(r, perms, nsamples; nchains = nchains, nburn = nburn, thin = thin, rng = rng, tab = tab,
                      persist = persist, nburn_persist = nburn_persist)
    Ns = size(σs, 2); Pr = length(sym.p); P = Pr + npp() + njas()
    E = Vector{ComplexF64}(undef, Ns); O = Matrix{ComplexF64}(undef, P, Ns)
    want_s2 = s2_lambda != 0 || measure_s2
    m = want_s2 && 0 < s2_subset < Ns ? s2_subset : Ns          # exact S² on m random samples, penalty reweighted by Ns/m
    insub = falses(Ns); want_s2 && (insub[m == Ns ? (1:Ns) : randperm(rng, Ns)[1:m]] .= true)
    S2 = zeros(ComplexF64, Ns)
    Threads.@threads for s in 1:Ns
        σ = σs[:, s]; st = pstate(r, perms, σ, tab)
        E[s] = plocal_energy(r, perms, st, σ, bonds, Js)
        insub[s] && (S2[s] = ps2_local(r, perms, st, σ))
        plogderivs!(@view(O[:, s]), sym, st, zeros(ComplexF64, P))
    end
    all(isfinite, E) || throw(DomainError(:local_energy, "non-finite projected local energies; reject this RBM step"))
    # Trapped chains (DISCARD_BAD_CHAINS in training): a chain whose mean local energy per site exceeds the median chain by
    # more than chain_de sits in an unphysical region of |ψ|² that Metropolis does not leave; its samples are dropped before
    # the SR solve (same rule as chain_filter in the checks and contractions), and a persistent chain is re-seeded from a
    # kept chain so that it does not stay trapped. Otherwise one trapped chain shifts the whole step and the guard reverts it.
    NDROP[] = 0
    if chain_de > 0
        N = size(σs, 1); per = cld(Ns, nchains); nc = cld(Ns, per)
        rng_c(c) = (c - 1) * per + 1:min(c * per, Ns)
        ec = [real(sum(@view E[rng_c(c)])) / length(rng_c(c)) / N for c in 1:nc]
        cut = sort(ec)[cld(nc, 2)] + chain_de; okc = ec .<= cut
        if !all(okc)
            NDROP[] = count(!, okc)
            keep = [okc[cld(s, per)] for s in 1:Ns]
            E = E[keep]; O = O[:, keep]; S2 = S2[keep]; insub = insub[keep]; Ns = count(keep)
            m = want_s2 ? max(count(insub), 1) : Ns
            if persist && size(PCHAIN[], 2) == nc
                good = findall(okc)
                for c in findall(!, okc); PCHAIN[][:, c] .= PCHAIN[][:, good[mod1(c, length(good))]]; end
            end
        end
    end
    all(isfinite, O) || throw(DomainError(:log_derivatives, "non-finite projected log derivatives; reject this RBM step"))
    want_s2 && !all(isfinite, S2) && throw(DomainError(:s2_local, "non-finite projected S² values; reject this RBM step"))
    Eraw = E                              # reported energy and variance: always the unclipped estimator
    if eloc_clip > 0                      # ELOC_CLIP = k (NetKet convention): |E_loc − median| capped at k · mean|E_loc − median|
        med = median(real.(E)) + im * median(imag.(E)); dev = abs.(E .- med); lim = eloc_clip * max(sum(dev) / Ns, 1e-12)
        NCLIP[] = count(>(lim), dev)
        NCLIP[] > 0 && (E = [d > lim ? med + (e - med) * (lim / d) : e for (e, d) in zip(E, dev)])
        ECLIP[] = real(sum(E) / Ns); VCLIP[] = sum(abs2, E .- sum(E) / Ns) / Ns
    end
    S2m = want_s2 ? sum(S2[insub]) / m : zero(ComplexF64)
    G = s2_lambda != 0 ? E .+ (s2_lambda * Ns / m) .* (insub .* (S2 .- S2m)) : E      # force of ⟨H⟩ + λ⟨S²⟩; E reported bare
    Ē = sum(Eraw) / Ns; Ḡ = sum(G) / Ns; Oc = O .- sum(O; dims = 2) ./ Ns
    # minSR solves an Ns × Ns system; when Ns > P the identical update (push-through identity
    # O†(OO† + εI)⁻¹ = (O†O + εI)⁻¹O†, same ε) comes from the P × P SR matrix: Ns² → P² memory, Ns³ → P³ time
    if sr_mode === :sr || (sr_mode === :auto && Ns > P)
        Sm = (conj.(Oc) * transpose(Oc)) ./ Ns; Sm[diagind(Sm)] .+= diag_shift
        δ = cholesky(Hermitian(Sm)) \ (conj.(Oc) * ((G .- Ḡ) ./ Ns))
    else
        Tm = (transpose(Oc) * conj.(Oc)) ./ Ns; Tm[diagind(Tm)] .+= diag_shift
        δ = conj.(Oc) * (cholesky(Hermitian(Tm)) \ ((G .- Ḡ) ./ Ns))
    end
    step = η .* (eltype(sym.p) <: Real ? real.(δ) : δ)
    all(isfinite, step) || throw(DomainError(:minsr_step, "non-finite projected minSR update; reject this RBM step"))
    nst = norm(step); nst > max_step && (step .*= max_step / nst)      # trust region: no single wild update
    sym.p .-= @view step[1:Pr]
    if PPF[] !== nothing
        PPF[].φ .-= @view step[Pr+1:Pr+npp()]
        PP_SINGLET[] && symmetrize_singlet!(PPF[])      # keep f(x,y) = f(y,x): the pair product stays an exact singlet
    end
    JASF[] === nothing || (JASF[].v .-= @view step[Pr+npp()+1:P]; jas_sync!(JASF[]))   # Jastrow
    expand!(r, sym)
    varE = sum(abs2, Eraw .- Ē) / Ns
    return real(Ē), sqrt(varE / Ns), varE, acc, want_s2 ? real(S2m) : NaN
end

"Exact projected state on the full 2^N basis (validation)."
function prbm_vector(r::RBM, perms)
    N = nvisible(r); v = zeros(ComplexF64, 1 << N); idx = sector_indices(N)
    logs = [plog(pstate(r, perms, config_of(i, N))) for i in idx]; m = maximum(real, logs)
    for (k, i) in enumerate(idx)
        v[i + 1] = exp(logs[k] - m)
    end
    return v ./ norm(v)
end

# ==========================================
# Contraction with the projected state (needs pp_nqs_lib.jl): reuse the fast all-j kernels once per g.
#   ⟨σ|W σ^a_j|ψ_P⟩/ψ_P(σ) = Σ_g w_g ⟨g·σ| (gWg⁻¹) σ^a_{g(j)} |ψ_RBM⟩/ψ_RBM(g·σ)
# The Pauli strings are relabelled by g (flip and Z sites q → g(q)); the coefficients and the phase
# factor are unchanged, so the kernel on (g·σ, θ_g) with the relabelled groups returns the g-term at g(j).
# ==========================================
relabel(groups, p, sgn = 1.0) = [FlipGroupPP(Int16[p[q] for q in grp.flips], Int16[p[q] for q in grp.zsites], grp.zoff,
    sgn == 1.0 ? grp.ct : [grp.ct[e] * (isodd(grp.zoff[e + 1] - grp.zoff[e]) ? -1 : 1) for e in eachindex(grp.ct)]) for grp in groups]   # sgn = −1: spin-flipped term

function estimate_corr_projected(r::RBM{T}, perms, σs::AbstractMatrix, groups; tab = FlipTables(r), channel::Symbol = :xx) where {T}
    PPF[] === nothing || error("the PP-NQS contraction does not support the pair-product factor yet")
    JASF[] === nothing || error("the generic projected contraction does not support the Jastrow factor (use PROJ_FAST=1)")
    N, Ns = size(σs); M = length(r.b); G = length(perms)
    ggroups = [relabel(groups, p, tsign(k)) for (k, p) in enumerate(perms)]
    nt = Threads.nthreads()
    S1 = [zeros(ComplexF64, N) for _ in 1:nt]; S2r = [zeros(N) for _ in 1:nt]; S2i = [zeros(N) for _ in 1:nt]
    bufs = [zeros(T, M) for _ in 1:nt]; taus = [zeros(T, M) for _ in 1:nt]
    accg = [zeros(ComplexF64, N) for _ in 1:nt]; acc = [zeros(ComplexF64, N) for _ in 1:nt]
    Threads.@threads :static for s in 1:Ns
        tid = Threads.threadid()
        st = pstate(r, perms, σs[:, s]); w = pweights(st)
        a = acc[tid]; fill!(a, 0)
        all(isfinite, w) || error("non-finite projected-state weights; the RBM is numerically unstable and must be retrained")
        for (k, p) in enumerate(perms)
            ag = accg[tid]; fill!(ag, 0)
            channel === :xx ? corr_all_j!(ag, r, tab, st.gσ[k], st.θ[k], ggroups[k], bufs[tid], taus[tid]) :
                              corr_all_j_zz!(ag, r, st.gσ[k], st.θ[k], ggroups[k], bufs[tid])
            zs = channel === :zz ? tsign(k) : 1.0                    # flipped term: Z_j → −Z_j
            for j in 1:N
                a[j] += zs * w[k] * ag[p[j]]
            end
        end
        all(isfinite, a) || error("non-finite projected correlation estimator; the RBM is numerically unstable and must be retrained")
        S1[tid] .+= a; S2r[tid] .+= real.(a) .^ 2; S2i[tid] .+= imag.(a) .^ 2
    end
    μ = sum(S1) ./ Ns
    return μ, sqrt.(max.(sum(S2r) ./ Ns .- real.(μ) .^ 2, 0.0)), sqrt.(max.(sum(S2i) ./ Ns .- imag.(μ) .^ 2, 0.0))
end

# ==========================================
# Generic point group from site positions (kagome, triangular, honeycomb, square, ...)
# ==========================================
"""
    lattice_point_group(l; center = l.pos[1]) -> Vector{Vector{Int}}

All rotations (multiples of 60° and 90°) and reflections about `center` (default: site 1) that map the
periodic cluster onto itself with its bonds and their couplings preserved, as site permutations perm[g][q] = g(q). Positions are
compared modulo the cluster's periodic translation vectors Lx·a1, Ly·a2. Works for any lattice of lattices.jl.
"""
function lattice_point_group(l; center = l.pos[1], tol = 1e-6, taus = ((0.0, 0.0),))
    A1 = l.Lcell[1] .* l.a1; A2 = l.Lcell[2] .* l.a2
    det = A1[1] * A2[2] - A1[2] * A2[1]
    function wrap(p)                                   # fractional coordinates in [0,1) of the periodic cluster
        f1 = (p[1] * A2[2] - p[2] * A2[1]) / det; f2 = (A1[1] * p[2] - A1[2] * p[1]) / det
        return (mod(round(f1, digits = 6), 1.0), mod(round(f2, digits = 6), 1.0))
    end
    key(p) = (round.(wrap(p), digits = 4) .% 1.0)
    site = Dict(key(l.pos[q] .- center) => q for q in 1:l.N)
    bondJ = Dict(zip(l.bonds, l.J))                    # a symmetry must map every bond onto a bond with the same coupling
    perms = Vector{Vector{Int}}()
    for θ in (0:5) .* (π / 3) ∪ (0:3) .* (π / 2), refl in (false, true), τ in taus
        c, s = cos(θ), sin(θ)
        op(p) = (x = refl ? (p[1], -p[2]) : p; (c * x[1] - s * x[2] + τ[1], s * x[1] + c * x[2] + τ[2]))
        perm = Int[]
        ok = true
        for q in 1:l.N
            k = key(op(l.pos[q] .- center))
            haskey(site, k) || (ok = false; break)
            push!(perm, site[k])
        end
        ok && sort(perm) == 1:l.N || continue
        all(abs(get(bondJ, minmax(perm[a], perm[b]), NaN) - Jb) < 1e-12 for ((a, b), Jb) in bondJ) || continue
        perm in perms || push!(perms, perm)
    end
    return perms
end

"Canonical representative of g modulo cell translations: t∘g with the smallest (t∘g)(1) over the translations t."
canonical_coset(l, g) = (k = argmin([t[g[1]] for t in l.trans]); [l.trans[k][g[q]] for q in eachindex(g)])
"True if the coset representatives G are closed under composition modulo cell translations."
closed_group(l, G) = (S = Set(G); all(canonical_coset(l, [a[b[q]] for q in eachindex(b)]) in S for a in G, b in G))
"""
Point group of the 16-site tilted bilayer (tbilayer16): the C4v of one tilted8 layer (positions distinct there), applied to both
layers (basis b of layer 1 ↔ basis b + 2 of layer 2, same cell).
"""
function tbilayer_point_group(l)
    t = tilted8_square(); G1 = lattice_point_group(t); m1 = t.m
    lay(q) = l.basis[q] <= 2 ? 0 : 2                                   # basis offset of the layer
    sq(q) = (c = l.cell[q]; ((c[2] - 1) * t.Lcell[1] + (c[1] - 1)) * m1 + l.basis[q] - lay(q))   # site in the single layer
    back = Dict((t.cell[r], t.basis[r]) => r for r in 1:t.N)
    full = Dict((l.cell[q], l.basis[q]) => q for q in 1:l.N)
    return [[(r = g[sq(q)]; full[(t.cell[r], t.basis[r] + lay(q))]) for q in 1:l.N] for g in G1]
end

"Largest point group over candidate centers u·a1 + v·a2 (u, v on a 1/6 grid of the unit cell, then 1/12) relative to site 1."
function best_point_group(l)
    startswith(lowercase(l.name), "tbilayer") && return tbilayer_point_group(l)
    startswith(lowercase(l.name),"bilayer") && l.Lcell[1]==l.Lcell[2] && return bilayer_square_point_group(l)
    best = lattice_point_group(l)
    for u in 0:5, v in 0:5
        c = l.pos[1] .+ (u / 6) .* l.a1 .+ (v / 6) .* l.a2
        g = lattice_point_group(l; center = c)
        length(g) > length(best) && (best = g)
    end
    for u in 0:11, v in 0:11                 # then the remaining 1/12 points (Shastry–Sutherland: C4 at the empty plaquette,
        (iseven(u) && iseven(v)) && continue # a quarter of the 2×2 cell); taken only if strictly larger, so lattices whose
        c = l.pos[1] .+ (u / 12) .* l.a1 .+ (v / 12) .* l.a2      # group the 1/6 grid already finds are unchanged
        g = lattice_point_group(l; center = c)
        length(g) > length(best) && (best = g)
    end
    # nonsymmorphic operations (glides / screws: a point operation followed by half a cell translation, e.g. the
    # Shastry–Sutherland p4g glides). They close only up to cell translations, under which the translation-symmetric
    # RBM is invariant, so each is stored as its canonical coset representative (the cell translation t minimising
    # (t∘g)(1)); the set is used only if it is closed under composition and strictly larger.
    get(ENV, "PG_GLIDES", "1") == "0" && return best   # PG_GLIDES=0: point operations only (states trained before 2026-11-10)
    taus = Tuple((u / 2) .* l.a1 .+ (v / 2) .* l.a2 for u in 0:1 for v in 0:1)
    for u in 0:11, v in 0:11
        c = l.pos[1] .+ (u / 12) .* l.a1 .+ (v / 12) .* l.a2
        g = unique(canonical_coset.(Ref(l), lattice_point_group(l; center = c, taus = taus)))
        length(g) > length(best) && closed_group(l, g) && (best = g)
    end
    return best
end

# ==========================================
# One-dimensional irreps of the cluster point group (for large clusters where ED cannot give the characters)
# ==========================================
"""
    one_d_irreps(perms) -> Vector{Vector{Float64}}

All homomorphisms χ: G → {±1} (the one-dimensional irreps with real characters), found by brute force over sign
assignments to the group elements and checking χ(g∘h) = χ(g)χ(h) on the site permutations. |G| ≤ 12 here.
The first entry is always the trivial irrep A1 (all +1).
"""
function one_d_irreps(perms; l = nothing)
    G = length(perms); idx = Dict(p => k for (k, p) in enumerate(perms))
    cmp(x) = haskey(idx, x) ? idx[x] : (l === nothing ? error("one_d_irreps: composition not in the set; pass l for a coset (glide) group") :
                                         idx[canonical_coset(l, x)])
    comp = [cmp([perms[a][q] for q in perms[b]]) for a in 1:G, b in 1:G]      # (g_a ∘ g_b)(q) = g_a(g_b(q)), modulo cell translations
    out = Vector{Vector{Float64}}()
    for mask in 0:(1 << G) - 1
        χ = [((mask >> (k - 1)) & 1) == 1 ? -1.0 : 1.0 for k in 1:G]
        all(χ[comp[a, b]] == χ[a] * χ[b] for a in 1:G, b in 1:G) && push!(out, χ)
    end
    return sort(out; by = χ -> count(<(0), χ))
end

# ==========================================
# Fast projected contraction (PROJ_FAST=1 in pp_nqs_fused.jl, the default)
#   1. symmetry-distinct sites only: C_j(t) is computed for one representative j per orbit of the point-group
#      operations that fix the source site c; the estimator at j is the same per sample as estimate_corr_projected's
#      (Σ_g w_g K_g[g(j)], K_g = kernel on g·σ with the relabelled groups), the other sites of an orbit get the
#      representative's value (the D4/C4v symmetrisation downstream averages them anyway).
#   2. no transcendental functions per hidden unit: with ρ_h = e^{θ_h}/(e^{θ_h}+e^{−θ_h}) and the tables e^{∓2W},
#      cosh(θ_h + d_h)/cosh θ_h = ρ_h e^{d_h} + (1 − ρ_h) e^{−d_h} and tanh(θ_h + d_h) = (ρ_h e^{d_h} − (1 − ρ_h) e^{−d_h}) / (same),
#      d_h = −2 Σ_{q∈F} W_hq σ_q (the same identity as the training kernels above).
# ==========================================
"Orbit representatives of the sites under the point-group operations fixing site c, and rep[j] for every site."
function site_orbits(perms, c, N)
    stab = [p for p in perms if p[c] == c]
    rep = [minimum(p[j] for p in stab) for j in 1:N]
    return sort(unique(rep)), rep, length(stab)
end

@inline function group_amp(grp, σ)
    A = 0.0 + 0im; zs = grp.zsites; zo = grp.zoff
    @inbounds for k in eachindex(grp.ct)
        p = 1.0
        for e in zo[k]:zo[k+1]-1
            p *= σ[zs[e]]
        end
        A += grp.ct[k] * p
    end
    return A
end

"log Π_h cosh(θ_h + d_h)/cosh θ_h for the flips F of σ (fast path); fills τ_h = tanh(θ_h + d_h) if want_τ."
@inline function flip_logratio!(τ, ρ, ptab::PTab{T}, σ, F, want_τ::Bool) where {T}
    M = length(ρ); lr = zero(ComplexF64); h0 = 1
    @inbounds while h0 <= M
        p = one(T)
        for h in h0:min(h0 + 63, M)
            ed = one(T); edi = one(T)
            for q in F
                if σ[q] > 0
                    ed *= ptab.em[h, q]; edi *= ptab.ep[h, q]
                else
                    ed *= ptab.ep[h, q]; edi *= ptab.em[h, q]
                end
            end
            a = ρ[h] * ed; b = (1 - ρ[h]) * edi; den = a + b
            want_τ && (τ[h] = (a - b) / den)
            p *= den
        end
        lr += log(complex(p)); h0 += 64
    end
    return lr
end

"XX channel at the target sites js (any order): out[k] += ⟨σ|W X_{js[k]}|ψ⟩/ψ(σ) (plain RBM at σ with ρ = ρ(θ))."
function corr_sites_xx!(out, r::RBM{T}, tab::FlipTables{T}, ptab::PTab{T}, σ, θ, ρ, groups, js, τ, θF; ppc = nothing) where {T}
    jfl = Int[]
    # ppc = (pp, ps, Q, Pm, fl): RBM × pair product, the term of flip set F ⊕ j is multiplied by det F′/det F (pp_ratio_flip)
    M = length(ρ); Ch = tab.Ch; Sh = tab.Sh
    @inbounds for grp in groups
        F = grp.flips
        m = 0.0
        for q in F
            m += σ[q]
        end
        abs(m) == 1 || continue
        anyok = false                                 # skip the M-loop if no target site completes S^z = 0
        for j in js
            jinF = false
            for q in F
                q == j && (jinF = true; break)
            end
            (jinF ? σ[j] == m : σ[j] == -m) && (anyok = true; break)
        end
        anyok || continue
        A = group_amp(grp, σ); A == 0 && continue
        Δa = zero(T); sgnF = 1.0
        for q in F
            Δa -= 2 * r.a[q] * σ[q]; r.A[q] && (sgnF = -sgnF)
        end
        baseF = Δa + flip_logratio!(τ, ρ, ptab, σ, F, true)
        θFset = false
        for (k, j) in enumerate(js)
            jinF = false
            for q in F
                q == j && (jinF = true; break)
            end
            sj = σ[j]
            if jinF
                sj == m || continue
                s = -sj
            else
                sj == -m || continue
                s = sj
            end
            P = one(T)
            @simd for h in 1:M
                P *= Ch[h, j] - s * τ[h] * Sh[h, j]
            end
            if !(isfinite(P) && P != 0)               # under/overflow guard: exact log-cosh path (rare)
                if !θFset
                    θF .= θ
                    for q in F
                        @views θF .-= 2 .* r.W[:, q] .* σ[q]
                    end
                    θFset = true
                end
                lc = zero(T)
                for h in 1:M
                    lc += lncosh(θF[h] - 2 * r.W[h, j] * s) - lncosh(θF[h])
                end
                P = exp(lc)
            end
            sg = r.A[j] ? -sgnF : sgnF
            if ppc === nothing && JASF[] === nothing
                out[k] += A * (sg * exp(baseF - 2 * r.a[j] * s) * P)
            else
                fl = jfl; empty!(fl); for q in F; q == j || push!(fl, q); end; jinF || push!(fl, j)
                t = A * (sg * exp(baseF - 2 * r.a[j] * s) * P)
                ppc === nothing || (t *= pp_ratio_flip(ppc.pp, ppc.ps, ppc.Q, ppc.Pm, σ, fl, ppc.ws))
                JASF[] === nothing || (t *= exp(jas_flip(JASF[], σ, fl)))       # Jastrow (symmetric: g-frame is fine)
                out[k] += t
            end
        end
    end
    return out
end

"ZZ channel at the target sites js: out[k] += ⟨σ|W Z_{js[k]}|ψ⟩/ψ(σ)."
function corr_sites_zz!(out, r::RBM{T}, ptab::PTab{T}, σ, ρ, groups, js, τ; ppc = nothing) where {T}
    @inbounds for grp in groups
        F = grp.flips
        m = 0.0
        for q in F
            m += σ[q]
        end
        m != 0 && continue
        A = group_amp(grp, σ); A == 0 && continue
        if isempty(F)
            ρF = one(ComplexF64)
        else
            Δa = zero(T); sg = 1.0
            for q in F
                Δa -= 2 * r.a[q] * σ[q]; r.A[q] && (sg = -sg)
            end
            ρF = sg * exp(Δa + flip_logratio!(τ, ρ, ptab, σ, F, false))
            ppc === nothing || (ρF *= pp_ratio_flip(ppc.pp, ppc.ps, ppc.Q, ppc.Pm, σ, F, ppc.ws))
            JASF[] === nothing || (ρF *= exp(jas_flip(JASF[], σ, F)))
        end
        Aρ = A * ρF
        for (k, j) in enumerate(js)
            inF = false
            for q in F
                q == j && (inF = true; break)
            end
            out[k] += Aρ * (inF ? -σ[j] : σ[j])
        end
    end
    return out
end

"""
    estimate_corr_projected_fast(r, perms, σs, groups; tab, channel, c) -> (μ, sd_re, sd_im) for all N sites

Same estimator as estimate_corr_projected at the orbit representatives (sites fixed-c point-group orbits), copied to
the other sites of each orbit. Cost per sample and group: |G| × (M·|F| table products + |reps|·M), against
|G| × (2M log-cosh/tanh + N·M) for the generic path.
"""
function estimate_corr_projected_fast(r::RBM{T}, perms, σs::AbstractMatrix, groups; tab = FlipTables(r), channel::Symbol = :xx,
                                      c::Int = 1, weights = nothing) where {T}
    # weights: optional per-configuration weights (exact tests: all S^z = 0 configurations with |ψ|²); default = plain mean
    # RBM × pair product: every flip-group term is multiplied by det F′/det F (pp_ratio_flip, validated against pp_ratio_general)
    channel in (:xx, :zz) || error("fast projected contraction: channel must be :xx or :zz")
    N, Ns = size(σs); M = length(r.b); G = length(perms)
    reps, rep, nstab = site_orbits(perms, c, N); R = length(reps)
    ptab = ptables(r)
    ggroups = [relabel(groups, p, tsign(k)) for (k, p) in enumerate(perms)]
    gjs = [[p[j] for j in reps] for p in perms]                   # target sites of the g-term: g(rep)
    nt = Threads.nthreads()
    S1 = [zeros(ComplexF64, R) for _ in 1:nt]; S2r = [zeros(R) for _ in 1:nt]; S2i = [zeros(R) for _ in 1:nt]
    taus = [zeros(T, M) for _ in 1:nt]; θFs = [zeros(T, M) for _ in 1:nt]; ρs = [zeros(T, M) for _ in 1:nt]
    accg = [zeros(ComplexF64, R) for _ in 1:nt]; acc = [zeros(ComplexF64, R) for _ in 1:nt]
    fls = [Int[] for _ in 1:nt]; pws = [PPWork(N) for _ in 1:nt]                 # pair-product workspaces
    Threads.@threads :static for s in 1:Ns
        tid = Threads.threadid()
        st = pstate(r, perms, σs[:, s]); w = pweights(st)
        all(isfinite, w) || error("non-finite projected-state weights; the RBM is numerically unstable and must be retrained")
        a = acc[tid]; fill!(a, 0)
        for k in 1:G
            ag = accg[tid]; fill!(ag, 0); ρ = ρs[tid]; ρ .= ρof.(st.θ[k])
            ppc = nothing
            if PPF[] !== nothing
                w[k] == 0 && continue                                     # this g-term has no pair-product amplitude
                Q, Pm, _ = pp_tables(PPF[], st.pp[k]); ppc = (pp = PPF[], ps = st.pp[k], Q = Q, Pm = Pm, fl = fls[tid], ws = pws[tid])
            end
            channel === :xx ? corr_sites_xx!(ag, r, tab, ptab, st.gσ[k], st.θ[k], ρ, ggroups[k], gjs[k], taus[tid], θFs[tid]; ppc = ppc) :
                              corr_sites_zz!(ag, r, ptab, st.gσ[k], ρ, ggroups[k], gjs[k], taus[tid]; ppc = ppc)
            a .+= ((channel === :zz ? tsign(k) : 1.0) * w[k]) .* ag            # flipped term: Z_j → −Z_j
        end
        all(isfinite, a) || error("non-finite projected correlation estimator; the RBM is numerically unstable and must be retrained")
        ws = weights === nothing ? 1.0 : weights[s]
        S1[tid] .+= ws .* a; S2r[tid] .+= ws .* real.(a) .^ 2; S2i[tid] .+= ws .* imag.(a) .^ 2
    end
    Wn = weights === nothing ? Ns : sum(weights)
    μr = sum(S1) ./ Wn
    sdr = sqrt.(max.(sum(S2r) ./ Wn .- real.(μr) .^ 2, 0.0)); sdi = sqrt.(max.(sum(S2i) ./ Wn .- imag.(μr) .^ 2, 0.0))
    idx = [searchsortedfirst(reps, rep[j]) for j in 1:N]
    return μr[idx], sdr[idx], sdi[idx]
end
