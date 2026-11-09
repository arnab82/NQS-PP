#=
nqs_core.jl
-----------------------------------------------
Minimal neural-quantum-state (NQS) toolkit, written from scratch so every
piece is visible: a restricted-Boltzmann-machine (RBM) wavefunction,
Metropolis sampling in the Sz = 0 sector, local energies, stochastic
reconfiguration (SR), and the local Pauli-string estimator that a later
PP-NQS contraction needs. See NQS/README.md for the walkthrough.

Conventions are identical to Correlations/correction_study/pp_corr_correction.jl
(and therefore to PauliOperators and the DMRG vector psi_4x4_pbc.bin):

    qubit q        = bit q-1 of the basis index i
    bit 0          = Z = +1 = spin up        ->  σ_q = +1
    bit 1          = Z = -1 = spin down      ->  σ_q = -1
    S(z,x)|i⟩      = i^{pc(x&z)} (-1)^{pc(i&z)} |i ⊻ x⟩
    H              = J Σ_<ab> (X_aX_b + Y_aY_b + Z_aZ_b)
=#

using LinearAlgebra
using Random
using Printf

# ==========================================
# Lattice (same snake map as TDVP/dmrg_2dHeis.jl)
# ==========================================

snake(i, j, Ly) = (i * Ly + ((i % 2 == 0) ? j : Ly - 1 - j)) + 1

function heisenberg_bonds(Lx, Ly; pbc = true)
    b = Tuple{Int,Int}[]
    for i in 0:Lx-1, j in 0:Ly-1
        q1 = snake(i, j, Ly)
        (j + 1 < Ly || pbc) && push!(b, minmax(q1, snake(i, (j + 1) % Ly, Ly)))
        (i + 1 < Lx || pbc) && push!(b, minmax(q1, snake((i + 1) % Lx, j, Ly)))
    end
    return unique(b)
end

"Sublattice-A indicator per qubit (checkerboard (i+j) even), used for the Marshall sign."
function sublattice_A(Lx, Ly)
    A = zeros(Bool, Lx * Ly)
    for i in 0:Lx-1, j in 0:Ly-1
        A[snake(i, j, Ly)] = iseven(i + j)
    end
    return A
end

# ==========================================
# Configurations <-> basis index
# ==========================================

index_of(σ) = sum((σ[q] < 0 ? 1 : 0) << (q - 1) for q in eachindex(σ))
config_of(i, N) = [((i >> (q - 1)) & 1) == 1 ? -1.0 : 1.0 for q in 1:N]

"All basis indices with Σσ = 0 (the sector the Heisenberg ground state lives in)."
sector_indices(N) = [i for i in 0:(1 << N)-1 if count_ones(i) == N ÷ 2]

# ==========================================
# RBM wavefunction
#   ψ(σ) = sign(σ) · exp(a·σ) · Π_j cosh(θ_j),   θ = b + Wσ
# Two flavours, chosen by the parameter type T:
#   RBM{Float64}     real parameters + a fixed sign(σ); with the Marshall rule
#                    sign(σ) = (-1)^{#up spins on A}, which is exact for this model
#   RBM{ComplexF64}  complex parameters: the network learns the phases itself, and
#                    sign(σ) = +1 (pass A = all false)
# Amplitudes outside the Sz = 0 sector are defined to be exactly zero.
# ==========================================

mutable struct RBM{T<:Union{Float64,ComplexF64}}
    a::Vector{T}             # visible bias   (N)
    b::Vector{T}             # hidden bias    (M)
    W::Matrix{T}             # weights        (M × N)
    A::Vector{Bool}          # Marshall sublattice (all false = no sign rule)
end

function RBM(N::Int, α::Int, A::Vector{Bool}; σ0 = 0.01, rng = Random.default_rng(), T::Type = Float64)
    M = α * N
    rnd(dims...) = T <: Complex ? σ0 .* complex.(randn(rng, dims...), randn(rng, dims...)) : σ0 .* randn(rng, dims...)
    return RBM{T}(rnd(N), rnd(M), rnd(M, N), A)
end

nvisible(r::RBM) = length(r.a)
nparams(r::RBM) = length(r.a) + length(r.b) + length(r.W)
getparams(r::RBM) = vcat(r.a, r.b, vec(r.W))

function setparams!(r::RBM, p::AbstractVector)
    N = length(r.a); M = length(r.b)
    r.a .= @view p[1:N]
    r.b .= @view p[N+1:N+M]
    r.W .= reshape(@view(p[N+M+1:end]), M, N)
    return r
end

"Overflow-safe log(cosh(x)); for complex z the branch of the log is irrelevant (only exp of differences is used)."
@inline lncosh(x::Real) = abs(x) + log1p(exp(-2abs(x))) - log(2.0)
@inline function lncosh(z::Complex)
    w = real(z) >= 0 ? z : -z                  # cosh is even
    return w + log1p(exp(-2w)) - log(2.0)
end

theta(r::RBM, σ) = r.b .+ r.W * σ

"log ψ(σ) without the fixed sign (unnormalised; complex for RBM{ComplexF64})."
logpsi(r::RBM, σ, θ = theta(r, σ)) = sum(r.a[q] * σ[q] for q in eachindex(σ)) + sum(lncosh, θ)

"log|ψ(σ)|."
logabs(r::RBM, σ, θ = theta(r, σ)) = real(logpsi(r, σ, θ))

"Marshall sign (-1)^{#up on A}."
marshall(r::RBM, σ) = isodd(count(q -> r.A[q] && σ[q] > 0, eachindex(σ))) ? -1.0 : 1.0

"Signed unnormalised amplitude; zero outside Sz = 0."
amplitude(r::RBM{T}, σ) where {T} = sum(σ) == 0 ? marshall(r, σ) * exp(logpsi(r, σ)) : zero(T)

"File stem used by the scripts for a trained model."
rbm_tag(α; marshall = true, complex = false) =
    "rbm_4x4_alpha$(α)" * (complex ? "_complex" : "") * (marshall ? "" : "_nosign")

"Load parameters saved by 02_vmc_ground_state.jl."
function load_rbm(dir, Lx, Ly, α; marshall = true, complex = false)
    N = Lx * Ly
    r = RBM(N, α, marshall ? sublattice_A(Lx, Ly) : zeros(Bool, N); T = complex ? ComplexF64 : Float64)
    p = Vector{complex ? ComplexF64 : Float64}(undef, nparams(r))
    read!(joinpath(dir, rbm_tag(α; marshall = marshall, complex = complex) * ".bin"), p)
    return setparams!(r, p)
end

"""
    ratio(r, σ, θ, flips) -> ψ(σ') / ψ(σ)

σ' is σ with the sites in `flips` flipped. Uses the cached θ = b + Wσ, so the cost
is O(M·|flips|) instead of a full O(M·N) forward pass. This one function is the
workhorse of everything below: local energies, Metropolis moves and Pauli strings.
"""
function ratio_logsign(r::RBM{T}, σ, θ, flips) where {T}
    m = 0.0
    @inbounds for q in flips
        m += σ[q]
    end
    m == 0 || return T(-Inf), 1.0               # σ' leaves the Sz = 0 sector
    Δ = zero(T); sgn = 1.0
    @inbounds for q in flips
        Δ -= 2r.a[q] * σ[q]
        r.A[q] && (sgn = -sgn)                 # each flip on A changes #up_A by ±1
    end
    @inbounds for j in eachindex(θ)
        t = θ[j]
        for q in flips
            t -= 2r.W[j, q] * σ[q]
        end
        Δ += lncosh(t) - lncosh(θ[j])
    end
    return Δ, sgn
end

function ratio(r::RBM{T}, σ, θ, flips) where {T}
    Δ, sgn = ratio_logsign(r, σ, θ, flips)
    return sgn * exp(Δ)
end

logabsratio(r::RBM, σ, θ, flips) = real(first(ratio_logsign(r, σ, θ, flips)))

"Apply the flips to (σ, θ) in place after an accepted move."
function flip!(r::RBM, σ, θ, flips)
    @inbounds for q in flips
        θ .-= 2σ[q] .* @view(r.W[:, q])
        σ[q] = -σ[q]
    end
    return σ, θ
end

"""
    logderivs!(O, r, σ, θ)

O_k(σ) = ∂ log ψ(σ) / ∂p_k, in the parameter order of `getparams`:
    ∂a_q = σ_q,   ∂b_j = tanh θ_j,   ∂W_jq = tanh θ_j · σ_q.
The Marshall sign does not depend on the parameters, so it drops out. For complex
parameters these are holomorphic derivatives (log ψ is analytic in a, b, W).
"""
function logderivs!(O::AbstractVector, r::RBM, σ, θ)
    N = length(r.a); M = length(r.b)
    t = tanh.(θ)
    O[1:N] .= σ
    O[N+1:N+M] .= t
    O[N+M+1:end] .= vec(t * σ')
    return O
end

# ==========================================
# Metropolis sampling of |ψ|² inside Sz = 0
# Move: exchange a random up spin with a random down spin (conserves Sz).
# ==========================================

function random_sector_config(N, rng)
    σ = vcat(ones(N ÷ 2), -ones(N ÷ 2))
    return shuffle(rng, σ)
end

"""
    sample(r, nsamples; nchains, nburn, thin, rng) -> Matrix N × nsamples

Independent Markov chains (threaded); each chain thermalises for `nburn` sweeps,
then records one configuration every `thin` sweeps. One sweep = N proposed moves.
"""
function sample(r::RBM, nsamples::Int; nchains::Int = 16, nburn::Int = 50, thin::Int = 1,
                rng::AbstractRNG = Random.default_rng())
    N = nvisible(r)
    per = cld(nsamples, nchains)
    out = Matrix{Float64}(undef, N, per * nchains)
    seeds = rand(rng, UInt64, nchains)
    acc = zeros(Int, nchains)
    Threads.@threads for c in 1:nchains
        crng = Xoshiro(seeds[c])
        σ = random_sector_config(N, crng); θ = theta(r, σ)
        ups = findall(>(0), σ); dns = findall(<(0), σ)
        for s in 1:(nburn + per * thin)
            for _ in 1:N
                iu = rand(crng, eachindex(ups)); id = rand(crng, eachindex(dns))
                flips = (ups[iu], dns[id])
                # Compare in log space.  Computing abs2(exp(Δ)) overflows for a
                # finite but temporarily sharp RBM and can turn a recoverable VMC
                # iteration into NaN parameters.
                logacc = 2logabsratio(r, σ, θ, flips)
                if !isnan(logacc) && log(rand(crng)) < min(0.0, logacc)
                    flip!(r, σ, θ, flips)
                    ups[iu], dns[id] = flips[2], flips[1]
                    acc[c] += 1
                end
            end
            if s > nburn && (s - nburn) % thin == 0
                out[:, (c - 1) * per + (s - nburn) ÷ thin] .= σ
            end
        end
    end
    return out[:, 1:nsamples], sum(acc) / (nchains * (nburn + per * thin) * N)
end

# ==========================================
# Local energy for H = J Σ_<ab> (XX + YY + ZZ)
#   ZZ is diagonal: +1 if σ_a = σ_b, else -1
#   (XX + YY)|↑↓⟩ = 2|↓↑⟩, so an antiparallel bond adds 2 ψ(σ')/ψ(σ)
# ==========================================

"Local energy with a coupling per bond: H = Σ_b J_b (XX + YY + ZZ)_b."
function local_energy(r::RBM{T}, σ, θ, bonds, Js::AbstractVector) where {T}
    e = zero(T)
    @inbounds for k in eachindex(bonds)
        a, b = bonds[k]; J = Js[k]
        if σ[a] == σ[b]
            e += J
        else
            e += -J + 2J * ratio(r, σ, θ, (a, b))
        end
    end
    return e
end

function local_energy(r::RBM{T}, σ, θ, bonds; J = 1.0) where {T}
    e = zero(T)
    for (a, b) in bonds
        if σ[a] == σ[b]
            e += J
        else
            e += -J + 2J * ratio(r, σ, θ, (a, b))
        end
    end
    return e
end

"""
    s2_local(r, σ, θ) -> ⟨σ|S²_tot|ψ⟩ / ψ(σ)     (spin units, S = σ/2; σ in the S^z = 0 sector)

S²_tot = Σ_ij S_i·S_j = 3N/4 + 2 Σ_{i<j} [S^z_i S^z_j + ½(S^+_i S^-_j + S^-_i S^+_j)].
With Σ_q σ_q = 0 the S^z part is the constant −N/4, so
    S²_loc(σ) = N/2 + Σ_{i<j, σ_i ≠ σ_j} ψ(σ with i, j flipped) / ψ(σ)
(two spins: singlet 1 − 1 = 0, triplet 1 + 1 = 2). (N/2)² ratios per sample, each O(M).
npairs > 0: unbiased estimate from npairs random (up, down) pairs, rescaled by (N/2)²/npairs (same mean, more noise).
"""
function s2_local(r::RBM{T}, σ, θ; npairs::Int = 0, rng = Random.default_rng()) where {T}
    N = length(σ); s = T(N / 2)
    if npairs <= 0                                   # exact: all (N/2)² antiparallel pairs
        @inbounds for i in 1:N-1, j in i+1:N
            σ[i] != σ[j] && (s += ratio(r, σ, θ, (i, j)))
        end
        return s
    end
    # unbiased pair sampling: every antiparallel pair is (up site, down site); draw npairs of the nu·nd pairs uniformly
    up = findall(>(0), σ); dn = findall(<(0), σ); nu, nd = length(up), length(dn)
    acc = zero(T)
    @inbounds for _ in 1:npairs
        acc += ratio(r, σ, θ, (up[rand(rng, 1:nu)], dn[rand(rng, 1:nd)]))
    end
    return s + acc * T(nu * nd / npairs)
end

# ==========================================
# Stochastic reconfiguration (natural-gradient VMC)
#   S_kl = ⟨O_k* O_l⟩ − ⟨O_k*⟩⟨O_l⟩,   F_k = ⟨O_k* E_loc⟩ − ⟨O_k*⟩⟨E_loc⟩
#   p ← p − η (S + ε·1)^{-1} F
# For real ψ (Marshall sign) the conjugations do nothing. For a complex RBM, E_loc is
# complex sample by sample (its mean is real up to noise) and the phases are learned
# through the imaginary parts of the parameters.
# ==========================================

"""
    sr_step!(r, bonds; nsamples, η, diag_shift, rng, s2_lambda = 0, measure_s2 = false) -> (E, σE, varE, acceptance, ⟨S²⟩, σS²)

s2_lambda > 0 minimises ⟨H⟩ + λ⟨S²_tot⟩ (spin penalty against triplet contamination); E is always the bare ⟨H⟩.
⟨S²⟩ is NaN unless s2_lambda ≠ 0 or measure_s2.

One SR iteration: sample, build S and F from the samples, take a natural-gradient step.
"""
function sr_step!(r::RBM{T}, bonds; nsamples = 2000, η = 0.05, diag_shift = 1e-3,
                  nchains = 16, rng = Random.default_rng(), minsr = false, nburn = 50, thin = 1,
                  sym = nothing, couplings = nothing, max_step = Inf, s2_lambda = 0.0, measure_s2 = false, s2_pairs = 0,
                  s2_subset = 0) where {T}
    σs, acc = sample(r, nsamples; nchains = nchains, nburn = nburn, thin = thin, rng = rng)
    Ns = size(σs, 2); P = sym === nothing ? nparams(r) : length(sym.p)
    E = Vector{T}(undef, Ns)
    O = Matrix{T}(undef, P, Ns)
    want_s2 = s2_lambda != 0 || measure_s2
    S2 = want_s2 ? zeros(T, Ns) : T[]
    # S² on a random subset of m samples (exact all-pairs value per sample); the penalty force is reweighted by Ns/m: unbiased
    m = want_s2 && 0 < s2_subset < Ns ? s2_subset : Ns
    insub = falses(Ns); insub[m == Ns ? (1:Ns) : randperm(rng, Ns)[1:m]] .= true
    Threads.@threads for s in 1:Ns
        σ = σs[:, s]; θ = theta(r, σ)
        E[s] = couplings === nothing ? local_energy(r, σ, θ, bonds) : local_energy(r, σ, θ, bonds, couplings)
        want_s2 && insub[s] && (S2[s] = s2_local(r, σ, θ; npairs = s2_pairs))
        sym === nothing ? logderivs!(@view(O[:, s]), r, σ, θ) : sym_logderivs!(@view(O[:, s]), sym, σ, θ)
    end
    all(isfinite, E) || throw(DomainError(:local_energy, "non-finite local energies; reject this RBM step"))
    want_s2 && !all(isfinite, S2) && throw(DomainError(:s2_local, "non-finite S² local values; reject this RBM step"))
    # spin penalty: minimise ⟨H⟩ + λ⟨S²_tot⟩ (λ in the units of H). The force uses G = E_loc + λ (Ns/m) 1[s ∈ subset] (S²_loc − S̄²)
    # (= E_loc + λ S²_loc up to a constant when m = Ns); E is reported bare.
    S2m = want_s2 ? sum(S2[insub]) / m : zero(T)
    G = s2_lambda != 0 ? E .+ (s2_lambda * Ns / m) .* (insub .* (S2 .- S2m)) : E
    s2m = want_s2 ? real(S2m) : NaN
    s2e = want_s2 ? sqrt(sum(abs2, S2[insub] .- S2m) / m / m) : NaN
    all(isfinite, O) || throw(DomainError(:log_derivatives, "non-finite log derivatives; reject this RBM step"))
    if sym !== nothing           # same SR / minSR algebra, in the space of the shared filter weights
        Ē = sum(E) / Ns; Ḡ = sum(G) / Ns
        Oc = O .- sum(O; dims = 2) ./ Ns
        if minsr
            Tm = (transpose(Oc) * conj.(Oc)) ./ Ns
            Tm[diagind(Tm)] .+= diag_shift
            δ = conj.(Oc) * (cholesky(Hermitian(Tm)) \ ((G .- Ḡ) ./ Ns))
        else
            S = conj.(Oc * Oc') ./ Ns; S[diagind(S)] .+= diag_shift
            δ = cholesky(Hermitian(S)) \ ((conj.(Oc) * (G .- Ḡ)) ./ Ns)
        end
        step = η .* (eltype(sym.p) <: Real ? real.(δ) : δ)
        all(isfinite, step) || throw(DomainError(:minsr_step, "non-finite minSR update; reject this RBM step"))
        (ns = norm(step)) > max_step && (step .*= max_step / ns)     # trust region: no single wild update
        sym.p .-= step
        expand!(r, sym)
        varE = sum(abs2, E .- Ē) / Ns
        return real(Ē), sqrt(varE / Ns), varE, acc, s2m, s2e
    end
    Ē = sum(E) / Ns; Ḡ = sum(G) / Ns
    Oc = O .- sum(O; dims = 2) ./ Ns
    if minsr
        # minSR (Chen & Heyl 2024): with O_sk = Oc[k,s]/√Ns and ε_s = (E_s − Ē)/√Ns, the SR
        # equation S δ = F is S = O†O, F = O†ε, and its minimum-norm solution is
        # δ = O† (O O† + ε𝟙)⁻¹ ε: an Ns × Ns solve instead of P × P (P ≫ Ns for large lattices).
        Tm = (transpose(Oc) * conj.(Oc)) ./ Ns
        Tm[diagind(Tm)] .+= diag_shift
        δ = (conj.(Oc) * (cholesky(Hermitian(Tm)) \ ((G .- Ḡ) ./ Ns)))
        step = η .* δ; (ns = norm(step)) > max_step && (step .*= max_step / ns)
        all(isfinite, step) || throw(DomainError(:minsr_step, "non-finite minSR update; reject this RBM step"))
        setparams!(r, getparams(r) .- step)
        varE = sum(abs2, E .- Ē) / Ns
        return real(Ē), sqrt(varE / Ns), varE, acc, s2m, s2e
    end
    S = conj.(Oc * Oc') ./ Ns
    F = (conj.(Oc) * (G .- Ḡ)) ./ Ns
    S[diagind(S)] .+= diag_shift
    δ = cholesky(Hermitian(S)) \ F
    step = η .* δ; (ns = norm(step)) > max_step && (step .*= max_step / ns)
    all(isfinite, step) || throw(DomainError(:sr_step, "non-finite SR update; reject this RBM step"))
    setparams!(r, getparams(r) .- step)
    varE = sum(abs2, E .- Ē) / Ns
    return real(Ē), sqrt(varE / Ns), varE, acc, s2m, s2e
end

# ==========================================
# Translation- and spin-flip-symmetric RBM (feature sharing)
#
#   α filters w_f over displacements d; hidden unit (f, τ) sees the lattice shifted by τ:
#       W[(f,τ), q] = w_f[ d(q − τ) ],   a = 0,  b = 0
#   -> ψ is exactly invariant under all Lx·Ly translations, and (cosh even, a = b = 0) under
#      the global spin flip up to the constant Marshall factor (−1)^{|A|}.
#   Parameters: α·N instead of N + αN + αN², so α = 8–16 is cheap. The dense RBM struct is
#   kept as the evaluator (sampling, local energy, ratios, the cluster kernel all unchanged);
#   only the gradient is contracted onto the shared weights.
# ==========================================

struct SymRBM{T<:Union{Float64,ComplexF64}}
    idx::Matrix{Int32}       # M × N: entry W[h, q] = p[idx[h, q]]
    p::Vector{T}             # α·N shared filter weights (complex: the filters also learn sign corrections)
end
SymRBM(idx::Matrix{Int32}, p::Vector{T}) where {T} = SymRBM{T}(idx, p)
"Random filter weights of type T (complex: real and imaginary parts each with scale σ0)."
randp(rng, n, σ0, T) = T <: Complex ? σ0 .* complex.(randn(rng, n), randn(rng, n)) : σ0 .* randn(rng, n)

"""
    SymRBM(coords, Lx, Ly, α; σ0, rng)

`coords[q] = (x, y)` lattice coordinates of site q (0-based), periodic Lx × Ly.
Hidden units are ordered (f, τ) with τ running over the N translations.
"""
function SymRBM(coords::Vector{Tuple{Int,Int}}, Lx::Int, Ly::Int, α::Int; σ0 = 0.01, rng = Random.default_rng(), T::Type = Float64)
    N = Lx * Ly
    idx = Matrix{Int32}(undef, α * N, N)
    for f in 1:α, (ti, (tx, ty)) in enumerate(coords), (q, (x, y)) in enumerate(coords)
        d = mod(x - tx, Lx) + Lx * mod(y - ty, Ly) + 1
        idx[(f - 1) * N + ti, q] = (f - 1) * N + d
    end
    return SymRBM(idx, randp(rng, α * N, σ0, T))
end

"""
Fixed visible-bias prior (complex RBMs): a_q set by `expand!` instead of zero, e.g. the 120° three-sublattice phase
of the triangular lattice, ψ ∝ exp(i Σ_q φ_q n↓_q) ⇔ a_q = −i φ_q/2 (`phase_prior` in lattices.jl). It is not trained;
it is saved with the dense parameters (.bin), so every consumer of the .bin applies it.
"""
const VPRIOR = Ref{Union{Nothing,Vector{ComplexF64}}}(nothing)

"Write the shared weights into the dense RBM evaluator (hidden biases zero; visible biases zero or VPRIOR)."
function expand!(r::RBM{T}, s::SymRBM{T}) where {T}
    fill!(r.a, 0); fill!(r.b, 0)
    if VPRIOR[] !== nothing
        T <: Complex || error("a phase prior (VPRIOR) needs a complex RBM (COMPLEX=1)")
        length(VPRIOR[]) == length(r.a) || error("VPRIOR has $(length(VPRIOR[])) sites, the RBM $(length(r.a))")
        r.a .= VPRIOR[]
    end
    @inbounds for q in axes(s.idx, 2), h in axes(s.idx, 1)
        r.W[h, q] = s.p[s.idx[h, q]]
    end
    return r
end

"∂ log ψ / ∂ p_k = Σ_{(h,q): idx = k} tanh(θ_h) σ_q."
function sym_logderivs!(O::AbstractVector, s::SymRBM, σ, θ)
    fill!(O, 0)
    t = tanh.(θ)
    @inbounds for q in axes(s.idx, 2)
        σq = σ[q]
        for h in axes(s.idx, 1)
            O[s.idx[h, q]] += t[h] * σq
        end
    end
    return O
end

# ==========================================
# Exact (full-enumeration) helpers -- only for validation on small systems
# ==========================================

"Normalised RBM vector over the full 2^N basis (zero outside Sz = 0)."
function rbm_vector(r::RBM{T}) where {T}
    N = nvisible(r)
    v = zeros(T, 1 << N)
    idx = sector_indices(N)
    logs = [logpsi(r, config_of(i, N)) for i in idx]
    shift = maximum(real, logs)
    for (k, i) in enumerate(idx)
        v[i + 1] = marshall(r, config_of(i, N)) * exp(logs[k] - shift)
    end
    return v ./ norm(v)
end

"H v for H = J Σ (XX + YY + ZZ) on a dense vector (same as hmul in pp_corr_correction.jl)."
function hmul_dense(v::AbstractVector, bonds; J = 1.0)
    out = zeros(eltype(v), length(v))
    for i in 0:length(v)-1
        acc = zero(eltype(v))
        for (a, b) in bonds
            if ((i >> (a - 1)) & 1) == ((i >> (b - 1)) & 1)
                acc += J * v[i + 1]
            else
                acc += -J * v[i + 1] + 2J * v[(i ⊻ ((1 << (a - 1)) | (1 << (b - 1)))) + 1]
            end
        end
        out[i + 1] = acc
    end
    return out
end

# ==========================================
# Pauli strings on an NQS: the local estimator
#
#   ⟨ψ|O|ψ⟩ = E_{σ~|ψ|²}[ O_loc(σ) ],   O_loc(σ) = ⟨σ|O|ψ⟩ / ψ(σ)
#
# For S(z,x):  ⟨i|S|ψ⟩ = i^{pc(x&z)} (−1)^{pc((i⊻x)&z)} ψ(i⊻x)
# For a product S·V of two strings the flip masks add (x_S ⊻ x_V) and the
# phases chain; this is the f(S) = ⟨ψ|S V|ψ⟩ needed for correlators.
# ==========================================

@inline ipow(k) = (1.0 + 0im, 0.0 + 1im, -1.0 + 0im, 0.0 - 1im)[(k & 3) + 1]

flip_sites(x::Integer) = [q for q in 1:64 if ((x >> (q - 1)) & 1) == 1]

"Phase of ⟨i|S(z,x)|i⊻x⟩."
@inline pauli_phase(i, z, x) = ipow(count_ones(x & z)) * (isodd(count_ones((i ⊻ x) & z)) ? -1 : 1)

"""
    pauli_local(r, σ, θ, i, z, x; zV=0, xV=0)

Local value ⟨i|S(z,x)·V|ψ⟩/ψ(i) with V = S(zV,xV) (V = identity by default),
where i = index_of(σ).
"""
function pauli_local(r::RBM, σ, θ, i, z, x; zV = 0, xV = 0)
    k = i ⊻ x                                   # S maps ⟨i| to ⟨k| (bra side)
    ph = pauli_phase(i, z, x) * pauli_phase(k, zV, xV)
    xt = x ⊻ xV
    return ph * (xt == 0 ? 1.0 : ratio(r, σ, θ, flip_sites(xt)))
end

"All strings of a Pauli sum that share one flip mask x (precomputed once, reused per sample)."
struct FlipGroup
    x::Int
    sites::Vector{Int}           # sites flipped by the combined mask x ⊻ xV
    zs::Vector{Int}
    cs::Vector{ComplexF64}
end

"""
    group_by_flip(terms; xV=0) -> Vector{FlipGroup}

Pauli strings sharing a flip mask x share the same amplitude ratio ψ(σ⊻x)/ψ(σ),
so a Pauli sum costs one ratio per distinct x, not one per string. Groups whose
combined mask flips an odd number of sites can never conserve Sz and are dropped.
"""
function group_by_flip(terms; xV = 0)
    g = Dict{Int,FlipGroup}()
    for (z, x, c) in terms
        grp = get!(g, x) do
            FlipGroup(x, flip_sites(x ⊻ xV), Int[], ComplexF64[])
        end
        push!(grp.zs, z); push!(grp.cs, c)
    end
    return [grp for grp in values(g) if iseven(length(grp.sites))]
end

"""
    paulisum_local(r, σ, θ, i, groups; zV=0, xV=0)

Local value of (Σ c_S S)·V at configuration σ, one ratio per flip group.
"""
function paulisum_local(r::RBM, σ, θ, i, groups::Vector{FlipGroup}; zV = 0, xV = 0)
    acc = 0.0 + 0im
    for grp in groups
        ρ = isempty(grp.sites) ? 1.0 : ratio(r, σ, θ, grp.sites)
        ρ == 0 && continue                      # flip leaves the sector: exactly zero
        x = grp.x
        s = 0.0 + 0im
        @inbounds for k in eachindex(grp.zs)
            s += grp.cs[k] * pauli_phase(i, grp.zs[k], x)
        end
        acc += s * pauli_phase(i ⊻ x, zV, xV) * ρ
    end
    return acc
end

"""
    estimate_paulisum(r, σs, terms; zV=0, xV=0) -> (mean, stderr)

Monte Carlo estimate of ⟨ψ|(Σ c S) V|ψ⟩ from samples σs ~ |ψ|² (columns).
The same samples serve every term; the stderr ignores chain autocorrelation.
"""
estimate_paulisum(r::RBM, σs, terms; zV = 0, xV = 0) =
    estimate_groups(r, σs, group_by_flip(terms; xV = xV); zV = zV, xV = xV)

"Same as `estimate_paulisum`, for strings already grouped by flip mask (`group_by_flip`)."
function estimate_groups(r::RBM, σs, groups::Vector{FlipGroup}; zV = 0, xV = 0)
    Ns = size(σs, 2)
    vals = Vector{ComplexF64}(undef, Ns)
    Threads.@threads for s in 1:Ns
        σ = @view σs[:, s]
        vals[s] = paulisum_local(r, σ, theta(r, σ), index_of(σ), groups; zV = zV, xV = xV)
    end
    μ = sum(vals) / Ns
    return μ, sqrt(sum(abs2, vals .- μ) / (Ns * (Ns - 1)))
end

"Exact ⟨a|S(z,x)·V|b⟩ on dense vectors, for validation."
function pauli_expect_dense(a, b, z, x; zV = 0, xV = 0)
    acc = 0.0 + 0im
    for i in 0:length(a)-1
        k = i ⊻ x
        acc += conj(a[i + 1]) * pauli_phase(i, z, x) * pauli_phase(k, zV, xV) * b[(k ⊻ xV) + 1]
    end
    return acc
end

"In-place fast Walsh–Hadamard transform: a[z] ← Σ_k (−1)^{pc(k&z)} a[k]."
function fwht!(a::AbstractVector)
    h = 1; n = length(a)
    @inbounds while h < n
        for i in 0:2h:n-1, j in i:i+h-1
            u = a[j + 1]; w = a[j + h + 1]; a[j + 1] = u + w; a[j + h + 1] = u - w
        end
        h <<= 1
    end
    return a
end

"""
    contract_dense_wht(a, b, terms; zV=0, xV=0) -> ⟨a|(Σ c S)·V|b⟩

Exact contraction of an arbitrarily large Pauli sum with dense vectors. With k = i ⊻ x,
    ⟨a|S(z,x) V|b⟩ = i^{pc(x&z)} Σ_k (−1)^{pc(k&z)} h_x[k],
    h_x[k] = conj(a[k⊻x]) · phase_V(k) · b[k⊻xV],
so every string with flip mask x is one lookup in the Walsh–Hadamard transform of h_x.
Cost: one O(2^N·N) transform per distinct x (≤ 2^N of them), independent of |terms|;
the same flip-mask structure that makes the NQS estimator cheap.
"""
function contract_dense_wht(a::AbstractVector, b::AbstractVector, terms; zV = 0, xV = 0)
    groups = Dict{Int,Vector{Tuple{Int,ComplexF64}}}()
    for (z, x, c) in terms
        push!(get!(() -> Tuple{Int,ComplexF64}[], groups, x), (z, c))
    end
    return _contract_dense_wht(a, b, collect(groups), zV, xV)
end

"Same as above for strings already grouped by flip mask. Groups `group_by_flip` drops are exactly zero for Sz = 0 vectors."
contract_dense_wht(a::AbstractVector, b::AbstractVector, groups::Vector{FlipGroup}; zV = 0, xV = 0) =
    _contract_dense_wht(a, b, [(g.x, zip(g.zs, g.cs)) for g in groups], zV, xV)

function _contract_dense_wht(a, b, gl, zV, xV)
    part = zeros(ComplexF64, Threads.nthreads())
    D = length(a)
    bufs = [Vector{ComplexF64}(undef, D) for _ in 1:Threads.nthreads()]     # one work vector per thread
    Threads.@threads :static for gi in eachindex(gl)
        x, zs = gl[gi]
        h = bufs[Threads.threadid()]
        @inbounds for k in 0:D-1
            h[k + 1] = conj(a[(k ⊻ x) + 1]) * pauli_phase(k, zV, xV) * b[(k ⊻ xV) + 1]
        end
        fwht!(h)
        s = 0.0 + 0im
        @inbounds for (z, c) in zs
            s += c * ipow(count_ones(x & z)) * h[z + 1]
        end
        part[Threads.threadid()] += s
    end
    return sum(part)
end

"v ← exp(−iθP/2) v for P = S(z, x) (same convention as rotate! in pp_corr_correction.jl)."
function rotate_dense!(v::Vector{ComplexF64}, z, x, θ)
    c = cos(θ / 2); s = sin(θ / 2); w = copy(v)
    for i in 0:length(v)-1
        # (P w)[i ⊻ x] = pauli_phase(i ⊻ x, z, x) · w[i]
        v[(i ⊻ x) + 1] = c * w[(i ⊻ x) + 1] - im * s * pauli_phase(i ⊻ x, z, x) * w[i + 1]
    end
    return v
end
