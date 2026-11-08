#=
lattices_pauli.jl -- Pauli-string Hamiltonian of a `Lattice` for Pauli propagation (needs PauliOperators).
Terms are ordered by their I/X/Y/Z string, as in the PP-MPS build (build_afm_xt_csv.jl).
=#
using PauliOperators

function pauli_text(P, N)
    o = one(P.x)
    String([((P.x >> (q - 1)) & o == o) ? (((P.z >> (q - 1)) & o == o) ? 'Y' : 'X') :
            (((P.z >> (q - 1)) & o == o) ? 'Z' : 'I') for q in 1:N])
end

"H = Σ_b J_b (X_aX_b + Y_aY_b + Z_aZ_b) as ordered (PauliBasis, coefficient) pairs."
function pauli_hamiltonian(l::Lattice)
    N = l.N
    H = PauliSum(N)
    for ((a, b), Jb) in zip(l.bonds, l.J)
        H += Jb * Pauli(N, X = [a, b]); H += Jb * Pauli(N, Y = [a, b]); H += Jb * Pauli(N, Z = [a, b])
    end
    return sort(collect(H), by = p -> pauli_text(p.first, N))
end

"""
    truncation_from_spec(spec) -> TruncationStrategy

Truncation from a text spec (cluster jobs: TRUNCATION env, TRUNCS entries). Parts joined by '+' are combined
into one CompositeTruncation, applied after every Pauli rotation:
    coeff=1e-6            CoeffTruncation: drop |c| ≤ 1e-6
    weight=8              WeightTruncation: drop Pauli weight > 8
    xweight=6             XWeightTruncation: drop strings with > 6 X/Y factors
    majorana=8            MajoranaWeightTruncation
    damped=0.3:1e-7       WeightDampedTruncation(α, thr): drop |c|·exp(−α·weight) ≤ thr (soft weight cut)
    xdamped=0.3:1e-7      XWeightDampedTruncation(α, thr)
    adaptive=2e8:1e-8     AdaptiveTruncation(max_terms, min_thresh): raise the threshold to keep ≤ max_terms
    stochastic=1e-6       StochasticCoeffTruncation(ε): unbiased Russian-roulette compression below ε
    sample=1e8            StochasticSamplingTruncation(n_keep)
Legacy form "1e-6:8" = coeff=1e-6+weight=8 (":0" = coefficient cut only).
"""
function truncation_from_spec(spec::AbstractString)
    spec = strip(spec)
    if !occursin('=', spec)                               # legacy cutoff:max_weight
        c, w = occursin(':', spec) ? split(spec, ':') : (spec, "0")
        w = parse(Int, w)
        return w > 0 ? CompositeTruncation(CoeffTruncation(parse(Float64, c)), WeightTruncation(w)) : CoeffTruncation(parse(Float64, c))
    end
    two(v) = (a = split(v, ':'); (parse(Float64, a[1]), parse(Float64, a[2])))
    parts = TruncationStrategy[]
    for p in split(spec, '+')
        k, v = strip.(split(p, '=', limit = 2))
        push!(parts, k == "coeff" ? CoeffTruncation(parse(Float64, v)) :
                     k == "weight" ? WeightTruncation(parse(Int, v)) :
                     k == "xweight" ? XWeightTruncation(parse(Int, v)) :
                     k == "majorana" ? MajoranaWeightTruncation(parse(Int, v)) :
                     k == "damped" ? WeightDampedTruncation(two(v)...) :
                     k == "xdamped" ? XWeightDampedTruncation(two(v)...) :
                     k == "adaptive" ? (t = two(v); AdaptiveTruncation(round(Int, t[1]), t[2])) :
                     k == "stochastic" ? StochasticCoeffTruncation(parse(Float64, v)) :
                     k == "sample" ? StochasticSamplingTruncation(round(Int, parse(Float64, v))) :
                     error("unknown truncation '$k' in '$spec'"))
    end
    return length(parts) == 1 ? parts[1] : CompositeTruncation(parts...)
end

"File-name-safe tag of a truncation spec: legacy 'c:w' -> 'cut<c>_w<w>', else e.g. coeff1e-6_weight8_damped0.3x1e-7."
truncation_tag(spec) = occursin('=', spec) ? replace(spec, "=" => "", "+" => "_", ":" => "x") :
                       (p = split(spec, ':'); "cut$(p[1])_w$(length(p) > 1 ? p[2] : "0")")
