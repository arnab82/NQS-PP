#!/usr/bin/env julia
#=
check_tfim_state.jl -- independent ground-state checks of a trained TFIM RBM (no package dependencies).

    julia -t 8 check_tfim_state.jl <rbm .bin> <L> [g=3.044] [alpha=4] [nsamples=40000] [nchunks=8]

H = −Σ_<ab> Z_a Z_b − g Σ_q X_q on the L×L PBC square lattice, snake site order (as pp_nqs_lib.jl).
RBM: ψ(σ) = exp(Σ a_q σ_q) Π_h cosh(θ_h), θ = b + Wσ; file = vcat(a, b, vec(W)) in Float64.

Reports (errors = std over nchunks independent Markov-chain chunks / √nchunks):
  E/N, var(E)/N                 variance → 0 for an eigenstate
  ⟨X⟩ = (1/N) Σ_q ψ(σ^q)/ψ(σ)    transverse magnetisation
  ⟨ZZ⟩_nn                       nearest-neighbour correlation (check: E/N = −2⟨ZZ⟩_nn − g⟨X⟩)
  S(0) = (1/N)⟨(Σ σ)²⟩ = Σ_r ⟨Z_0 Z_r⟩,  m² = S(0)/N,  Binder U = 1 − ⟨M⁴⟩/(3⟨M²⟩²)
  ⟨Z_0 Z_r⟩ at the largest distance (L/2, L/2)
  ⟨P⟩ = E[ψ(−σ)/ψ(σ)],  P = Π_q X_q   (Z₂ parity; +1 for the even finite-size ground state)
  sign structure: real parameters ⇒ ψ > 0 (stoquastic); fraction of sampled amplitudes ≤ 0 reported
Writes <rbm>.check.csv next to nothing: prints one CSV line at the end (prefix "ROW,").
=#
using Random, Printf, Statistics, LinearAlgebra
BLAS.set_num_threads(1)

f = ARGS[1]; L = parse(Int, ARGS[2])
g = length(ARGS) >= 3 ? parse(Float64, ARGS[3]) : 3.044
α = length(ARGS) >= 4 ? parse(Int, ARGS[4]) : 4
NS = length(ARGS) >= 5 ? parse(Int, ARGS[5]) : 40000
NC = length(ARGS) >= 6 ? parse(Int, ARGS[6]) : 8
N = L * L; M = α * N
p = Vector{Float64}(undef, N + M + M * N); read!(f, p)
a = p[1:N]; b = p[N+1:N+M]; W = reshape(p[N+M+1:end], M, N)
@printf("%s: L = %d, N = %d, M = %d, |a|max = %.2e, |b|max = %.2e, |W|max = %.3f, finite = %s\n",
        basename(f), L, N, M, maximum(abs, a), maximum(abs, b), maximum(abs, W), all(isfinite, p))

snake(x, y) = y * L + (iseven(y) ? x : L - 1 - x) + 1
coord(q) = (r = (q - 1) ÷ L; s = (q - 1) % L; (iseven(r) ? s : L - 1 - s, r))
bonds = Tuple{Int,Int}[]
for y in 0:L-1, x in 0:L-1
    push!(bonds, (snake(x, y), snake(mod(x + 1, L), y))); push!(bonds, (snake(x, y), snake(x, mod(y + 1, L))))
end
far = snake(L ÷ 2, L ÷ 2); c0 = snake(0, 0)

lncosh(x) = abs(x) + log1p(exp(-2abs(x))) - log(2.0)
function logratio1(σ, θ, q)       # log ψ(σ^q)/ψ(σ)
    Δ = -2a[q] * σ[q]; s = 2σ[q]
    @inbounds for h in 1:M
        Δ += lncosh(θ[h] - s * W[h, q]) - lncosh(θ[h])
    end
    Δ
end
logpsi(σ) = dot(a, σ) + sum(lncosh, b .+ W * σ)

function chunk(seed, ns; nchains = 8, nburn = 200, thin = 2)
    rng = Xoshiro(seed); per = cld(ns, nchains)
    acc = Dict{Symbol,Vector{Float64}}(k => Float64[] for k in (:E, :X, :ZZ, :M2, :M4, :far, :P, :neg))
    for c in 1:nchains
        σ = [rand(rng, Bool) ? 1.0 : -1.0 for _ in 1:N]; θ = b .+ W * σ
        for s in 1:(nburn + per * thin)
            for _ in 1:N
                q = rand(rng, 1:N); lr = logratio1(σ, θ, q)
                if log(rand(rng)) < 2lr
                    @inbounds for h in 1:M; θ[h] -= 2σ[q] * W[h, q]; end
                    σ[q] = -σ[q]
                end
            end
            (s > nburn && (s - nburn) % thin == 0) || continue
            xs = 0.0
            for q in 1:N; xs += exp(logratio1(σ, θ, q)); end
            zz = 0.0
            for (i, j) in bonds; zz += σ[i] * σ[j]; end
            m = sum(σ)
            lp = dot(a, σ) + sum(lncosh, θ)
            lm = -dot(a, σ) + sum(lncosh, 2b .- θ)            # θ(−σ) = b − Wσ = 2b − θ
            push!(acc[:E], -zz - g * xs); push!(acc[:X], xs / N); push!(acc[:ZZ], zz / length(bonds))
            push!(acc[:M2], m^2); push!(acc[:M4], m^4); push!(acc[:far], σ[c0] * σ[far])
            push!(acc[:P], exp(lm - lp))
            push!(acc[:neg], prod(cosh, θ[1:min(end, 50)]) <= 0 ? 1.0 : 0.0)   # cosh of real θ is > 0
        end
    end
    acc
end

t0 = time()
res = Vector{Any}(undef, NC)
Threads.@threads for k in 1:NC
    res[k] = chunk(1000 + k, cld(NS, NC))
end
cm(k) = [mean(r[k]) for r in res]
allv(k) = reduce(vcat, [r[k] for r in res])
est(k) = (v = cm(k); (mean(v), std(v) / sqrt(NC)))
E, dE = est(:E); varE = mean([var(r[:E]) for r in res])
X, dX = est(:X); ZZ, dZZ = est(:ZZ); M2, dM2 = est(:M2); far_, dfar = est(:far); P, dP = est(:P)
S0 = M2 / N; dS0 = dM2 / N
U = 1 - mean(allv(:M4)) / (3 * mean(allv(:M2))^2)
Ub = [1 - mean(r[:M4]) / (3mean(r[:M2])^2) for r in res]; dU = std(Ub) / sqrt(NC)
@printf("samples %d in %d chunks, %.0f s\n", length(allv(:E)), NC, time() - t0)
@printf("E/N        = %.6f ± %.6f\n", E / N, dE / N)
@printf("var(E)/N   = %.3e\n", varE / N)
@printf("<X>        = %.5f ± %.5f\n", X, dX)
@printf("<ZZ>_nn    = %.5f ± %.5f      check −2<ZZ> − g<X> = %.6f\n", ZZ, dZZ, -2ZZ - g * X)
@printf("S(0)       = %.3f ± %.3f      m² = S(0)/N = %.4f   Binder U = %.4f ± %.4f\n", S0, dS0, S0 / N, U, dU)
@printf("<Z0 Z_far> = %.4f ± %.4f  (r = (L/2, L/2))\n", far_, dfar)
@printf("<P>        = %.8f ± %.1e   (min %.8f, max %.8f over samples)\n", P, dP, minimum(allv(:P)), maximum(allv(:P)))
@printf("amplitudes ≤ 0 among samples: %d\n", Int(sum(allv(:neg))))
@printf("ROW,%d,%s,%.7f,%.7f,%.4e,%.6f,%.6f,%.6f,%.6f,%.4f,%.4f,%.5f,%.5f,%.5f,%.5f,%.8f\n", L, basename(f), E / N, dE / N,
        varE / N, X, dX, ZZ, dZZ, S0, dS0, U, dU, far_, dfar, P)
