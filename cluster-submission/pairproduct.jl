#=
pairproduct.jl -- pair-product (PP) factor for the projected RBM: ψ(σ) = ψ_RBM(σ) · det F(σ)   (Nomura & Imada,
PRX 11, 031034 (2021); RBM + PP for the J1–J2 model).

In the S^z = 0 sector let R_1..R_n be the up-spin sites and r_1..r_n the down-spin sites (n = N/2). Then
    F_kl = f(R_k, r_l),   f(x, y) = φ[d(x, y)],
with d(x, y) the class of the displacement y − x (cell displacement × basis pair), so the factor is translation invariant.
φ has (#cells × m²) complex parameters. It is combined with the point-group projection exactly like the RBM:
ψ_P(σ) = Σ_g χ(g) ψ_RBM(gσ) det F(gσ). Initial φ: the Gutzwiller-projected d-wave BCS pair amplitude
φ(r) = (1/N_c) Σ_k Δ_k/(ε_k + E_k) cos(k·r), ε_k = −2(cos kx + cos ky), Δ_k = Δ0 (cos kx − cos ky) + δs, on the
mean-field k-grid with periodic x and antiperiodic y (k_y = 2π(b + ½)/L): no k-point lies on a nodal line kx = ±ky, so
v_k/u_k stays finite (with periodic boundaries the k = 0 term diverges and F becomes nearly rank 1). This is the
variational trial state of J1–J2 at J2 ≈ 0.5 (Hu, Becca, Parola & Sorella 2013). Any φ array gives a translation-invariant
det F here (φ is indexed by the displacement class), so the mean-field boundary condition only shapes the start.

ψ_PP(σ) = s(σ) det F, rows and columns in increasing site order, s(σ) = (−1)^#{i < j : σ_i = ↓, σ_j = ↑} the fermion
ordering sign of P_G (Σ f c†↑ c†↓)^{n}|0⟩ written in the spin basis Π_i c†_{iσ_i}|0⟩ (Gutzwiller-projected BCS state).
For an exchange u ↔ d both the row/column reordering (−1)^(|u−d|−1) and the change of s, (−1)^|u−d|, occur, so the
physical ratio is −(ratio of F in the internal, unsorted order that F⁻¹ is kept in). Per configuration we keep F⁻¹ (PPState). A spin exchange (up at i ↔ down at j) replaces one row and one column of F:
    ratio = q_a · (F₁⁻¹ c)_b,   q = f(j, r)ᵀ F⁻¹,   F₁⁻¹ = F⁻¹ − F⁻¹e_a (q − e_a)ᵀ / q_a,   c_k = f(R'_k, i)
(two Sherman–Morrison steps; O(n²)). `pp_tables` precomputes Q = f(·, r) F⁻¹, P = F⁻¹ f(R, ·) and T = Q f(R, ·) for a
fixed state so that every exchange ratio of that state is O(1) (local energy, ⟨S²⟩).
=#
using LinearAlgebra, Random

mutable struct PairProduct
    N::Int
    disp::Matrix{Int32}            # disp[x, y] = class of the displacement y − x
    φ::Vector{ComplexF64}
end

"""Pair-product factor in use (nothing = plain RBM). Set by train_projected.jl (PP=1) or by loading <stem>.pp."""
const PPF = Ref{Union{Nothing,PairProduct}}(nothing)
"""true: training projects every update onto f(x,y) = f(y,x) (projected pair product = total-spin singlet)."""
const PP_SINGLET = Ref(false)

function PairProduct(l; Δ0 = 1.0, δs = 0.0, noise = 0.05, seed = 7, singlet = true)
    N = l.N; m = l.m; Lx, Ly = l.Lcell; nc = Lx * Ly
    disp = Matrix{Int32}(undef, N, N)
    for y in 1:N, x in 1:N
        dx = mod(l.cell[y][1] - l.cell[x][1], Lx); dy = mod(l.cell[y][2] - l.cell[x][2], Ly)
        disp[x, y] = ((l.basis[x] - 1) * m + l.basis[y] - 1) * nc + dx + Lx * dy + 1
    end
    φ = zeros(ComplexF64, nc * m * m)
    ks = [(2π * a / Lx, 2π * (b + 0.5) / Ly) for a in 0:Lx-1 for b in 0:Ly-1]
    for b in 1:m * m, dy in 0:Ly-1, dx in 0:Lx-1
        # minimum-image displacement: with the antiperiodic y grid, f(dy + L) = −f(dy), so the class dy must be evaluated
        # at its shortest representative (otherwise the bond to −ŷ gets the sign of the bond to (L−1)ŷ)
        mx = dx > Lx ÷ 2 ? dx - Lx : dx; my = dy > Ly ÷ 2 ? dy - Ly : dy
        v = 0.0
        for (kx, ky) in ks
            ε = -2 * (cos(kx) + cos(ky)); Δ = Δ0 * (cos(kx) - cos(ky)) + δs; E = sqrt(ε^2 + Δ^2)
            v += Δ / (ε + E) * cos(kx * mx + ky * my)
        end
        φ[(b - 1) * nc + dx + Lx * dy + 1] = v / nc
    end
    φ ./= maximum(abs, φ)
    # a real, lattice-symmetric φ makes F exactly singular on many configurations of small clusters (32 % on 4×4);
    # a small complex perturbation removes these accidental zeros (training refines φ anyway)
    rng = Random.Xoshiro(seed); φ .+= noise .* complex.(randn(rng, length(φ)), randn(rng, length(φ)))
    pp=PairProduct(N,disp,φ)
    singlet && symmetrize_singlet!(pp)
    return pp
end

"""
    dimer_pp_init!(pp, l; Jdimer = 1.0, amp_bond = 0.15, noise = 0.02, seed = 7)

Valence-bond start for lattices with a dimer coupling (Shastry–Sutherland, user 2026-11-23): φ = 1 on the displacement
classes of the J = `Jdimer` bonds, `amp_bond` on all other bonds (J′), 0 elsewhere, plus complex noise. With amp_bond = 0
and no noise the projected pair product is exactly the product of dimer singlets (each site has one partner), the exact
ground state for J′/J < 0.675; amp_bond > 0 lets singlets resonate (plaquette phase). Call before symmetrize_singlet!.
"""
function dimer_pp_init!(pp::PairProduct, l; Jdimer = 1.0, amp_bond = 0.15, noise = 0.02, seed = 7)
    pp.φ .= 0
    nd = 0
    for (k, (x, y)) in enumerate(l.bonds)
        v = abs(l.J[k] - Jdimer) < 1e-12 ? (nd += 1; 1.0) : amp_bond
        for (a, b) in ((x, y), (y, x))
            c = pp.disp[a, b]; abs(pp.φ[c]) < v && (pp.φ[c] = v)
        end
    end
    nd == l.N ÷ 2 || error("dimer_pp_init!: found $nd bonds with J = $Jdimer, expected N/2 dimers")
    rng = Random.Xoshiro(seed); pp.φ .+= noise .* complex.(randn(rng, length(pp.φ)), randn(rng, length(pp.φ)))
    return pp
end

"""
Per-site Marshall sign for PP_SINGLET=marshall (user 2026-11-23): s(x) = −1 on the A sublattice of the Marshall prior, +1 else.
With the prior on, ψ = (−1)^{n↑A} · PP(f̃) = PP(f) with f(x, y) = s(x) f̃(x, y) (the sign scales the rows of F), so the product is
a singlet when f is symmetric, i.e. f̃(y, x) = s(x) s(y) f̃(x, y). Empty: plain singlet constraint f(y, x) = f(x, y).
"""
const PP_PAIRSIGN = Ref{Vector{Float64}}(Float64[])

"Sign s(x)s(y) of each displacement class (must be the same for all pairs of the class); all +1 without PP_PAIRSIGN."
function pp_class_sign(pp::PairProduct)
    sg = zeros(length(pp.φ)); s = PP_PAIRSIGN[]
    for x in 1:pp.N, y in 1:pp.N
        c = pp.disp[x, y]; v = isempty(s) ? 1.0 : s[x] * s[y]
        sg[c] == 0 || sg[c] == v || error("PP_SINGLET=marshall: the sublattice is not fixed by the basis site (class $c)")
        sg[c] = v
    end
    return sg
end

"Enforce f(x,y)=f(y,x), which makes the projected pair product a total-spin singlet (with PP_PAIRSIGN: f̃(y,x) = s(x)s(y) f̃(x,y))."
function symmetrize_singlet!(pp::PairProduct)
    rev=zeros(Int,length(pp.φ))
    for x in 1:pp.N, y in 1:pp.N
        c=pp.disp[x,y]; r=pp.disp[y,x]
        rev[c]==0 || rev[c]==r || error("inconsistent reverse displacement class")
        rev[c]=r
    end
    sg = pp_class_sign(pp)
    for c in eachindex(pp.φ)
        r=rev[c]; r==0 && continue
        z=(pp.φ[c]+sg[c]*pp.φ[r])/2; pp.φ[c]=z; pp.φ[r]=sg[c]*z
    end
    pp
end

"Multiply φ by s(x) of the first site x of each class: turns a symmetric (singlet) amplitude f into f̃ = s(x) f (PP_SINGLET=marshall)."
function apply_pair_sign!(pp::PairProduct)
    s = PP_PAIRSIGN[]; isempty(s) && return pp
    sx = zeros(length(pp.φ))
    for x in 1:pp.N, y in 1:pp.N
        c = pp.disp[x, y]
        sx[c] == 0 || sx[c] == s[x] || error("PP_SINGLET=marshall: s(x) not fixed by the class")
        sx[c] = s[x]
    end
    pp.φ .*= ifelse.(sx .== 0, 1.0, sx)
    return pp
end

mutable struct PPState
    up::Vector{Int}                # R_k
    dn::Vector{Int}                # r_l
    rowof::Vector{Int}             # site -> k if up, else 0
    colof::Vector{Int}             # site -> l if down, else 0
    Finv::Matrix{ComplexF64}       # Finv[l, k] = (F⁻¹)_{lk}
    logdet::ComplexF64
    nupd::Int
end

@inline ppf(pp::PairProduct, x, y) = @inbounds pp.φ[pp.disp[x, y]]

"Build F for configuration s (±1 per site) and its inverse."
function pp_init(pp::PairProduct, s)
    up = findall(>(0), s); dn = findall(<(0), s); n = length(up)
    length(dn) == n || error("pair product needs S^z = 0")
    F = [ppf(pp, up[k], dn[l]) for k in 1:n, l in 1:n]
    lu_ = lu(F; check = false)
    issuccess(lu_) || return PPState(up, dn, zeros(Int, pp.N), zeros(Int, pp.N), zeros(ComplexF64, n, n), complex(-Inf), 0)
    rowof = zeros(Int, pp.N); colof = zeros(Int, pp.N); rowof[up] .= 1:n; colof[dn] .= 1:n
    X = 0; nd = 0                                         # s(σ): pairs (down before up)
    for q in eachindex(s)
        s[q] < 0 ? (nd += 1) : (X += nd)
    end
    return PPState(up, dn, rowof, colof, inv(lu_), logdet(lu_) + (isodd(X) ? im * π : 0.0), 0)
end

"Sites (u, d) of an exchange given as two sites of opposite spin in either order."
@inline function ppud(ps::PPState, i, j)
    ps.rowof[i] > 0 ? (i, j) : (j, i)
end

"""
    pp_ratio(pp, ps, i, j; want_update = false) -> det F' / det F   for exchanging the spins on i and j (opposite)
With want_update, also returns the vectors needed by pp_apply!.
"""
function pp_ratio(pp::PairProduct, ps::PPState, i, j)
    u, d = ppud(ps, i, j); a = ps.rowof[u]; b = ps.colof[d]; n = length(ps.up); Fi = ps.Finv
    q = zeros(ComplexF64, n)
    @inbounds for l in 1:n
        fl = ppf(pp, d, ps.dn[l])                     # new up at d, old down columns
        for k in 1:n
            q[k] += fl * Fi[l, k]
        end
    end
    qa = q[a]
    # (F₁⁻¹ c)_b with c_k = f(R'_k, u), R'_a = d
    s1 = zero(ComplexF64); s2 = zero(ComplexF64)
    @inbounds for k in 1:n
        ck = k == a ? ppf(pp, d, u) : ppf(pp, ps.up[k], u)
        s1 += Fi[b, k] * ck; s2 += (q[k] - (k == a)) * ck
    end
    return -qa * s1 + Fi[b, a] * s2, q                 # = −qa (s1 − F⁻¹_ba s2 / qa), without dividing by qa (qa = 0 is
                                                       # common for d-wave pairing); − : reordering sign × change of s(σ)
end

"Exchange u (up) ↔ d (down) by a full refactorisation (placeholder state if the new F is singular)."
function pp_rebuild_exchange!(pp::PairProduct, ps::PPState, u, d)
    s = zeros(Int, pp.N); s[ps.up] .= 1; s[ps.dn] .= -1; s[u] = -1; s[d] = 1
    fr = pp_init(pp, s)
    ps.up, ps.dn, ps.rowof, ps.colof, ps.Finv, ps.logdet, ps.nupd = fr.up, fr.dn, fr.rowof, fr.colof, fr.Finv, fr.logdet, 0
    return ps
end

"Apply the exchange (u up, d down) to ps after pp_ratio (Sherman–Morrison row then column update)."
function pp_apply!(pp::PairProduct, ps::PPState, i, j, ratio, q)
    u, d = ppud(ps, i, j); a = ps.rowof[u]; b = ps.colof[d]; n = length(ps.up); Fi = ps.Finv; qa = q[a]
    # the two-step update passes through F with only the row replaced, which is singular when qa = 0 even if the final
    # F′ is not (d-wave pairing): rebuild from scratch then (O(n³), rare)
    abs(qa) < 1e-8 * max(1.0, maximum(abs, q)) && return pp_rebuild_exchange!(pp, ps, u, d)
    col = Fi[:, a]                                   # F⁻¹ e_a
    @inbounds for k in 1:n, l in 1:n
        Fi[l, k] -= col[l] * (q[k] - (k == a)) / qa
    end
    ps.up[a] = d; ps.rowof[d] = a; ps.rowof[u] = 0
    c = [ppf(pp, ps.up[k], u) for k in 1:n]          # new column b (down now at u), rows already updated
    w = Fi * c; r2 = w[b]                            # F₁⁻¹ c
    if abs(r2) < 1e-8 * max(1.0, maximum(abs, w))   # ill-conditioned column step: rebuild (rows already moved: undo)
        ps.up[a] = u; ps.rowof[u] = a; ps.rowof[d] = 0
        return pp_rebuild_exchange!(pp, ps, u, d)
    end
    rowb = Fi[b, :]
    @inbounds for k in 1:n, l in 1:n
        Fi[l, k] -= (w[l] - (l == b)) * rowb[k] / r2
    end
    ps.dn[b] = u; ps.colof[u] = b; ps.colof[d] = 0
    ps.logdet += log(ratio); ps.nupd += 1
    if ps.nupd % 100 == 0                            # refresh against drift (back to increasing site order)
        s = zeros(Int, pp.N); s[ps.up] .= 1; s[ps.dn] .= -1; fr = pp_init(pp, s)
        if isfinite(real(fr.logdet))
            ps.up, ps.dn, ps.rowof, ps.colof, ps.Finv, ps.logdet = fr.up, fr.dn, fr.rowof, fr.colof, fr.Finv, fr.logdet
        end
    end
    return ps
end

"det F'/det F after flipping an arbitrary set of sites Fl of configuration s (S^z conserving; direct, O(n³))."
function pp_ratio_general(pp::PairProduct, ps::PPState, s, Fl)
    s2 = copy(s); for q in Fl; s2[q] = -s2[q]; end
    ps2 = pp_init(pp, s2)
    return exp(ps2.logdet - ps.logdet)
end

"""
    pp_ratio_flip(pp, ps, Q, Pm, s, Fl) -> ψ_PP(σ ⊕ Fl) / ψ_PP(σ)   (physical ratio, fermion-ordering sign included)

General S^z-conserving flip set Fl (a ups → down, a downs → up) in O(a² n + a³ + N) from F⁻¹ and the tables Q, Pm
(pp_tables). Rows α = positions of the flipped ups are replaced by the new ups B, columns β = positions of the flipped
downs by the new downs A: F' = F + E_α R + C E_βᵀ, so det F'/det F = det(I + Vᵀ F⁻¹ U) (2a × 2a, matrix determinant
lemma), with R F⁻¹ = Q[B, :] − E_αᵀ and F⁻¹C[:, j] = Pm[:, A_j] − e_{β_j} + Σ_i F⁻¹[:, α_i] Δ_ij. Then the row/column
sorting parities and the change of s(σ) (pairs "down before up") give the sign. Same value as pp_ratio_general.
Returns 0 for a flip set that changes S^z (the pair product has no amplitude there).
"""
function pp_ratio_flip(pp::PairProduct, ps::PPState, Q, Pm, s, Fl)
    A = Int[]; B = Int[]
    for q in Fl; s[q] > 0 ? push!(A, q) : push!(B, q); end
    length(A) == length(B) || return zero(ComplexF64)
    a = length(A); a == 0 && return one(ComplexF64)
    sort!(A); sort!(B)
    Fi = ps.Finv; n = length(ps.up); up = ps.up; dn = ps.dn
    α = [ps.rowof[q] for q in A]; β = [ps.colof[q] for q in B]
    K = zeros(ComplexF64, 2a, 2a)
    Δ = [ppf(pp, B[i], A[j]) - ppf(pp, up[α[i]], A[j]) - ppf(pp, B[i], dn[β[j]]) + ppf(pp, up[α[i]], dn[β[j]]) for i in 1:a, j in 1:a]
    @inbounds for i in 1:a, j in 1:a
        K[i, j] = Q[B[i], α[j]]                                           # I + R F⁻¹ E_α
        K[a+i, j] = Fi[β[i], α[j]]                                        # E_βᵀ F⁻¹ E_α
        k22 = Pm[β[i], A[j]]                                              # I + E_βᵀ F⁻¹ C
        for l in 1:a; k22 += Fi[β[i], α[l]] * Δ[l, j]; end
        K[a+i, a+j] = k22
        # R F⁻¹ C = Q[B_i, :] · C[:, j] − C[α_i, j], C[k, j] = f(U'_k, A_j) − f(U'_k, dn_βj) (U' = rows after replacement)
        k12 = zero(ComplexF64)
        for k in 1:n
            ii = findfirst(==(k), α); u = ii === nothing ? up[k] : B[ii]
            k12 += Q[B[i], k] * (ppf(pp, u, A[j]) - ppf(pp, u, dn[β[j]]))
        end
        K[i, a+j] = k12 - (ppf(pp, B[i], A[j]) - ppf(pp, B[i], dn[β[j]]))
    end
    r = det(K)
    # sorting parities of the in-place row list (up with α_i → B_i) and column list (dn with β_j → A_j)
    function parity(lst, pos, new)
        inv = 0; L = copy(lst); for (p, v) in zip(pos, new); L[p] = v; end
        for (ii, p) in enumerate(pos)
            v = L[p]
            for q in eachindex(L)
                q == p && continue
                if q in pos
                    q > p && ((L[q] < v) && (inv += 1))                   # each replaced pair once
                else
                    (q < p && L[q] > v || q > p && L[q] < v) && (inv += 1)
                end
            end
        end
        isodd(inv) ? -1 : 1
    end
    sg = parity(up, α, B) * parity(dn, β, A)
    # s(σ') / s(σ): parity change of X = #(down before up) pairs
    X = 0; X2 = 0; nd = 0; nd2 = 0
    for q in eachindex(s)
        s2 = (q in A || q in B) ? -s[q] : s[q]
        s[q] < 0 ? (nd += 1) : (X += nd)
        s2 < 0 ? (nd2 += 1) : (X2 += nd2)
    end
    isodd(X2 - X) && (sg = -sg)
    return sg * r
end

"""Reusable workspace for pp_ratio_flip (one per thread / per g-term): no allocations in the contraction kernels."""
struct PPWork
    A::Vector{Int}; B::Vector{Int}; α::Vector{Int}; β::Vector{Int}; rowsite::Vector{Int}; colsite::Vector{Int}
    flip::Vector{Bool}; K::Matrix{ComplexF64}; Δ::Matrix{ComplexF64}
end
PPWork(N::Int; amax::Int = 12) = PPWork(Int[], Int[], Int[], Int[], zeros(Int, N), zeros(Int, N), falses(N) |> collect,
                                        zeros(ComplexF64, 2amax, 2amax), zeros(ComplexF64, amax, amax))

"in-place determinant of the leading m × m block of K (partial pivoting; K is overwritten)"
function smalldet!(K, m)
    d = one(ComplexF64)
    @inbounds for c in 1:m
        p = c; mx = abs(K[c, c])
        for r in c+1:m; (v = abs(K[r, c])) > mx && (mx = v; p = r); end
        mx == 0 && return zero(ComplexF64)
        if p != c
            for k in c:m; K[c, k], K[p, k] = K[p, k], K[c, k]; end
            d = -d
        end
        piv = K[c, c]; d *= piv
        for r in c+1:m
            f = K[r, c] / piv
            f == 0 && continue
            for k in c+1:m; K[r, k] -= f * K[c, k]; end
        end
    end
    d
end

"""
    pp_ratio_flip(pp, ps, Q, Pm, s, Fl, ws::PPWork)   -- allocation-free version of pp_ratio_flip (same value)
"""
function pp_ratio_flip(pp::PairProduct, ps::PPState, Q, Pm, s, Fl, ws::PPWork)
    A = ws.A; B = ws.B; empty!(A); empty!(B)
    @inbounds for q in Fl; s[q] > 0 ? push!(A, q) : push!(B, q); end
    length(A) == length(B) || return zero(ComplexF64)
    a = length(A); a == 0 && return one(ComplexF64)
    2a <= size(ws.K, 1) || return pp_ratio_flip(pp, ps, Q, Pm, s, Fl)            # very large flip sets: allocating path
    sort!(A); sort!(B)
    Fi = ps.Finv; n = length(ps.up); up = ps.up; dn = ps.dn
    α = ws.α; β = ws.β; resize!(α, a); resize!(β, a)
    @inbounds for i in 1:a; α[i] = ps.rowof[A[i]]; β[i] = ps.colof[B[i]]; end
    rs = ws.rowsite; cs = ws.colsite
    @inbounds for k in 1:n; rs[k] = up[k]; cs[k] = dn[k]; end
    @inbounds for i in 1:a; rs[α[i]] = B[i]; cs[β[i]] = A[i]; end                 # in-place row / column lists after the flip
    K = ws.K; Δ = ws.Δ
    @inbounds for i in 1:a, j in 1:a
        Δ[i, j] = ppf(pp, B[i], A[j]) - ppf(pp, up[α[i]], A[j]) - ppf(pp, B[i], dn[β[j]]) + ppf(pp, up[α[i]], dn[β[j]])
    end
    @inbounds for i in 1:a, j in 1:a
        K[i, j] = Q[B[i], α[j]]
        K[a+i, j] = Fi[β[i], α[j]]
        k22 = Pm[β[i], A[j]]
        for l in 1:a; k22 += Fi[β[i], α[l]] * Δ[l, j]; end
        K[a+i, a+j] = k22
        k12 = zero(ComplexF64); Aj = A[j]; Dj = dn[β[j]]
        for k in 1:n
            u = rs[k]; k12 += Q[B[i], k] * (ppf(pp, u, Aj) - ppf(pp, u, Dj))
        end
        K[i, a+j] = k12 - (ppf(pp, B[i], Aj) - ppf(pp, B[i], Dj))
    end
    r = smalldet!(K, 2a)
    # sorting parities of the in-place lists (inversions involving replaced positions; pairs of replaced positions once)
    sg = 1
    for (lst, pos) in ((rs, α), (cs, β))
        inv = 0
        @inbounds for p in pos
            v = lst[p]
            for q in 1:n
                q == p && continue
                inpos = false; for pp_ in pos; pp_ == q && (inpos = true; break); end
                if inpos
                    q > p && lst[q] < v && (inv += 1)
                else
                    (q < p && lst[q] > v || q > p && lst[q] < v) && (inv += 1)
                end
            end
        end
        isodd(inv) && (sg = -sg)
    end
    # s(σ') / s(σ): change of X = #(down before up) pairs
    fl = ws.flip
    @inbounds for q in A; fl[q] = true; end; @inbounds for q in B; fl[q] = true; end
    X = 0; X2 = 0; nd = 0; nd2 = 0
    @inbounds for q in eachindex(s)
        s2 = fl[q] ? -s[q] : s[q]
        s[q] < 0 ? (nd += 1) : (X += nd)
        s2 < 0 ? (nd2 += 1) : (X2 += nd2)
    end
    @inbounds for q in A; fl[q] = false; end; @inbounds for q in B; fl[q] = false; end
    isodd(X2 - X) && (sg = -sg)
    return sg * r
end

"""
Tables for O(1) exchange ratios of a fixed state: Q[x, k] = Σ_l f(x, r_l) F⁻¹_{lk}, Pm[l, y] = Σ_k F⁻¹_{lk} f(R_k, y),
T[x, y] = Σ_k Q[x, k] f(R_k, y). Cost O(N n² + N² n).
"""
function pp_tables(pp::PairProduct, ps::PPState)
    N = pp.N; n = length(ps.up)
    Fx = [ppf(pp, x, ps.dn[l]) for x in 1:N, l in 1:n]      # N × n
    Fy = [ppf(pp, ps.up[k], y) for k in 1:n, y in 1:N]      # n × N
    Q = Fx * ps.Finv; Pm = ps.Finv * Fy; T = Q * Fy
    return Q, Pm, T
end

"Exchange ratio from the tables (same value as pp_ratio)."
@inline function pp_ratio_tab(pp::PairProduct, ps::PPState, Q, Pm, T, i, j)
    u, d = ppud(ps, i, j); a = ps.rowof[u]; b = ps.colof[d]; Fi = ps.Finv
    qa = Q[d, a]; fdu = ppf(pp, d, u); fuu = ppf(pp, u, u)
    s1 = Pm[b, u] + Fi[b, a] * (fdu - fuu)
    s2 = T[d, u] + qa * (fdu - fuu) - fdu
    return -qa * s1 + Fi[b, a] * s2                   # no division by qa (see pp_ratio)
end

"∂ log det F / ∂φ_c = Σ_{k,l: d(R_k, r_l) = c} F⁻¹_{lk}, added (× w) into O."
function pp_logderivs!(O, pp::PairProduct, ps::PPState, w = 1.0)
    n = length(ps.up)
    @inbounds for k in 1:n, l in 1:n
        O[pp.disp[ps.up[k], ps.dn[l]]] += w * ps.Finv[l, k]
    end
    return O
end

save_pp(path, pp::PairProduct) = (open(path * ".tmp", "w") do f; write(f, pp.φ); end; mv(path * ".tmp", path; force = true))
function load_pp!(pp::PairProduct, path)
    filesize(path) == sizeof(pp.φ) || error("$path: $(filesize(path)) bytes, expected $(sizeof(pp.φ))")
    read!(path, pp.φ); return pp
end
