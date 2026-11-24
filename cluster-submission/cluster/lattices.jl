#=
lattices.jl -- spin-1/2 Heisenberg lattices for PP-NQS, single- and multi-band.

    H = Σ_b J_b (X X + Y Y + Z Z)_b   (Pauli units: J_b here = J_spin/4 for H = Σ J_spin S·S;
                                       every energy and frequency is 4× its spin-unit value)

Every constructor returns a `Lattice` with
    N, bonds, J (per bond), A (Marshall sublattice: every bond must join A and not-A),
    cell / basis labels (basis index s = 1..m inside the unit cell),
    pos (real-space positions, for Fourier transforms), a1, a2 (Bravais vectors),
    trans (site permutations of all unit-cell translations, for the symmetric RBM),
    Lcell = (Lx, Ly) cells, m sites per cell.
Site order is cell-major: q = ((j−1)·Lx + (i−1))·m + s for cell (i, j), basis s
(the square lattice keeps the PP-MPS snake order instead, see `square`).

Systems:
    square(L)                                   one band
    bilayer(L; J=1, Jperp)                      two bands (k_z = 0, π)
    columnar_dimer(Lx, Ly; J1, J2)              two bands; J1 on horizontal dimers
    ladder(L; Jleg, Jrung)                      two-leg ladder, periodic along the legs
    collinear1(Lx, Ly; J1, J2)                  trimers a–b–c along x, vertical J2 on a, b, c
    collinear2(Lx, Ly; J1, J2)                  as collinear1, vertical J2 only on b
    trimer_lieb(Lx, Ly; J1, J2)                 Lieb lattice, trimer a–b(corner)–c, ferrimagnetic
    trimer_hexagon(Lx, Ly; J1, J2)              decorated honeycomb as its square-like block lattice
The trimer models follow Chang et al., arXiv:2401.00376, Fig. 1 (J1 intra-trimer, J2 inter-trimer).
=#

using LinearAlgebra, Random

struct Lattice
    name::String
    N::Int
    m::Int
    Lcell::Tuple{Int,Int}
    bonds::Vector{Tuple{Int,Int}}
    J::Vector{Float64}
    A::Vector{Bool}
    cell::Vector{Tuple{Int,Int}}
    basis::Vector{Int}
    pos::Vector{Tuple{Float64,Float64}}
    a1::Tuple{Float64,Float64}
    a2::Tuple{Float64,Float64}
    trans::Vector{Vector{Int}}
end

# ---------------------------------------------------------------- generic builder
"""
    build_lattice(name, Lx, Ly, m, basis_pos, a1, a2, bondspec, Asub)

`bondspec`: list of (s, s′, di, dj, J) meaning a bond from basis s in cell (i, j) to basis s′ in
cell (i+di, j+dj) (periodic). `Asub(s, i, j)` gives the Marshall sublattice of a site.
Duplicate bonds (small periodic clusters) are merged by adding their couplings.
"""
function build_lattice(name, Lx, Ly, m, basis_pos, a1, a2, bondspec, Asub; siteindex = nothing)
    N = Lx * Ly * m
    idx = siteindex === nothing ? ((i, j, s) -> ((mod(j - 1, Ly)) * Lx + mod(i - 1, Lx)) * m + s) :
                                  ((i, j, s) -> siteindex(mod1(i, Lx), mod1(j, Ly), s))
    cell = Vector{Tuple{Int,Int}}(undef, N); basis = zeros(Int, N)
    pos = Vector{Tuple{Float64,Float64}}(undef, N); A = zeros(Bool, N)
    for j in 1:Ly, i in 1:Lx, s in 1:m
        q = idx(i, j, s)
        cell[q] = (i, j); basis[q] = s
        pos[q] = ((i - 1) * a1[1] + (j - 1) * a2[1] + basis_pos[s][1], (i - 1) * a1[2] + (j - 1) * a2[2] + basis_pos[s][2])
        A[q] = Asub(s, i, j)
    end
    Jd = Dict{Tuple{Int,Int},Float64}()
    for j in 1:Ly, i in 1:Lx, (s, s2, di, dj, Jb) in bondspec
        p = idx(i, j, s); q = idx(i + di, j + dj, s2)
        p == q && error("$name: bond from a site to itself (cluster too small)")
        key = minmax(p, q); Jd[key] = get(Jd, key, 0.0) + Jb
    end
    ks = sort(collect(keys(Jd)))
    trans = [[idx(i + ti, j + tj, s) for q in 1:N for (i, j, s) in ((cell[q]..., basis[q]),)] for tj in 0:Ly-1 for ti in 0:Lx-1]
    return Lattice(name, N, m, (Lx, Ly), ks, [Jd[k] for k in ks], A, cell, basis, pos, a1, a2, trans)
end

# ---------------------------------------------------------------- the systems
"Square L×L (one band). PP-MPS snake order and sublattice, identical to square_bonds/square_sublattice."
function square(L; J = 1.0)
    snake(i, j, s) = iseven(j - 1) ? (i - 1) + (j - 1) * L + 1 : (L - i) + (j - 1) * L + 1
    build_lattice("square $(L)x$(L)", L, L, 1, [(0.0, 0.0)], (1.0, 0.0), (0.0, 1.0),
                  [(1, 1, 1, 0, J), (1, 1, 0, 1, J)], (s, i, j) -> iseven(i + j); siteindex = snake)
end

"""
J1–J2 square lattice L×L (frustrated): J1 nearest neighbours, J2 both diagonals. Not bipartite for J2 ≠ 0;
A = (i + j) even is the Marshall sublattice, used as a sign *prior* (exact only at J2 = 0).
"""
j1j2_square(L; J1 = 1.0, J2 = 0.5) =
    build_lattice("J1J2 square $(L)x$(L) J1=$J1 J2=$J2", L, L, 1, [(0.0, 0.0)], (1.0, 0.0), (0.0, 1.0),
                  [(1, 1, 1, 0, J1), (1, 1, 0, 1, J1), (1, 1, 1, 1, J2), (1, 1, 1, -1, J2)], (s, i, j) -> iseven(i + j))

"""
Shastry–Sutherland: square lattice, J′ (`Jp`) on all nearest-neighbour bonds, J on orthogonal diagonal dimers.
Cell 2×2 sites, basis s1 = (0,0), s2 = (1,0), s3 = (0,1), s4 = (1,1); dimers s1–s4 (diagonal, in the cell) and
s2–s3 of the cell at (+1, −1) (anti-diagonal). Exact dimer-singlet ground state for J′/J ≲ 0.675.
`prior = :neel`: Marshall sublattice (x + y) even (s1, s4), exact only for J = 0;
`prior = :dimer`: s1, s2, one site of every dimer, so the dimer-singlet product has exactly this sign.
"""
shastry_sutherland(Lx, Ly; J = 1.0, Jp = 0.5, prior = :dimer) =
    build_lattice("Shastry-Sutherland $(2Lx)x$(2Ly) J=$J Jp=$Jp prior=$prior", Lx, Ly, 4,
                  [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0)], (2.0, 0.0), (0.0, 2.0),
                  [(1, 4, 0, 0, J), (2, 3, 1, -1, J),                                        # dimers
                   (1, 2, 0, 0, Jp), (2, 1, 1, 0, Jp), (3, 4, 0, 0, Jp), (4, 3, 1, 0, Jp),    # horizontal J′
                   (1, 3, 0, 0, Jp), (3, 1, 0, 1, Jp), (2, 4, 0, 0, Jp), (4, 2, 0, 1, Jp)],   # vertical J′
                  prior === :dimer ? ((s, i, j) -> s in (1, 2)) : ((s, i, j) -> s in (1, 4)))

"""
Kagome: triangular Bravais lattice a1 = (2, 0), a2 = (1, √3); basis A = (0,0), B = a1/2, C = a2/2 (an up triangle).
Up triangles A–B–C in the cell, down triangles B(R)–A(R+a1), C(R)–A(R+a2), B(R)–C(R+a1−a2). Not bipartite: there is
no Marshall rule, so A is all false (sign learned by a complex RBM). `prior = :sublattice` puts A on basis site 1
(a heuristic prior, for comparison).
"""
kagome(Lx, Ly; J = 1.0, prior = :none) =
    build_lattice("kagome $(Lx)x$(Ly) J=$J prior=$prior", Lx, Ly, 3, [(0.0, 0.0), (1.0, 0.0), (0.5, sqrt(3) / 2)],
                  (2.0, 0.0), (1.0, sqrt(3)),
                  [(1, 2, 0, 0, J), (2, 3, 0, 0, J), (3, 1, 0, 0, J),                    # up triangle
                   (2, 1, 1, 0, J), (3, 1, 0, 1, J), (2, 3, 1, -1, J)],                  # down triangle
                  prior === :sublattice ? ((s, i, j) -> s == 1) : ((s, i, j) -> false))

"""
Triangular lattice Lx×Ly (one site per cell): a1 = (1, 0), a2 = (1/2, √3/2), bonds along a1, a2 and a1 − a2.
Not bipartite (120° order); no Marshall prior (A all false): the sign is learned by a complex RBM.
"""
triangular(Lx, Ly; J = 1.0, prior = :none) =
    build_lattice("triangular $(Lx)x$(Ly) J=$J" * (prior === :none ? "" : " prior=$prior"), Lx, Ly, 1, [(0.0, 0.0)], (1.0, 0.0),
                  (0.5, sqrt(3) / 2), [(1, 1, 1, 0, J), (1, 1, 0, 1, J), (1, 1, 1, -1, J)], (s, i, j) -> false)

"""
Anisotropic triangular lattice Lx×Ly: J along a1 and a2, J′ (`Jp`) along a1 − a2 (same geometry as `triangular`).
J′ = 0 is the square lattice (bonds a1, a2: bipartite, Marshall sign exact), J′ = J the isotropic triangular lattice,
J′ → ∞ decoupled chains along a1 − a2. `prior = :neel` (default): Marshall sublattice A = (i + j) even, a sign prior
that is exact at J′ = 0 and kept fixed along a coupling path J′ = 0 → 1 (the a1 − a2 bonds join equal sublattices);
needs even Lx, Ly. `prior = :chain`: A = i even, the Marshall sign of the decoupled chains along a1 − a2 (exact at
J = 0, J′ = 1), for the path J = 0 → 1 from the chain side (the a2 bonds join equal sublattices); needs even Lx. The point group is the one that preserves the couplings: C2v-like (|G| = 4) for J′ ≠ J, C6v at J′ = J.
"""
function triangular_aniso(Lx, Ly; J = 1.0, Jp = 1.0, prior = :neel)
    prior === :neel && (iseven(Lx) && iseven(Ly) || error("triangular_aniso PRIOR=neel needs even Lx, Ly (got $Lx×$Ly)"))
    prior === :chain && (iseven(Lx) || error("triangular_aniso PRIOR=chain needs even Lx (got $Lx)"))
    build_lattice("triangular_aniso $(Lx)x$(Ly) J=$J Jp=$Jp prior=$prior", Lx, Ly, 1, [(0.0, 0.0)], (1.0, 0.0), (0.5, sqrt(3) / 2),
                  [(1, 1, 1, 0, J), (1, 1, 0, 1, J), (1, 1, 1, -1, Jp)],
                  prior === :neel ? ((s, i, j) -> iseven(i + j)) : prior === :chain ? ((s, i, j) -> iseven(i)) : ((s, i, j) -> false))
end

"""
    phase_prior(l) -> Vector{ComplexF64} or nothing

Visible-bias phase prior for a lattice built with `prior = :p120` (triangular, PRIOR=120): the coplanar 120° state
rotated into the S^z basis, ψ ∝ exp(i Σ_q φ_q n↓_q) with φ_q = (2π/3)·((i − j) mod 3) (Huse & Elser 1988). The three
sublattices differ across every bond (a1: +1, a2: −1, a1 − a2: +2), so Lx and Ly must be multiples of 3. In the
S^z = 0 sector the factor is translation invariant up to a constant; the point-group projection includes the mirrors,
so the chirality (sign of φ) does not matter. As a visible bias: a_q = −i φ_q/2 (constant dropped).
"""
function phase_prior(l)
    occursin("prior=p120", l.name) || return nothing
    (l.Lcell[1] % 3 == 0 && l.Lcell[2] % 3 == 0) || error("PRIOR=120 needs Lx, Ly divisible by 3 (got $(l.Lcell))")
    return [-im * (2π / 3) * mod(c[1] - c[2], 3) / 2 for c in l.cell]
end

"""
J1–J2 honeycomb: a1 = (√3, 0), a2 = (√3/2, 3/2), basis A = (0, 0), B = (0, 1). J1 between A and B (three nearest
neighbours, bipartite), J2 between next-nearest neighbours on the same sublattice (frustrating). Marshall prior:
sublattice A (exact for J2 = 0). Néel order below J2/J1 ≈ 0.2, plaquette/dimer phases above.
"""
honeycomb_j1j2(Lx, Ly; J1 = 1.0, J2 = 0.2, prior = :neel) =
    build_lattice("J1J2 honeycomb $(Lx)x$(Ly) J1=$J1 J2=$J2", Lx, Ly, 2, [(0.0, 0.0), (0.0, 1.0)], (sqrt(3), 0.0), (sqrt(3) / 2, 1.5),
                  [(1, 2, 0, 0, J1), (1, 2, 0, -1, J1), (1, 2, 1, -1, J1),                       # A–B nearest neighbours
                   (1, 1, 1, 0, J2), (1, 1, 0, 1, J2), (1, 1, -1, 1, J2),                        # A–A next-nearest
                   (2, 2, 1, 0, J2), (2, 2, 0, 1, J2), (2, 2, -1, 1, J2)],                       # B–B next-nearest
                  prior === :none ? ((s, i, j) -> false) : ((s, i, j) -> s == 1))

"""
Tilted √8×√8 square layer (8 sites, C4v, no doubled bonds): Bravais a1 = (1, 1), a2 = (1, −1), basis (0, 0), (1, 0), 2×2 cells
(torus vectors (2, 2), (2, −2)). Momenta: Γ, X, X′ = (0, π), M and the four (±π/2, ±π/2). Used for the 16-site bilayer.
"""
tilted8_square(; J = 1.0) = build_lattice("tsquare 8 J=$J", 2, 2, 2, [(0.0, 0.0), (1.0, 0.0)], (1.0, 1.0), (1.0, -1.0),
                                          [(1, 2, 0, 0, J), (1, 2, -1, -1, J), (1, 2, 0, -1, J), (1, 2, -1, 0, J)], (s, i, j) -> s == 1)

"""
16-site Heisenberg bilayer: two tilted √8×√8 layers (tilted8_square), basis s = (sublattice, layer): 1, 2 in layer 1, 3, 4 in
layer 2 above 1, 2; in-plane J, interlayer Jperp. Same structure and symmetry as the L×L bilayers (user 2026-11-23: 16-site
check of the bilayer, as for the other models). Point group: best_point_group → tbilayer_point_group (projected.jl).
"""
tbilayer16(; J = 1.0, Jperp = 1.0) =
    build_lattice("tbilayer 2x8 J=$J Jperp=$Jperp", 2, 2, 4, [(0.0, 0.0), (1.0, 0.0), (0.0, 0.0), (1.0, 0.0)], (1.0, 1.0), (1.0, -1.0),
                  [(1, 2, 0, 0, J), (1, 2, -1, -1, J), (1, 2, 0, -1, J), (1, 2, -1, 0, J),
                   (3, 4, 0, 0, J), (3, 4, -1, -1, J), (3, 4, 0, -1, J), (3, 4, -1, 0, J),
                   (1, 3, 0, 0, Jperp), (2, 4, 0, 0, Jperp)], (s, i, j) -> s in (1, 4))

"Square-lattice bilayer: basis s = layer (1, 2); in-plane J, interlayer Jperp."
bilayer(Lx, Ly = Lx; J = 1.0, Jperp = 1.0) =
    build_lattice("bilayer 2x$(Lx)x$(Ly) J=$J Jperp=$Jperp", Lx, Ly, 2, [(0.0, 0.0), (0.0, 0.0)], (1.0, 0.0), (0.0, 1.0),
                  [(1, 1, 1, 0, J), (1, 1, 0, 1, J), (2, 2, 1, 0, J), (2, 2, 0, 1, J), (1, 2, 0, 0, Jperp)],
                  (s, i, j) -> iseven(i + j + s))

"Columnar dimers: cell = horizontal dimer (a, b) with J1; J2 between dimers along x and on all vertical bonds."
columnar_dimer(Lx, Ly; J1 = 1.0, J2 = 0.5) =
    build_lattice("columnar dimer $(2Lx)x$(Ly) J1=$J1 J2=$J2", Lx, Ly, 2, [(0.0, 0.0), (1.0, 0.0)], (2.0, 0.0), (0.0, 1.0),
                  [(1, 2, 0, 0, J1), (2, 1, 1, 0, J2), (1, 1, 0, 1, J2), (2, 2, 0, 1, J2)],
                  (s, i, j) -> iseven(s + j))

"Two-leg ladder, L rungs, periodic along the legs: basis s = leg."
ladder(L; Jleg = 1.0, Jrung = 1.0) =
    build_lattice("ladder 2x$(L) Jleg=$Jleg Jrung=$Jrung", L, 1, 2, [(0.0, 0.0), (0.0, 1.0)], (1.0, 0.0), (0.0, 2.0),
                  [(1, 1, 1, 0, Jleg), (2, 2, 1, 0, Jleg), (1, 2, 0, 0, Jrung)],
                  (s, i, j) -> iseven(i + s))

"Collinear I: trimer a–b–c along x (J1), c to next a (J2), vertical J2 on a, b, c. Lx (cells) must be even."
collinear1(Lx, Ly; J1 = 1.0, J2 = 0.5) =
    build_lattice("collinear I $(3Lx)x$(Ly) J1=$J1 J2=$J2", Lx, Ly, 3, [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0)], (3.0, 0.0), (0.0, 1.0),
                  [(1, 2, 0, 0, J1), (2, 3, 0, 0, J1), (3, 1, 1, 0, J2), (1, 1, 0, 1, J2), (2, 2, 0, 1, J2), (3, 3, 0, 1, J2)],
                  (s, i, j) -> iseven(3(i - 1) + (s - 1) + j))

"Collinear II: as Collinear I but the vertical J2 bonds only on the middle site b."
collinear2(Lx, Ly; J1 = 1.0, J2 = 0.5) =
    build_lattice("collinear II $(3Lx)x$(Ly) J1=$J1 J2=$J2", Lx, Ly, 3, [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0)], (3.0, 0.0), (0.0, 1.0),
                  [(1, 2, 0, 0, J1), (2, 3, 0, 0, J1), (3, 1, 1, 0, J2), (2, 2, 0, 1, J2)],
                  (s, i, j) -> iseven(3(i - 1) + (s - 1) + j))

"Trimerized Lieb: b = corner, a = edge above b, c = edge right of b; J1 = a–b, b–c; J2 = c–b(i+1), a–b(j+1). Ferrimagnetic."
trimer_lieb(Lx, Ly; J1 = 1.0, J2 = 0.5) =
    build_lattice("trimer Lieb $(Lx)x$(Ly) J1=$J1 J2=$J2", Lx, Ly, 3, [(0.0, 1.0), (0.0, 0.0), (1.0, 0.0)], (2.0, 0.0), (0.0, 2.0),
                  [(1, 2, 0, 0, J1), (2, 3, 0, 0, J1), (3, 2, 1, 0, J2), (1, 2, 0, 1, J2)],
                  (s, i, j) -> s == 2)

"""
Trimerized hexagon (decorated honeycomb, Chang et al. Fig. 1(d1)/(e1)) as its square-like block lattice:
each block is a trimer a–b–c (J1); its end c joins the end a of the blocks at +a1 and +a2 (J2), so every
end site has one J1 and two J2 bonds and b only J1 (decorated honeycomb). The blocks form a bipartite
square lattice; ends of even blocks and middles of odd blocks are sublattice A.
"""
trimer_hexagon(Lx, Ly; J1 = 1.0, J2 = 0.5) =
    build_lattice("trimer hexagon $(Lx)x$(Ly) J1=$J1 J2=$J2", Lx, Ly, 3, [(-1.0, 0.0), (0.0, 0.0), (1.0, 0.0)],
                  (2.0, 1.0), (2.0, -1.0),
                  [(1, 2, 0, 0, J1), (2, 3, 0, 0, J1), (3, 1, 1, 0, J2), (3, 1, 0, 1, J2)],
                  (s, i, j) -> iseven(i + j) ⊻ (s == 2))

# ---------------------------------------------------------------- checks and exact tools
"Every bond joins the two Marshall sublattices (no frustration, Marshall sign rule exact)."
is_bipartite(l::Lattice) = all(l.A[p] != l.A[q] for (p, q) in l.bonds)

"Every translation maps bonds to bonds with the same coupling."
function translations_ok(l::Lattice)
    Jd = Dict(zip(l.bonds, l.J))
    for T in l.trans
        sort(T) == collect(1:l.N) || return false
        for ((p, q), Jb) in zip(l.bonds, l.J)
            get(Jd, minmax(T[p], T[q]), NaN) == Jb || return false
        end
    end
    return true
end

"H v on a dense 2^N vector for H = Σ_b J_b (XX+YY+ZZ) (bit q−1 = site q, 0 = up)."
function hmul_lattice(v::AbstractVector, l::Lattice)
    out = zeros(eltype(v), length(v))
    Threads.@threads for i in 0:length(v)-1
        acc = zero(eltype(v))
        @inbounds for ((a, b), Jb) in zip(l.bonds, l.J)
            if ((i >> (a - 1)) & 1) == ((i >> (b - 1)) & 1)
                acc += Jb * v[i + 1]
            else
                acc += -Jb * v[i + 1] + 2Jb * v[(i ⊻ ((1 << (a - 1)) | (1 << (b - 1)))) + 1]
            end
        end
        out[i + 1] = acc
    end
    return out
end

"""
    exact_ground_state(l; sz = 0, iters = 300) -> (E0, ψ)

Lanczos (full reorthogonalisation) in the S^z = sz sector of the full 2^N space, N ≤ ~22.
"""
function exact_ground_state(l::Lattice; sz = 0, iters = 300, tol = 1e-12, seed = 1)
    N = l.N; D = 1 << N
    nup = (N + 2sz) ÷ 2
    mask = [count_ones(i) == N - nup for i in 0:D-1]          # bit 1 = down
    rng = Random.Xoshiro(seed)
    q = [mask[i] ? randn(rng) : 0.0 for i in 1:D]; q ./= norm(q)
    V = Vector{Vector{Float64}}(); α = Float64[]; β = Float64[]; Eold = Inf
    E0 = 0.0; c = Float64[]
    for k in 1:iters
        push!(V, q)
        w = hmul_lattice(q, l)
        push!(α, dot(q, w))
        for u in V
            w .-= dot(u, w) .* u
        end
        b = norm(w)
        T = SymTridiagonal(α, β)
        ev = eigen(T); E0 = ev.values[1]; c = ev.vectors[:, 1]
        (abs(E0 - Eold) < tol || b < 1e-12) && break
        Eold = E0
        push!(β, b); q = w ./ b
    end
    ψ = zeros(D)
    for (k, u) in enumerate(V)
        k <= length(c) && (ψ .+= c[k] .* u)
    end
    return E0, ψ ./ norm(ψ)
end

"Fraction of |ψ|² whose sign disagrees with the Marshall rule (0 for an unfrustrated bipartite lattice)."
function marshall_violation(ψ, l::Lattice)
    s0 = 0.0; bad = 0.0; ref = 0
    for i in 0:length(ψ)-1
        abs(ψ[i + 1]) < 1e-12 && continue
        nupA = count(q -> l.A[q] && ((i >> (q - 1)) & 1 == 0), 1:l.N)
        sgn = sign(ψ[i + 1]) * (isodd(nupA) ? -1 : 1)
        ref == 0 && (ref = sgn)
        sgn != ref && (bad += ψ[i + 1]^2)
        s0 += ψ[i + 1]^2
    end
    return min(bad / s0, 1 - bad / s0)          # the sign of the first configuration may itself be the minority one
end

# ---------------------------------------------------------------- NQS hooks (need nqs_core.jl loaded first)
"""
    SymRBM(l::Lattice, F; σ0, rng)

Symmetric RBM on any lattice: F filters, each repeated over all unit-cell translations
(M = F · Lx·Ly hidden units, α = F / m). Hidden unit (f, τ) sees site q through the weight
w_f[T_τ⁻¹(q)], so ψ is invariant under every translation; a = b = 0 adds the spin flip.
"""
function SymRBM(l::Lattice, F::Int; σ0 = 0.05, rng = Random.default_rng(), T::Type = Float64)
    N = l.N; nT = length(l.trans)
    idx = Matrix{Int32}(undef, F * nT, N)
    for f in 1:F, (ti, T) in enumerate(l.trans)
        Tinv = invperm(T)
        for q in 1:N
            idx[(f - 1) * nT + ti, q] = (f - 1) * N + Tinv[q]
        end
    end
    return SymRBM(idx, randp(rng, F * N, σ0, T))
end

"""
    dimer_init!(sym, l; Jdimer = 1.0, ε = 1e-3, noise = 1.0) -> sym

Shastry–Sutherland (prior = :dimer): sets filters 1 and 2 of a SymRBM so that the projected state is the dimer-singlet
product, exact for J′/J ≲ 0.675. With zero biases ψ(σ) = (−1)^{#↓ on A} Π_h 2cosh(Σ_q W_hq σ_q); a hidden unit with
weight w on the two sites (a, b) of one dimer gives cosh(w(σ_a + σ_b)): 1 for antiparallel, cos(2|w|) for parallel at
w = i|w|. w = i(π/4)(1 − ε) suppresses parallel dimers by sin(πε/2) (ε = 0 would give exact zeros and divergent
tanh in the gradient). The dimer prior puts one site of every dimer in A, which gives the singlet signs. Filter 1
covers the dimer through site 1, filter 2 the dimer through site 2 (the two orientations); translations generate one
hidden unit per dimer. The other filters are multiplied by `noise` (0: the exact product, up to ε; 1: unchanged small
random filters, which keeps their gradients nonzero for training from this start). Dimer bonds: coupling `Jdimer`.
"""
function dimer_init!(sym, l::Lattice; Jdimer = 1.0, ε = 1e-3, noise = 1.0)
    occursin("prior=dimer", l.name) || error("dimer_init! needs shastry_sutherland with PRIOR=dimer")
    nd = count(J -> abs(J - Jdimer) < 1e-12, l.J); nd == l.N ÷ 2 || error("found $nd bonds with J = $Jdimer, expected N/2 dimers (J′ = J?)")
    N = l.N; F = length(sym.p) ÷ N; F >= 2 || error("dimer_init! needs at least 2 filters")
    sym.p .*= noise
    w = im * (π / 4) * (1 - ε)
    for (f, site) in ((1, 1), (2, 2))
        k = findfirst(k -> abs(l.J[k] - Jdimer) < 1e-12 && site in l.bonds[k], eachindex(l.bonds))
        a, b = l.bonds[k]; (l.A[a] ⊻ l.A[b]) || error("dimer ($a, $b) not split by the dimer prior")
        sym.p[(f - 1) * N + 1:f * N] .= 0; sym.p[(f - 1) * N + a] = w; sym.p[(f - 1) * N + b] = w
    end
    return sym
end

"An RBM evaluator sized for SymRBM(l, F): M = F · (number of cells), Marshall sign from the lattice."
rbm_for(l::Lattice, F::Int; T::Type = Float64) = RBM{T}(zeros(T, l.N), zeros(T, F * length(l.trans)), zeros(T, F * length(l.trans), l.N), copy(l.A))

# ---------------------------------------------------------------- cluster-job selection
"""
    lattice_from_env() -> Lattice or nothing

Lattice chosen by the environment (cluster jobs); `nothing` if LATTICE is unset (plain NX×NY square).
    LATTICE   square | bilayer | columnar_dimer | ladder | collinear1 | collinear2 | trimer_lieb | trimer_hexagon | j1j2 |
              shastry_sutherland (J1 = J dimer, J2 = J′ nearest neighbour, PRIOR = dimer | neel)
    LX, LY    unit cells (default NX, NY, then 4)
    J, JPERP              square / bilayer            (1, 1)
    J1, J2                dimer and trimer models     (1, 0.5)
    JLEG, JRUNG           ladder (LX rungs)           (1, 1)
"""
function lattice_from_env()
    name = lowercase(env_str("LATTICE", "")); isempty(name) && return nothing
    Lx = env_int("LX", env_int("NX", 4)); Ly = env_int("LY", env_int("NY", Lx))
    J1 = env_float("J1", 1.0); J2 = env_float("J2", 0.5)
    name == "square" ? (Lx == Ly || error("square needs LX == LY"); square(Lx; J = env_float("J", 1.0))) :
    name == "bilayer" ? bilayer(Lx, Ly; J = env_float("J", 1.0), Jperp = env_float("JPERP", 1.0)) :
    name == "tbilayer16" ? tbilayer16(; J = env_float("J", 1.0), Jperp = env_float("JPERP", 1.0)) :
    name == "columnar_dimer" ? columnar_dimer(Lx, Ly; J1 = J1, J2 = J2) :
    name == "ladder" ? ladder(Lx; Jleg = env_float("JLEG", 1.0), Jrung = env_float("JRUNG", 1.0)) :
    name == "collinear1" ? collinear1(Lx, Ly; J1 = J1, J2 = J2) :
    name == "collinear2" ? collinear2(Lx, Ly; J1 = J1, J2 = J2) :
    name == "trimer_lieb" ? trimer_lieb(Lx, Ly; J1 = J1, J2 = J2) :
    name == "trimer_hexagon" ? trimer_hexagon(Lx, Ly; J1 = J1, J2 = J2) :
    name == "j1j2" ? (Lx == Ly || error("j1j2 needs LX == LY"); j1j2_square(Lx; J1 = J1, J2 = J2)) :
    name == "triangular_aniso" ? triangular_aniso(Lx, Ly; J = J1, Jp = env_float("JP", 1.0), prior = Symbol(env_str("PRIOR", "neel"))) :
    name == "triangular" ? triangular(Lx, Ly; J = J1, prior = env_str("PRIOR", "none") == "120" ? :p120 : :none) :
    name == "honeycomb_j1j2" ? honeycomb_j1j2(Lx, Ly; J1 = J1, J2 = J2, prior = Symbol(env_str("PRIOR", "neel"))) :
    name == "kagome" ? kagome(Lx, Ly; J = J1, prior = Symbol(env_str("PRIOR", "none"))) :
    name == "shastry_sutherland" ? shastry_sutherland(Lx, Ly; J = J1, Jp = J2,          # PRIOR=auto: dimer below J′/J = 0.7
                                       prior = (pr = env_str("PRIOR", "auto"); pr == "auto" ? (J2 / J1 < 0.7 ? :dimer : :neel) : Symbol(pr))) :
    error("unknown LATTICE '$name'")
end

"Short file tag, e.g. bilayer_8x8_Jp1 (couplings other than 1 / 0.5 defaults are spelled out)."
function lattice_tag(l::Lattice)
    base = replace(split(l.name)[1] * (startswith(l.name, "trimer") || startswith(l.name, "collinear") ?
                   "_" * split(l.name)[2] : ""), " " => "_")
    tag = "$(base)_$(l.Lcell[1])x$(l.Lcell[2])"
    for (k, v) in (("J", "J"), ("Jperp", "Jp"), ("J1", "Jin"), ("J2", "Jout"), ("Jleg", "Jl"), ("Jrung", "Jr"))
        m = match(Regex("\\b$k=([0-9.eE+-]+)"), l.name); m === nothing || (tag *= "_$(v)$(m.captures[1])")
    end
    return tag
end

"Site geometry table (site, cell_i, cell_j, basis, x, y, A) for post-processing."
function write_geometry(path, l::Lattice)
    open(path, "w") do io
        println(io, "site,cell_i,cell_j,basis,x,y,A,a1x,a1y,a2x,a2y,Lx,Ly")
        for q in 1:l.N
            println(io, join((q, l.cell[q]..., l.basis[q], l.pos[q]..., Int(l.A[q]), l.a1..., l.a2..., l.Lcell...), ","))
        end
    end
end
