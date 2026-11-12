#=
vb_pp_qmc.jl -- valence-bond projector QMC (Sandvik, PRL 95, 207203 (2005)) for sign-free Heisenberg models on bipartite
lattices, and the contraction of Pauli-propagated operators with its ground state ("PP-QMC").

Ground state.  H = −Σ_b J_b P_b + const, P_b = 1/4 − S_i·S_j the singlet projector on bond b = (i ∈ A, j ∈ B).
|ψ₀⟩ ∝ (Σ_b J_b P_b)^m |V₀⟩ for a reference A–B valence-bond covering V₀. A configuration is a list of 2m bonds: the first
m act on V₀ to give V_R, the last m give V_L. P_b on a covering: factor 1 if (i, j) is already a bond, else (i,k)(l,j) →
(i,j)(l,k) with factor 1/2 (A→B orientation: all amplitudes and overlaps positive, no sign problem). Weight
w = Π J_b · Π factors · ⟨V_L|V_R⟩, ⟨V_L|V_R⟩ = 2^{N_loops − N/2} (transition-graph loops). Update: replace one bond,
proposal ∝ J_b, Metropolis on Π factors · 2^{N_loops}.

Pauli strings.  For Q = ⊗ σ^{a_u}, ⟨ψ₀|Q|ψ₀⟩ = ⟨ ⟨V_L|Q|V_R⟩/⟨V_L|V_R⟩ ⟩ over configurations, and the ratio factorises over the
loops. On a loop take the Néel configuration s₀ (↑ on A, ↓ on B; antiparallel on every bond). Q flips the sites with X/Y
(x_u = 1). The configurations s in V_R with s⊕x in V_L are s = s₀ ⊕ t ⊕ c (c = 0, 1), where t is constant along R-bonds and
toggles across an L-bond (u, v) iff x_u ⊕ x_v = 1; the loop needs an even number of flips (else the ratio is 0). Then
    ratio = Π_{R-bonds} (−1)^{t_A} · Π_{L-bonds} (−1)^{t_A ⊕ x_A} · [ph(s₀⊕t) + ph(s₀⊕t⊕1)] / 2,
ph(s) = Π_u ⟨phase of σ^{a_u} on s_u⟩ (Z: ±1, Y: σʸ|↑⟩ = i|↓⟩, σʸ|↓⟩ = −i|↑⟩, X: 1); A is the A-site of each bond.
Loops not touched by Q contribute 1. With V_L = V_R = dimer product this reduces to dimer_pp_exact.jl.

Contraction.  C_j(t) = Σ_P c_P ⟨ψ₀| P σ^μ_j |ψ₀⟩ for all j at once: per configuration the loops touched by P are walked once;
μ = z needs every touched loop even and j in one of them; μ = x needs exactly one odd loop and j in it.
=#
using Random, Printf

# ------------------------------------------------------------------ valence-bond coverings
"An A–B perfect matching of the bond graph (augmenting paths), as a partner array."
function vb_reference(l)
    N = l.N; nb = [Int[] for _ in 1:N]
    for (i, j) in l.bonds; push!(nb[i], j); push!(nb[j], i); end
    all(l.A[i] != l.A[j] for (i, j) in l.bonds) || error("vb_reference: lattice is not bipartite (A–B bonds only)")
    match = zeros(Int, N)
    function aug(u, seen)
        for v in nb[u]
            seen[v] && continue; seen[v] = true
            if match[v] == 0 || aug(match[v], seen); match[v] = u; match[u] = v; return true; end
        end
        false
    end
    for u in 1:N
        (l.A[u] && match[u] == 0) || continue
        aug(u, falses(N)) || error("vb_reference: no perfect A–B matching")
    end
    match
end
"Apply P_(i,j) to the covering p in place; returns the factor (1 or 1/2)."
@inline function apply_proj!(p, i, j)
    p[i] == j && return 1.0
    k = p[i]; l_ = p[j]
    p[i] = j; p[j] = i; p[k] = l_; p[l_] = k
    0.5
end
"Number of transition-graph loops of (pL, pR)."
function nloops(pL, pR, seen)
    fill!(seen, false); n = 0
    for u in eachindex(pL)
        seen[u] && continue; n += 1; v = u
        while true
            seen[v] = true; w = pR[v]; seen[w] = true; v = pL[w]; v == u && break
        end
    end
    n
end

mutable struct VBSampler
    l; m::Int; ops::Vector{Int}; p0::Vector{Int}; pR::Vector{Int}; pL::Vector{Int}
    logf::Float64; nl::Int; cumJ::Vector{Float64}; rng::Xoshiro; seen::BitVector
end
function VBSampler(l; m = 10 * l.N, seed = 1)
    rng = Xoshiro(seed); cumJ = cumsum(l.J) ./ sum(l.J)
    ops = [searchsortedfirst(cumJ, rand(rng)) for _ in 1:2m]
    s = VBSampler(l, m, ops, vb_reference(l), zeros(Int, l.N), zeros(Int, l.N), 0.0, 0, cumJ, rng, falses(l.N))
    rebuild!(s); s
end
"Recompute V_R, V_L, the log of the operator factors and the loop count from the operator list."
function rebuild!(s::VBSampler)
    copyto!(s.pR, s.p0); copyto!(s.pL, s.p0); lf = 0.0
    for k in 1:s.m;        (i, j) = s.l.bonds[s.ops[k]]; lf += log(apply_proj!(s.pR, i, j)); end
    for k in s.m+1:2s.m;   (i, j) = s.l.bonds[s.ops[k]]; lf += log(apply_proj!(s.pL, i, j)); end
    s.logf = lf; s.nl = nloops(s.pL, s.pR, s.seen); s
end
"One sweep = 2m single-operator replacements (Metropolis; proposal ∝ J_b)."
function sweep!(s::VBSampler)
    acc = 0
    for _ in 1:2s.m
        k = rand(s.rng, 1:2s.m); old = s.ops[k]; new = searchsortedfirst(s.cumJ, rand(s.rng))
        new == old && continue
        lf0, nl0 = s.logf, s.nl; s.ops[k] = new; rebuild!(s)
        if log(rand(s.rng)) < (s.logf - lf0) + (s.nl - nl0) * log(2.0)
            acc += 1
        else
            s.ops[k] = old; rebuild!(s)
        end
    end
    acc / (2s.m)
end
"Equilibrate, then keep `n` configurations (pL, pR), `every` sweeps apart."
function vb_samples(l; m = 10 * l.N, n = 500, therm = 200, every = 2, seed = 1)
    s = VBSampler(l; m = m, seed = seed)
    for _ in 1:therm; sweep!(s); end
    out = Tuple{Vector{Int},Vector{Int}}[]
    for _ in 1:n
        for _ in 1:every; sweep!(s); end
        push!(out, (copy(s.pL), copy(s.pR)))
    end
    out
end

# ------------------------------------------------------------------ Pauli strings on a loop
@inline site_code(x::Unsigned, z::Unsigned, u::Int) = (xb = isodd(x >> (u - 1)); zb = isodd(z >> (u - 1)); xb ? (zb ? 2 : 1) : (zb ? 3 : 0))
"σ^p σ^q = phase · σ^r (single site); codes 0 I, 1 X, 2 Y, 3 Z."
@inline function pmul(p::Int, q::Int)
    p == 0 && return (1.0 + 0im, q); q == 0 && return (1.0 + 0im, p); p == q && return (1.0 + 0im, 0)
    r = 6 - p - q; cyc = (p == 1 && q == 2) || (p == 2 && q == 3) || (p == 3 && q == 1)
    return (cyc ? 1.0im : -1.0im, r)
end
@inline function sphase(code::Int, up::Bool)
    code == 3 && return up ? 1.0 + 0im : -1.0 + 0im
    code == 2 && return up ? 0.0 + 1im : 0.0 - 1im
    1.0 + 0im
end
"""
Walk the loop through `u0` (sites in order, first step along R) and return (ratio, odd), where `code(u)` gives the Pauli
code at site u. `odd` = the loop has an odd number of X/Y sites (ratio 0 then).
"""
function loop_ratio(pL, pR, A, u0, code)
    t = false; signR = false; signL = false; ph0 = 1.0 + 0im; ph1 = 1.0 + 0im; v = u0; nflip = 0
    while true
        # site v (reached along an L-bond, or the start): R-bond (v, w)
        cv = code(v); xv = cv == 1 || cv == 2
        w = pR[v]; cw = code(w); xw = cw == 1 || cw == 2
        nflip += xv + xw
        # R-bond: t constant; A-site is whichever of v, w is in A
        signR ⊻= t
        for (u, cu) in ((v, cv), (w, cw))
            cu == 0 && continue
            up0 = A[u] ⊻ t                                  # s₀ ⊕ t at u (true = ↑)
            ph0 *= sphase(cu, up0); ph1 *= sphase(cu, !up0)
        end
        # L-bond (w, v2): t toggles iff x_w ⊕ x_{v2} = 1
        v2 = pL[w]; c2 = code(v2); x2 = c2 == 1 || c2 == 2
        tA = A[w] ? t : (t ⊻ (xw ⊻ x2)); xA = A[w] ? xw : x2
        signL ⊻= (tA ⊻ xA)
        t ⊻= (xw ⊻ x2)
        v = v2
        v == u0 && break
    end
    isodd(nflip) && return (0.0 + 0im, true)
    ((signR ⊻ signL) ? -1.0 : 1.0) * (ph0 + ph1) / 2, false
end

"""
    contract_vb!(C, W, samples, l, μ)
C_j += (1/n_samples) Σ_samples Σ_P c_P ⟨V_L| P σ^μ_j |V_R⟩/⟨V_L|V_R⟩ for all j (μ = 1 X, 3 Z). W: SparsePauliVector-like
(fields n, x, z, c). Threaded over strings.
"""
function contract_vb!(C, W, samples, l, μ)
    N = l.N; A = l.A; nt = Threads.nthreads(); Cs = [zeros(ComplexF64, N) for _ in 1:nt]
    Threads.@threads for tid in 1:nt
        Ct = Cs[tid]; lid = zeros(Int, N); codes = zeros(Int, N); loopsites = Vector{Vector{Int}}(); ratios = ComplexF64[]; odds = Bool[]
        for (pL, pR) in samples, e in tid:nt:W.n
            x = W.x[e]; z = W.z[e]; cP = W.c[e]
            fill!(lid, 0); empty!(loopsites); empty!(ratios); empty!(odds)
            for u in 1:N; codes[u] = site_code(x, z, u); end
            cf = u -> codes[u]
            for u in 1:N
                (codes[u] == 0 || lid[u] != 0) && continue
                push!(loopsites, Int[]); id = length(loopsites); v = u
                while true
                    lid[v] = id; push!(loopsites[id], v); w = pR[v]; lid[w] = id; push!(loopsites[id], w); v = pL[w]; v == u && break
                end
                r, odd = loop_ratio(pL, pR, A, u, cf); push!(ratios, r); push!(odds, odd)
            end
            nodd = count(odds)
            if μ == 3
                nodd == 0 || continue
                for (id, sites) in enumerate(loopsites)
                    rest = prod(ratios[k] for k in eachindex(ratios) if k != id; init = 1.0 + 0im)
                    rest == 0 && continue
                    for j in sites
                        old = codes[j]; ph, codes[j] = pmul(old, 3)
                        r, _ = loop_ratio(pL, pR, A, j, cf); codes[j] = old
                        Ct[j] += cP * ph * rest * r
                    end
                end
            else
                nodd == 1 || continue
                id = findfirst(odds); rest = prod(ratios[k] for k in eachindex(ratios) if k != id; init = 1.0 + 0im)
                rest == 0 && continue
                for j in loopsites[id]
                    old = codes[j]; ph, codes[j] = pmul(old, μ)
                    r, _ = loop_ratio(pL, pR, A, j, cf); codes[j] = old
                    Ct[j] += cP * ph * rest * r
                end
            end
        end
    end
    for Ct in Cs; C .+= Ct ./ length(samples); end
    C
end

# ------------------------------------------------------------------ x-channel through the z-kernel
"""
    relabel_xzy(x, z) -> (x′, z′)
Cyclic relabelling X→Z, Z→Y, Y→X of every site of a Pauli string (bits: X = (1,0), Y = (1,1), Z = (0,1)). It is a global
spin rotation U (Uσˣ U† = σᶻ, Uσᶻ U† = σʸ, Uσʸ U† = σˣ), so for an SU(2)-singlet state ⟨P σˣ_j⟩ = ⟨P′ σᶻ_j⟩ with P′ the
relabelled string (same coefficient: products of Hermitian Paulis keep their order and phases under a unitary).
"""
@inline function relabel_xzy(x::T, z::T) where {T<:Unsigned}
    onlyx = x & ~z; onlyz = z & ~x; both = x & z
    # X→Z: (1,0)→(0,1);  Z→Y: (0,1)→(1,1);  Y→X: (1,1)→(1,0)
    x2 = onlyz | both; z2 = onlyx | onlyz
    return x2, z2
end
"Contract the x-channel operator W with the z-kernel after relabelling (exact for a singlet ground state)."
function contract_vb_x_via_z!(C, W, samples, l)
    Wr = (n = W.n, x = similar(W.x, W.n), z = similar(W.z, W.n), c = W.c)
    for e in 1:W.n; Wr.x[e], Wr.z[e] = relabel_xzy(W.x[e], W.z[e]); end
    contract_vb!(C, Wr, samples, l, 3)
end

# ------------------------------------------------------------------ loop-update sampler (Sandvik & Evertz, PRB 82, 024407 (2010))
#=
Same distribution as VBSampler (projector strings P_{b_1..b_2m} between ⟨V₀| and |V₀⟩, weight Π J · Π factors · ⟨V_L|V_R⟩),
sampled in the S^z basis: spins at τ = 0 consistent with V₀ (antiparallel on its bonds); each operator is diagonal or
off-diagonal (P_b has equal matrix elements 1/2 on antiparallel pairs, Marshall sign absorbed by the A–B orientation).
Diagonal update: going up in τ, every diagonal operator is moved to a new bond b′ (∝ J_b′) if the spins on b′ are
antiparallel there. Loop update: legs of a vertex are joined below–below and above–above; legs along a site's world
line are joined to the next/previous leg; the boundaries join the two sites of each V₀ bond. Every loop is flipped with
probability 1/2. Cost per sweep O(m + N). The (V_L, V_R) pair for the estimators is rebuilt from the bond list.
=#
mutable struct VBLoopSampler
    l; m::Int; bond::Vector{Int}; offd::BitVector; s0::Vector{Int8}; p0::Vector{Int}; cumJ::Vector{Float64}; rng::Xoshiro
end
function VBLoopSampler(l; m = 10 * l.N, seed = 1)
    rng = Xoshiro(seed); cumJ = cumsum(l.J) ./ sum(l.J); p0 = vb_reference(l)
    s0 = Int8[l.A[i] ? 1 : -1 for i in 1:l.N]                    # Néel: antiparallel on every A–B bond
    bond = [findfirst(k -> l.bonds[k] == minmax(i, p0[i]), eachindex(l.bonds)) for i in 1:l.N if l.A[i]]
    # start with diagonal operators on the reference bonds (always antiparallel), cycled
    b = [bond[mod1(k, length(bond))] for k in 1:2m]
    VBLoopSampler(l, m, b, falses(2m), s0, p0, cumJ, rng)
end
function diag_update!(s::VBLoopSampler)
    sp = copy(s.s0); bonds = s.l.bonds
    @inbounds for p in eachindex(s.bond)
        (i, j) = bonds[s.bond[p]]
        if s.offd[p]
            sp[i] = -sp[i]; sp[j] = -sp[j]
        else
            nb = searchsortedfirst(s.cumJ, rand(s.rng)); (a, c) = bonds[nb]
            sp[a] != sp[c] && (s.bond[p] = nb)
        end
    end
end
function loop_update!(s::VBLoopSampler)
    N = s.l.N; M = 2s.m; bonds = s.l.bonds
    # legs: vertex p has legs 4(p-1)+1..4 = (i below, j below, i above, j above); boundary legs: bottom 4M+u, top 4M+N+u
    nl = 4M + 2N; link = zeros(Int, nl); last = [4M + u for u in 1:N]     # previous leg on each site's world line
    @inbounds for p in 1:M
        (i, j) = bonds[s.bond[p]]; b = 4(p - 1)
        link[b + 1] = last[i]; link[last[i]] = b + 1
        link[b + 2] = last[j]; link[last[j]] = b + 2
        last[i] = b + 3; last[j] = b + 4
    end
    @inbounds for u in 1:N; link[4M + N + u] = last[u]; link[last[u]] = 4M + N + u; end
    # partner leg inside a vertex / across a boundary bond
    @inline partner(q) = q <= 4M ? (r = (q - 1) % 4; q + (r == 0 ? 1 : r == 1 ? -1 : r == 2 ? 1 : -1)) :
                                   (q <= 4M + N ? 4M + s.p0[q - 4M] : 4M + N + s.p0[q - 4M - N])
    visited = falses(nl); flipleg = falses(nl)
    @inbounds for q0 in 1:nl
        visited[q0] && continue
        fl = rand(s.rng, Bool); q = q0
        while true
            visited[q] = true; flipleg[q] = fl; q2 = partner(q); visited[q2] = true; flipleg[q2] = fl
            q = link[q2]; q == q0 && break
        end
    end
    @inbounds for p in 1:M
        b = 4(p - 1); fb = flipleg[b + 1]; fa = flipleg[b + 3]     # both below legs share a loop, both above legs too
        fb != fa && (s.offd[p] = !s.offd[p])
    end
    @inbounds for u in 1:N; flipleg[4M + u] && (s.s0[u] = -s.s0[u]); end
end
sweep!(s::VBLoopSampler) = (diag_update!(s); loop_update!(s); nothing)
"(V_L, V_R) coverings: V_R = P_{b_m} ⋯ P_{b_1} |V₀⟩, V_L = P_{b_{m+1}} ⋯ P_{b_{2m}} |V₀⟩."
function coverings(s::VBLoopSampler)
    pR = copy(s.p0); pL = copy(s.p0)
    for k in 1:s.m;            (i, j) = s.l.bonds[s.bond[k]]; apply_proj!(pR, i, j); end
    for k in 2s.m:-1:s.m+1;    (i, j) = s.l.bonds[s.bond[k]]; apply_proj!(pL, i, j); end
    pL, pR
end
function vb_samples_loop(l; m = 10 * l.N, n = 500, therm = 500, every = 1, seed = 1)
    s = VBLoopSampler(l; m = m, seed = seed)
    for _ in 1:therm; sweep!(s); end
    out = Tuple{Vector{Int},Vector{Int}}[]
    for _ in 1:n
        for _ in 1:every; sweep!(s); end
        push!(out, coverings(s))
    end
    out
end

# ------------------------------------------------------------------ bit-parallel z-kernel (closed form)
#=
For one configuration (V_L, V_R) and a Pauli string P = (x, z) (Y = x∧z), in the S^z basis with Néel s₀ (↓ on B):
    ⟨V_L| P σᶻ_j |V_R⟩ / ⟨V_L|V_R⟩ = (−1)^{|x∧A|} · i^{|x∧z|} · (−1)^{z·s_x} · (−1)^{s_x[j]}
if x is even on every loop and z ⊕ e_j is even on every loop (i.e. z is odd on exactly one loop ℓ*, and j ∈ ℓ*); else 0.
Here s_x = s₀ ⊕ t_x, with t_x constant along R-bonds and toggling across an L-bond (u, v) iff x_u ⊕ x_v = 1 (t = 0 at the
loop's first site). (−1)^{|x∧A|} = sign_L(s⊕x)·sign_R(s); the sum over the 2^{N_loops} loop flips gives the parity rules.
t_x is linear in x: t_x = ⊕_{u ∈ x} T_u. Walking a loop w₁ (root), w₂ = R(w₁), w₃ = L(w₂), …, site w_i (i ≥ 2) toggles t on
positions ≥ 2⌈(i−1)/2⌉+1 of its own loop. Loop parities: lkey[u] = bit (loop id) → parity vector = ⊕ lkey over the support.
Per string and configuration: O(|x| + |z|) bit operations. The j-dependence (−1)^{t_x[j]} along ℓ* is a step function with
breakpoints at the thresholds of x ∩ ℓ*: accumulated as a difference array over loop positions, summed once per configuration.
=#
struct VBPrep{T}
    lkey::Vector{T}; tcol::Vector{T}; thr::Vector{Int32}; lid::Vector{Int32}
    lstart::Vector{Int32}; lend::Vector{Int32}; order::Vector{Int32}; sgn0::Vector{Int8}; s0::T; Amask::T
end
function vb_prep(l, pL, pR, ::Type{T}) where {T<:Unsigned}
    N = l.N; 8sizeof(T) >= N || error("vb_prep: word too small")
    lid = zeros(Int32, N); loc = zeros(Int, N); order = Int32[]; lstart = Int32[]; lend = Int32[]
    for u in 1:N
        lid[u] == 0 || continue
        id = length(lstart) + 1; push!(lstart, length(order) + 1); v = u; i = 0
        while true
            i += 1; lid[v] = id; loc[v] = i; push!(order, v)
            w = pR[v]; i += 1; lid[w] = id; loc[w] = i; push!(order, w)
            v = pL[w]; v == u && break
        end
        push!(lend, length(order))
    end
    pos = zeros(Int, N); for (p, u) in enumerate(order); pos[u] = p; end
    lkey = [one(T) << (lid[u] - 1) for u in 1:N]
    thr = zeros(Int32, N); tcol = zeros(T, N)
    for u in 1:N
        i = loc[u]; i == 1 && continue
        a = lstart[lid[u]] - 1 + (isodd(i) ? i : i + 1)
        a > lend[lid[u]] && continue
        thr[u] = a
        for p in a:lend[lid[u]]; tcol[u] |= one(T) << (order[p] - 1); end
    end
    s0 = zero(T); Am = zero(T)
    for u in 1:N; l.A[u] ? (Am |= one(T) << (u - 1)) : (s0 |= one(T) << (u - 1)); end
    sgn0 = Int8[l.A[order[p]] ? 1 : -1 for p in 1:N]
    VBPrep{T}(lkey, tcol, thr, lid, lstart, lend, order, sgn0, s0, Am)
end
vb_prep(l, samples, ::Type{T}) where {T} = [vb_prep(l, pL, pR, T) for (pL, pR) in samples]

"""
    contract_vb_fast!(C, W, preps, l; chunk = 2048)
Same as contract_vb!(C, W, samples, l, 3) (C_j += (1/n) Σ_samples Σ_P c_P ⟨P σᶻ_j⟩), from the closed form above.
`preps = vb_prep(l, samples, eltype(W.x))`. Threaded over string chunks; every chunk is swept for all configurations.
"""
function contract_vb_fast!(C, W, preps::Vector{VBPrep{T}}, l; chunk::Int = 2048) where {T}
    N = l.N; ns = length(preps); nt = Threads.nthreads()
    Ds = [zeros(ComplexF64, N + 1, ns) for _ in 1:nt]
    I4 = (1.0 + 0im, 0.0 + 1im, -1.0 + 0im, 0.0 - 1im)
    Threads.@threads :static for tid in 1:nt
        D = Ds[tid]; buf = zeros(Int32, N); o = one(T)
        @inbounds for cs in (tid-1)*chunk+1:nt*chunk:W.n
            ce = min(cs + chunk - 1, W.n)
            for k in 1:ns
                P = preps[k]
                for e in cs:ce
                    x = W.x[e]; z = W.z[e]
                    kx = zero(T); xx = x
                    while xx != 0; u = trailing_zeros(xx) + 1; kx ⊻= P.lkey[u]; xx &= xx - o; end
                    kx == 0 || continue
                    kz = zero(T); zz = z
                    while zz != 0; u = trailing_zeros(zz) + 1; kz ⊻= P.lkey[u]; zz &= zz - o; end
                    count_ones(kz) == 1 || continue
                    ls = trailing_zeros(kz) + 1
                    t = zero(T); nb = 0; xx = x
                    while xx != 0
                        u = trailing_zeros(xx) + 1; t ⊻= P.tcol[u]
                        if P.lid[u] == ls && P.thr[u] > 0
                            nb += 1; a = P.thr[u]; q = nb          # insertion sort of the breakpoints
                            while q > 1 && buf[q-1] > a; buf[q] = buf[q-1]; q -= 1; end
                            buf[q] = a
                        end
                        xx &= xx - o
                    end
                    s = P.s0 ⊻ t
                    v = W.c[e] * I4[(count_ones(x & z) & 3) + 1]
                    isodd(count_ones(x & P.Amask) + count_ones(z & s)) && (v = -v)
                    D[P.lstart[ls], k] += v; cur = v
                    for q in 1:nb; D[buf[q], k] -= 2cur; cur = -cur; end
                    D[P.lend[ls] + 1, k] -= cur
                end
            end
        end
    end
    @inbounds for k in 1:ns
        P = preps[k]
        for D in Ds
            g = 0.0 + 0im
            for p in 1:N; g += D[p, k]; C[P.order[p]] += g * P.sgn0[p] / ns; end
        end
    end
    C
end
