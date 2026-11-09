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

function PairProduct(l; Δ0 = 1.0, δs = 0.0, noise = 0.05, seed = 7)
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
    return PairProduct(N, disp, φ)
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
    return -qa * (s1 - Fi[b, a] * s2 / qa), q          # − : reordering sign × change of s(σ)
end

"Apply the exchange (u up, d down) to ps after pp_ratio (Sherman–Morrison row then column update)."
function pp_apply!(pp::PairProduct, ps::PPState, i, j, ratio, q)
    u, d = ppud(ps, i, j); a = ps.rowof[u]; b = ps.colof[d]; n = length(ps.up); Fi = ps.Finv; qa = q[a]
    col = Fi[:, a]                                   # F⁻¹ e_a
    @inbounds for k in 1:n, l in 1:n
        Fi[l, k] -= col[l] * (q[k] - (k == a)) / qa
    end
    ps.up[a] = d; ps.rowof[d] = a; ps.rowof[u] = 0
    c = [ppf(pp, ps.up[k], u) for k in 1:n]          # new column b (down now at u), rows already updated
    w = Fi * c; r2 = w[b]                            # F₁⁻¹ c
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
    return -qa * (s1 - Fi[b, a] * s2 / qa)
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
