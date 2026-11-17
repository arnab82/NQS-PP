#=
pp_nqs_lib.jl -- PP-NQS on large square lattices (cluster pipeline).

Contracts the Pauli-propagated X_c(t) written by the PP-MPS build stage
(build_afm_xt_csv.jl -> xt_evolution_<nx>x<ny>_N<N>_cut<label>.csv) with an RBM ground
state, for every site j at once:

    C_j(t) = ⟨ψ| X_c(t) X_j |ψ⟩ = E_{σ~|ψ|²}[ Σ_S c_S ⟨σ|S X_j|ψ⟩ / ψ(σ) ]

Conventions are those of run_afm_coeff_clip_corr.jl, so results line up with PP-MPS:
    site(x, y) = snake_index(x, y, nx) (row y, column x), PBC bonds, H = Σ (XX + YY + ZZ)
    a CSV Pauli string has character q = site q ('I','X','Y','Z')
    spin σ_q = +1 for Z = +1 (up), Marshall sign (-1)^{#up on sublattice (x+y) even}

Per Pauli string S (flip set F = X∪Y sites, phase set Z∪Y sites, n_Y Y's):
    ⟨σ|S X_j|ψ⟩/ψ(σ) = c (−i)^{n_Y} Π_{q∈Z∪Y} σ_q · ψ(σ ⊕ F ⊕ j)/ψ(σ)
The phase factor does not depend on j, so per sample and flip group F:
    A_F(σ) = Σ_{S∈F} c (−i)^{n_Y} Π σ_q          (once)
    m_F    = Σ_{q∈F} σ_q; only |m_F| = 1 can be completed to S^z = 0 by one more flip j
    θ_F    = θ − 2 Σ_{q∈F} W[:,q] σ_q              (once)
    each admissible j (j∉F with σ_j = −m_F, or j∈F with σ_j = m_F) costs one O(M) update.
=#

# (loaded by PauliNQS.jl) include(joinpath(@__DIR__, "..", "nqs_core.jl"))
# (loaded by PauliNQS.jl) include(joinpath(@__DIR__, "lattices.jl"))

# ==========================================
# Lattice: identical to run_afm_coeff_clip_corr.jl (snake order, PBC)
# ==========================================

snake_index_pp(x::Int, y::Int, nx::Int) = iseven(y) ? x + y * nx + 1 : (nx - 1 - x) + y * nx + 1

function snake_coord_pp(site::Int, nx::Int)
    row = (site - 1) ÷ nx; pos = (site - 1) % nx
    return (iseven(row) ? pos : nx - 1 - pos), row
end

"Nearest-neighbour bonds of the nx×ny square lattice, in the order pauli_xx_yy_zz_square adds them."
function square_bonds(nx::Int, ny::Int; periodic::Bool = true)
    b = Tuple{Int,Int}[]
    for y in 0:ny-1, x in 0:nx-1
        s = snake_index_pp(x, y, nx)
        (x < nx - 1 || periodic) && push!(b, minmax(s, snake_index_pp(mod(x + 1, nx), y, nx)))
        (y < ny - 1 || periodic) && push!(b, minmax(s, snake_index_pp(x, mod(y + 1, ny), nx)))
    end
    return unique(b)
end

"Marshall sublattice A = {(x + y) even} (the Néel 'Up' sites of neel_state)."
square_sublattice(nx::Int, ny::Int) = [iseven(sum(snake_coord_pp(q, nx))) for q in 1:nx*ny]

# ==========================================
# Reading one time slice of the PP CSV into flip groups
# ==========================================

"""
All strings of X_c(t) that flip the same site set F, stored flat:
the k-th string has phase sites zsites[zoff[k]:zoff[k+1]-1] and coefficient c̃[k] = c (−i)^{n_Y}.
"""
struct FlipGroupPP
    flips::Vector{Int16}
    zsites::Vector{Int16}
    zoff::Vector{Int32}
    ct::Vector{ComplexF64}
end

function parse_coeff(tok::AbstractString)
    s = strip(tok)
    endswith(s, "i") || return ComplexF64(parse(Float64, s))
    return ComplexF64(parse(Complex{Float64}, replace(s, "i" => "im")))
end

"""
    read_time_slice(path, t; dt_tol) -> (groups, n_terms, t_found)

Stream the CSV row for time t (format of write_paulisum_csv_row: `t, P_1..P_n, c_1..c_n`)
straight into flip groups, without materialising the row as n separate strings.
"""
function read_time_slice(path::AbstractString, t::Real; dt_tol = 1e-6)
    open(path, "r") do io
        for line in eachline(io)
            comma = findfirst(',', line)
            comma === nothing && continue
            tl = tryparse(Float64, line[1:comma-1])
            (tl === nothing || abs(tl - t) > dt_tol) && continue
            nfields = count(==(','), line)            # = 2n
            iseven(nfields) || error("malformed row at t=$tl: $(nfields) separators")
            n = nfields ÷ 2
            gid = Dict{Vector{Int16},Int32}()
            flips = Vector{Vector{Int16}}()
            term_g = Vector{Int32}(undef, n)
            term_ny = Vector{Int8}(undef, n)
            zs = Vector{Vector{Int16}}(undef, n)
            ct = Vector{ComplexF64}(undef, n)
            k = 0
            for tok in eachsplit(SubString(line, comma + 1), ',')
                k += 1
                if k <= n                               # Pauli strings
                    F = Int16[]; Z = Int16[]; ny = 0
                    for (q, ch) in enumerate(tok)
                        if ch == 'X'
                            push!(F, q)
                        elseif ch == 'Y'
                            push!(F, q); push!(Z, q); ny += 1
                        elseif ch == 'Z'
                            push!(Z, q)
                        end
                    end
                    term_g[k] = get!(gid, F) do
                        push!(flips, F); Int32(length(flips))
                    end
                    term_ny[k] = ny; zs[k] = Z
                else                                    # coefficients, same order
                    j = k - n
                    ct[j] = parse_coeff(tok) * (-im)^term_ny[j]
                end
            end
            k == 2n || error("row at t=$tl has $k fields, expected $(2n)")
            groups = [FlipGroupPP(F, Int16[], Int32[1], ComplexF64[]) for F in flips]
            for j in 1:n
                grp = groups[term_g[j]]
                append!(grp.zsites, zs[j]); push!(grp.zoff, Int32(length(grp.zsites) + 1)); push!(grp.ct, ct[j])
            end
            return groups, n, tl
        end
        error("time $t not found in $path")
    end
end

"All times present in the CSV (first field of each row), without parsing the rows."
function csv_times(path::AbstractString)
    ts = Float64[]
    open(path, "r") do io
        for line in eachline(io)
            comma = findfirst(',', line)
            comma === nothing && continue
            t = tryparse(Float64, line[1:comma-1])
            t === nothing || push!(ts, t)
        end
    end
    return ts
end

# ==========================================
# The all-j kernel
# ==========================================

"""
Per-RBM tables for single-flip ratios without transcendental functions:
    cosh(θ − 2W_hj s)/cosh(θ) = Ch[h,j] − s · tanh(θ) · Sh[h,j],  Ch = cosh(2W), Sh = sinh(2W).
"""
struct FlipTables{T}
    Ch::Matrix{T}
    Sh::Matrix{T}
end
function FlipTables(r::RBM{T}) where {T}
    Ch = cosh.(2 .* r.W); Sh = sinh.(2 .* r.W)       # also exact for complex θ, W
    all(isfinite, Ch) && all(isfinite, Sh) ||
        error("RBM weights overflow the correlation ratio tables; the saved network is numerically unstable and must be retrained")
    return FlipTables{T}(Ch, Sh)
end

"""
    corr_all_j!(acc, r, tab, σ, θ, groups, θF, τ) -> acc

Adds, for one configuration σ (with cached θ = b + Wσ), the local values
⟨σ|X_c(t) X_j|ψ⟩/ψ(σ) for every site j into acc[j]. θF, τ are M-vector work buffers.
ychan = true measures Y_j instead of X_j (same flip, extra factor −i σ''_j); used for C^yy with W = Y_c(t).
"""
function corr_all_j!(acc::Vector{ComplexF64}, r::RBM{T}, tab::FlipTables{T}, σ, θ,
                     groups::Vector{FlipGroupPP}, θF::Vector{T}, τ::Vector{T}; ychan::Bool = false) where {T}
    N = length(σ); M = length(θ)
    Ch = tab.Ch; Sh = tab.Sh
    lc0 = zero(T)
    @inbounds for h in 1:M
        lc0 += lncosh(θ[h])
    end
    @inbounds for grp in groups
        F = grp.flips
        m = 0.0
        for q in F
            m += σ[q]
        end
        abs(m) == 1 || continue
        # A_F(σ) = Σ c̃ Π_{q∈Z∪Y} σ_q
        A = 0.0 + 0im
        zs = grp.zsites; zo = grp.zoff
        for k in eachindex(grp.ct)
            p = 1.0
            for e in zo[k]:zo[k+1]-1
                p *= σ[zs[e]]
            end
            A += grp.ct[k] * p
        end
        A == 0 && continue
        # flip F once: θF, log-ratio baseF, Marshall sign
        Δa = zero(T); sgnF = 1.0
        for h in 1:M
            θF[h] = θ[h]
        end
        for q in F
            sq = σ[q]
            Δa -= 2 * r.a[q] * sq
            r.A[q] && (sgnF = -sgnF)
            @simd for h in 1:M
                θF[h] -= 2 * r.W[h, q] * sq
            end
        end
        lcF = zero(T)
        for h in 1:M
            lcF += lncosh(θF[h]); τ[h] = tanh(θF[h])
        end
        baseF = Δa + lcF - lc0
        # one more flip j (j ∉ F with σ_j = −m) or an un-flip (j ∈ F with σ_j = m)
        for j in 1:N
            jinF = false
            for q in F
                q == j && (jinF = true; break)
            end
            sj = σ[j]
            if jinF
                sj == m || continue
                s = -sj                   # current spin after the F flips
            else
                sj == -m || continue
                s = sj
            end
            P = one(T)
            @simd for h in 1:M
                P *= Ch[h, j] - s * τ[h] * Sh[h, j]
            end
            if !(isfinite(P) && (T <: Real ? real(P) > 0 : P != 0))   # under/overflow guard: exact log-cosh path
                lc = zero(T)
                for h in 1:M
                    lc += lncosh(θF[h] - 2 * r.W[h, j] * s)
                end
                P = exp(lc - lcF)
            end
            sg = r.A[j] ? -sgnF : sgnF
            v = A * (sg * exp(baseF - 2 * r.a[j] * s) * P)
            acc[j] += ychan ? v * (-im * s) : v       # Y_j|ψ⟩: ⟨σ''|Y_j|ψ⟩ = −i σ''_j ψ(σ''⊕j), s = σ''_j
        end
    end
    return acc
end

"""
    corr_all_j_zz!(acc, r, σ, θ, groups, θF)

ZZ channel: adds ⟨σ|Z_c(t) Z_j|ψ⟩/ψ(σ) for every j. Z_j is diagonal, so with σ' = σ ⊕ F
    ⟨σ|S Z_j|ψ⟩/ψ(σ) = c (−i)^{n_Y} Π_{q∈Z∪Y} σ_q · σ'_j · ψ(σ')/ψ(σ):
one ratio per flip group (only S^z-conserving F, Σ_{q∈F} σ_q = 0), then one multiply per site.
prune_sz = false keeps every flip group (models without S^z conservation, e.g. the transverse-field Ising model).
"""
function corr_all_j_zz!(acc::Vector{ComplexF64}, r::RBM{T}, σ, θ, groups::Vector{FlipGroupPP},
                        θF::Vector{T}; prune_sz::Bool = true, jas::Union{Nothing,AbstractMatrix} = nothing,
                        hJ::Union{Nothing,AbstractVector} = nothing) where {T}
    N = length(σ); M = length(θ)
    lc0 = zero(T)
    @inbounds for h in 1:M
        lc0 += lncosh(θ[h])
    end
    @inbounds for grp in groups
        F = grp.flips
        m = 0.0
        for q in F
            m += σ[q]
        end
        (prune_sz && m != 0) && continue
        A = 0.0 + 0im
        zs = grp.zsites; zo = grp.zoff
        for k in eachindex(grp.ct)
            p = 1.0
            for e in zo[k]:zo[k+1]-1
                p *= σ[zs[e]]
            end
            A += grp.ct[k] * p
        end
        A == 0 && continue
        if isempty(F)
            ρ = one(T)
        else
            Δa = zero(T); sg = 1.0
            for h in 1:M
                θF[h] = θ[h]
            end
            for q in F
                sq = σ[q]; Δa -= 2 * r.a[q] * sq; r.A[q] && (sg = -sg)
                @simd for h in 1:M
                    θF[h] -= 2 * r.W[h, q] * sq
                end
            end
            lcF = zero(T)
            for k in 1:M
                lcF += lncosh(θF[k])
            end
            jas === nothing || (Δa += jastrow_logratio(jas, σ, F, hJ))
            ρ = sg * exp(Δa + lcF - lc0)
        end
        Aρ = A * ρ
        for j in 1:N
            acc[j] += Aρ * σ[j]
        end
        for q in F                        # σ'_j = −σ_j on the flipped sites
            acc[q] -= 2 * Aρ * σ[q]
        end
    end
    return acc
end

"""
    jastrow_logratio(V, σ, F, h = nothing) -> Δ log J

Two-body Jastrow J(σ) = exp(½ Σ_{i≠j} V_ij σ_i σ_j) (V symmetric, V_ii = 0). Flipping the set F changes the sign of
every pair with exactly one site in F, so Δ log J = −2 Σ_{q∈F} σ_q (h_q − Σ_{q'∈F} V_qq' σ_q') with h = V σ.
h = nothing computes h_q on the fly (O(N) per flipped site; used for single flips in the sampler).
"""
function jastrow_logratio(V::AbstractMatrix, σ, F, h::Union{Nothing,AbstractVector} = nothing)
    Δ = 0.0
    @inbounds for q in F
        hq = 0.0
        if h === nothing
            @simd for j in eachindex(σ)
                hq += V[j, q] * σ[j]
            end
        else
            hq = h[q]
        end
        for q2 in F
            hq -= V[q2, q] * σ[q2]
        end
        Δ -= 2 * σ[q] * hq
    end
    return Δ
end

"""
    estimate_corr_all_j(r, σs, groups) -> (mean::Vector{ComplexF64}, sd_re, sd_im)

Threaded over samples; returns the per-site mean and per-sample standard deviations of the
real and imaginary parts (error of the mean = sd/√Ns).
jas = V (N×N) multiplies ψ by the two-body Jastrow exp(½ σᵀVσ) (TFIM; only the :zz channel).
"""
function estimate_corr_all_j(r::RBM{T}, σs::AbstractMatrix, groups::Vector{FlipGroupPP};
                             tab::FlipTables{T} = FlipTables(r), channel::Symbol = :xx, prune_sz::Bool = true,
                             jas::Union{Nothing,AbstractMatrix} = nothing) where {T}
    channel in (:xx, :yy, :zz) || error("channel must be :xx (X_c(t) X_j), :yy (Y_c(t) Y_j) or :zz (Z_c(t) Z_j)")
    prune_sz || channel === :zz || error("prune_sz = false is only implemented for the :zz channel")
    jas === nothing || channel === :zz || error("the Jastrow factor is only implemented for the :zz channel")
    N, Ns = size(σs); M = length(r.b)
    nt = Threads.nthreads()
    S1 = [zeros(ComplexF64, N) for _ in 1:nt]
    S2r = [zeros(N) for _ in 1:nt]; S2i = [zeros(N) for _ in 1:nt]
    bufs = [zeros(T, M) for _ in 1:nt]; taus = [zeros(T, M) for _ in 1:nt]
    accs = [zeros(ComplexF64, N) for _ in 1:nt]
    hs = [zeros(N) for _ in 1:nt]
    Threads.@threads :static for s in 1:Ns
        tid = Threads.threadid()
        σ = σs[:, s]; θ = theta(r, σ)
        acc = accs[tid]; fill!(acc, 0)
        hJ = jas === nothing ? nothing : mul!(hs[tid], jas, σ)
        channel !== :zz ? corr_all_j!(acc, r, tab, σ, θ, groups, bufs[tid], taus[tid]; ychan = channel === :yy) :
                          corr_all_j_zz!(acc, r, σ, θ, groups, bufs[tid]; prune_sz = prune_sz, jas = jas, hJ = hJ)
        all(isfinite, acc) || error("non-finite local correlation estimator; the RBM is numerically unstable and must be retrained")
        S1[tid] .+= acc; S2r[tid] .+= real.(acc) .^ 2; S2i[tid] .+= imag.(acc) .^ 2
    end
    μ = sum(S1) ./ Ns
    sdr = sqrt.(max.(sum(S2r) ./ Ns .- real.(μ) .^ 2, 0.0))
    sdi = sqrt.(max.(sum(S2i) ./ Ns .- imag.(μ) .^ 2, 0.0))
    return μ, sdr, sdi
end

# ==========================================
# Small env/IO helpers in the style of the PP-MPS scripts
# ==========================================

env_int(name, d) = haskey(ENV, name) && !isempty(strip(ENV[name])) ? parse(Int, ENV[name]) : d
env_float(name, d) = haskey(ENV, name) && !isempty(strip(ENV[name])) ? parse(Float64, ENV[name]) : d
env_str(name, d) = haskey(ENV, name) && !isempty(strip(ENV[name])) ? String(strip(ENV[name])) : d
env_bool(name, d) = lowercase(env_str(name, d ? "1" : "0")) in ("1", "true", "yes", "y", "on")

"Contiguous chunk `id` of `n_chunks` over 1:nitems (same split as chunk_indices in PP-MPS)."
function chunk_range(nitems::Int, id::Int, n_chunks::Int)
    base, extra = divrem(nitems, n_chunks)
    lo = (id - 1) * base + min(id - 1, extra) + 1
    return lo:(lo + base - 1 + (id <= extra ? 1 : 0))
end
