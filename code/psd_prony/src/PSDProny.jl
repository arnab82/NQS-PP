module PSDProny

using DelimitedFiles
using LinearAlgebra
using Printf
using Statistics

export PSDPronyModel,
       toeplitz_gram,
       gram_to_signal,
       denoise_psd_toeplitz,
       psd_prony,
       extend_signal,
       save_signal,
       load_signal

"""
    PSDPronyModel

Positive-semidefinite Prony model for a time-translation-invariant positive
definite signal

    f[n] = sum_k weights[k] * modes[k]^n,  n = 0, 1, ...

with nonnegative real `weights` and `abs(modes[k]) == 1`.
"""
struct PSDPronyModel{T<:Real}
    dt::T
    modes::Vector{Complex{T}}
    weights::Vector{T}
    frequencies::Vector{T}
    denoised_short_signal::Vector{Complex{T}}
    eigenvalues::Vector{T}
    rank::Int
end

_epsnorm(x) = max(norm(x), eps(real(float(one(eltype(x))))))

"""
    toeplitz_gram(signal)

Hermitian Toeplitz matrix `G[i,j] = f[i-j]` built from a positive-time signal,
using `f[-n] = conj(f[n])` for the lower triangle.

For an exact correlation function this matrix is positive semidefinite, which
is the structural fact the whole method rests on: `G` is PSD because
`v' * G * v = ∫ dω S(ω) |Σₙ vₙ e^{iωnδt}|² ≥ 0` for a non-negative spectral
density `S`.
"""
function toeplitz_gram(signal::AbstractVector{<:Number})
    n = length(signal)
    T = promote_type(Float64, real(eltype(signal)))
    f = Complex{T}.(signal)
    G = Matrix{Complex{T}}(undef, n, n)
    for j in 1:n, i in 1:n
        lag = i - j
        G[i, j] = lag >= 0 ? f[lag + 1] : conj(f[-lag + 1])
    end
    return G
end

"""
    gram_to_signal(G)

Average `G` along each diagonal to recover the signal it represents.

This is the projection onto the space of Toeplitz matrices: averaging is the
least-squares fit of a constant along each diagonal, so the result is the
nearest Toeplitz matrix in the Frobenius norm. Inverse of [`toeplitz_gram`](@ref)
when `G` is exactly Toeplitz.
"""
function gram_to_signal(G::AbstractMatrix{<:Number})
    n = size(G, 1)
    n == size(G, 2) || throw(DimensionMismatch("Gram matrix must be square"))
    f = Vector{eltype(G)}(undef, n)
    for lag in 0:n-1
        vals = [G[i + lag, i] for i in 1:n-lag]
        f[lag + 1] = mean(vals)
    end
    return f
end

function _project_psd(G::AbstractMatrix{<:Number}; eigen_floor=0.0)
    H = Hermitian((G + G') / 2)
    F = eigen(H)
    vals = max.(real(F.values), eigen_floor)
    return F.vectors * Diagonal(vals) * F.vectors'
end

function _project_toeplitz(G::AbstractMatrix{<:Number}; f0=nothing)
    f = gram_to_signal(G)
    if f0 !== nothing
        f[1] = complex(real(f0), 0.0)
    else
        f[1] = complex(real(f[1]), 0.0)
    end
    return toeplitz_gram(f)
end

"""
    denoise_psd_toeplitz(signal; maxiter=200, tol=1e-10, enforce_f0=true)

Project a short positive-time signal onto the intersection of Hermitian Toeplitz
matrices and positive-semidefinite matrices. This follows the alternating
projection described in Phys. Rev. Lett. 132, 160403 (2024).

`signal[1]` is the value at `t=0`; negative times are assumed to satisfy
`f[-n] = conj(f[n])`.
"""
function denoise_psd_toeplitz(signal::AbstractVector{<:Number};
                              maxiter::Integer=200,
                              tol::Real=1e-10,
                              enforce_f0::Bool=true,
                              f0=nothing,
                              verbose::Bool=false)
    G = toeplitz_gram(signal)
    fixed_f0 = enforce_f0 ? (f0 === nothing ? signal[1] : f0) : nothing
    rel_change = Inf

    for iter in 1:maxiter
        Gold = G
        G = _project_psd(G)
        G = _project_toeplitz(G; f0=fixed_f0)
        rel_change = norm(G - Gold) / _epsnorm(Gold)
        if verbose && (iter == 1 || iter % 10 == 0 || rel_change < tol)
            @printf("PSD-Toeplitz projection iter %4d: rel_change = %.3e\n", iter, rel_change)
        end
        rel_change < tol && break
    end

    return gram_to_signal(G), G, rel_change
end

function _estimate_rank(evals::AbstractVector{<:Real};
                        rank=nothing,
                        rank_tol::Real=1e-9,
                        energy_tol::Real=1e-12)
    vals = sort(real.(evals), rev=true)
    if rank !== nothing
        return min(Int(rank), length(vals))
    end
    isempty(vals) && return 0
    vmax = maximum(vals)
    vmax <= 0 && return 0
    r_abs = count(>(rank_tol * vmax), vals)
    total = sum(max.(vals, 0.0))
    if total <= 0
        return max(r_abs, 1)
    end
    cumulative = cumsum(max.(vals, 0.0)) ./ total
    r_energy = findfirst(>=(1 - energy_tol), cumulative)
    return max(1, min(r_abs, r_energy === nothing ? r_abs : r_energy))
end

function _esprit_modes(G::AbstractMatrix{<:Number}, r::Integer)
    H = Hermitian((G + G') / 2)
    F = eigen(H)
    order = sortperm(real(F.values), rev=true)
    evals = real(F.values[order])
    U = F.vectors[:, order[1:r]]

    if r == 1
        phi = (U[1:end-1, :] \ U[2:end, :])[1, 1]
        modes = ComplexF64[phi]
    else
        Phi = U[1:end-1, :] \ U[2:end, :]
        modes = ComplexF64.(eigvals(Phi))
    end

    for i in eachindex(modes)
        if abs(modes[i]) > 0
            modes[i] /= abs(modes[i])
        end
    end
    return modes, evals
end

function _vandermonde(modes::AbstractVector{<:Number}, n::Integer)
    V = Matrix{ComplexF64}(undef, n, length(modes))
    for k in eachindex(modes)
        z = modes[k]
        V[1, k] = 1
        for i in 2:n
            V[i, k] = V[i - 1, k] * z
        end
    end
    return V
end

function _fit_nonnegative_weights(modes::AbstractVector{<:Number},
                                  signal::AbstractVector{<:Number};
                                  enforce_f0::Bool=true)
    V = _vandermonde(modes, length(signal))
    A = [real(V); imag(V)]
    b = [real.(signal); imag.(signal)]
    active = trues(length(modes))
    weights = zeros(Float64, length(modes))

    while any(active)
        idx = findall(active)
        w_active = A[:, idx] \ b
        minval, minpos = findmin(w_active)
        if minval < -1e-12
            active[idx[minpos]] = false
        else
            weights[idx] .= max.(real.(w_active), 0.0)
            break
        end
    end

    if enforce_f0 && sum(weights) > 0
        target = max(real(signal[1]), 0.0)
        weights .*= target / sum(weights)
    end

    return weights
end

"""
    psd_prony(signal; dt=1.0, rank=nothing, denoise=true)

Denoise a short signal with a PSD-Toeplitz projection, compute a
Caratheodory-Fejer/Prony-style positive decomposition, and return a model that
can be extrapolated to long times.

The fitted convention is

    f[n] = sum_k w[k] * z[k]^n

with `w[k] >= 0` and `z[k] = exp(-im * omega[k] * dt)`.
"""
function psd_prony(signal::AbstractVector{<:Number};
                   dt::Real=1.0,
                   rank=nothing,
                   denoise::Bool=true,
                   maxiter::Integer=200,
                   projection_tol::Real=1e-10,
                   rank_tol::Real=1e-9,
                   energy_tol::Real=1e-12,
                   enforce_f0::Bool=true,
                   verbose::Bool=false)
    length(signal) >= 3 || error("Need at least 3 time points for PSD-Prony.")

    short_signal, G, _ = denoise ?
        denoise_psd_toeplitz(signal; maxiter=maxiter, tol=projection_tol,
                             enforce_f0=enforce_f0, verbose=verbose) :
        (ComplexF64.(signal), toeplitz_gram(signal), 0.0)

    evals_all = real(eigvals(Hermitian((G + G') / 2)))
    r = _estimate_rank(evals_all; rank=rank, rank_tol=rank_tol, energy_tol=energy_tol)
    r = min(r, length(signal) - 1)
    r >= 1 || error("Estimated rank is zero; check the input signal.")

    modes, evals = _esprit_modes(G, r)
    weights = _fit_nonnegative_weights(modes, short_signal; enforce_f0=enforce_f0)
    keep = weights .> max(maximum(weights; init=0.0) * 1e-12, 1e-14)
    modes = modes[keep]
    weights = weights[keep]
    r = length(weights)
    r >= 1 || error("All fitted weights vanished; try a smaller rank or less aggressive denoising.")

    omegas = -angle.(modes) ./ float(dt)
    T = promote_type(Float64, typeof(float(dt)))
    return PSDPronyModel{T}(float(dt),
                            Complex{T}.(modes),
                            T.(weights),
                            T.(omegas),
                            Complex{T}.(short_signal),
                            T.(evals),
                            r)
end

"""
    extend_signal(model, npoints)

Evaluate a fitted model out to `npoints` samples, `f[n] = Σₖ wₖ zₖⁿ`.

This is what buys the frequency resolution: the modes lie on the unit circle,
so the extension neither decays nor diverges and a seven-point measurement can
be continued to hundreds of samples. The transform of the result resolves
frequencies to `2π/(npoints·dt)` rather than `2π/(Nt·dt)`.
"""
function extend_signal(model::PSDPronyModel, npoints::Integer)
    npoints >= 1 || throw(ArgumentError("npoints must be positive"))
    out = zeros(ComplexF64, npoints)
    for k in 1:model.rank
        z = model.modes[k]
        term = complex(model.weights[k])
        out[1] += term
        for n in 2:npoints
            term *= z
            out[n] += term
        end
    end
    return out
end

function _split_csv_line(line)
    return strip.(split(line, ','))
end

function _matches_filter(cell::AbstractString, target::AbstractString)
    cell == target && return true
    x = tryparse(Float64, cell)
    y = tryparse(Float64, target)
    if x !== nothing && y !== nothing
        return isapprox(x, y; rtol=1e-12, atol=1e-14)
    end
    return false
end

function _load_named_signal_table(path::AbstractString, header::AbstractVector{<:AbstractString};
                                  filters=Dict{String,String}())
    col = Dict(name => i for (i, name) in enumerate(header))
    for required in ("time", "Re", "Im")
        haskey(col, required) || return nothing
    end
    for key in keys(filters)
        haskey(col, key) || error("Filter column '$key' not found in $path")
    end

    t = Float64[]
    signal = ComplexF64[]
    open(path, "r") do io
        first_data_line_seen = false
        for raw in eachline(io)
            line = strip(split(raw, '#'; limit=2)[1])
            isempty(line) && continue
            if !first_data_line_seen
                first_data_line_seen = true
                continue
            end

            fields = _split_csv_line(line)
            length(fields) >= length(header) || continue

            keep = true
            for (key, target) in filters
                if !_matches_filter(fields[col[key]], target)
                    keep = false
                    break
                end
            end
            keep || continue

            time_val = tryparse(Float64, fields[col["time"]])
            re_val = tryparse(Float64, fields[col["Re"]])
            im_val = tryparse(Float64, fields[col["Im"]])
            time_val === nothing && continue
            re_val === nothing && continue
            im_val === nothing && continue

            push!(t, time_val)
            push!(signal, complex(re_val, im_val))
        end
    end

    isempty(t) && error("No rows matched filters $(filters) in $path")
    order = sortperm(t)
    t = t[order]
    signal = signal[order]

    for i in 2:length(t)
        if isapprox(t[i], t[i - 1]; rtol=1e-12, atol=1e-14)
            error("Multiple rows remain at time $(t[i]). Add filters such as site=..., chi=..., clip=..., observable=...")
        end
    end
    return t, signal
end

"""
    load_signal(path; filters=Dict{String,String}())

Read a `(t, signal)` pair from `path`, accepting either a CSV with named
`time`, `Re` and `Im` columns or a bare numeric table.

For a named table, `filters` selects rows by column value, e.g.
`Dict("chi" => "800", "site" => "1")`. Enough filters must be supplied to leave
exactly one row per time, otherwise an error is raised rather than silently
mixing data. A bare table is read as one column (real, unit spacing), two
columns (real and imaginary, unit spacing), or three (time, real, imaginary).
"""
function load_signal(path::AbstractString; filters=Dict{String,String}())
    first_line = ""
    for raw in eachline(path)
        line = strip(split(raw, '#'; limit=2)[1])
        isempty(line) && continue
        first_line = line
        break
    end

    if !isempty(first_line) && occursin(",", first_line)
        header = _split_csv_line(first_line)
        named = _load_named_signal_table(path, header; filters=filters)
        named === nothing || return named
    end

    rows = Vector{Vector{Float64}}()
    for raw in eachline(path)
        line = strip(split(raw, '#'; limit=2)[1])
        isempty(line) && continue
        vals = Float64[]
        ok = true
        for token in split(replace(line, "," => " "))
            val = tryparse(Float64, token)
            if val === nothing
                ok = false
                break
            end
            push!(vals, val)
        end
        ok || continue
        push!(rows, vals)
    end
    isempty(rows) && error("No numeric data found in $path")

    ncol = maximum(length, rows)
    all(length(row) == ncol for row in rows) || error("Inconsistent number of columns in $path")
    data = reduce(vcat, permutedims.(rows))

    if ncol == 1
        t = collect(0.0:length(rows)-1)
        signal = complex.(data[:, 1], 0.0)
    elseif ncol == 2
        t = collect(0.0:length(rows)-1)
        signal = complex.(data[:, 1], data[:, 2])
    else
        t = data[:, 1]
        signal = complex.(data[:, 2], data[:, 3])
    end
    return t, signal
end

"""
    save_signal(path, t, signal)

Write `t`, `real(signal)` and `imag(signal)` to `path` as a commented CSV.
Round-trips through [`load_signal`](@ref). Returns `path`.
"""
function save_signal(path::AbstractString, t::AbstractVector, signal::AbstractVector)
    length(t) == length(signal) || throw(DimensionMismatch("t and signal lengths differ"))
    data = hcat(t, real.(signal), imag.(signal))
    open(path, "w") do io
        println(io, "# t, real, imag")
        writedlm(io, data, ',')
    end
    return path
end

end # module
