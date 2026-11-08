#!/usr/bin/env julia
#=
sse_bilayer.jl -- stochastic series expansion QMC (operator-loop updates, Sandvik 1999/2010) for the S = 1/2 Heisenberg model
on the square-lattice bilayer, L×L×2, periodic in plane:  H = J Σ_⟨ij⟩,ℓ S_iℓ·S_jℓ + J⊥ Σ_i S_i1·S_i2  (J = 1).
Bipartite -> no sign problem; at β ≫ finite-size gap⁻¹ it gives ground-state E/N and the staggered structure factor.

    julia sse_bilayer.jl <L> <Jperp> [BETA=4L] [NEQ=5000] [NMEAS=50000] [BINS=50] [SEED=1] >> sse.csv
    GEOM=dimer: columnar dimer on L×L sites (J1 = 1 on the dimers, x-bonds with even x; J2 = <Jperp> on all other bonds)
    (also: LAYERS=1 for the single-layer square lattice, as a check against the known E/N = −0.669437, m_s = 0.3074)
Output: L,layers,Jperp,beta,N,E_per_site,err,Sstag_per_N,err,ms2_est,err
  E/N = −⟨n⟩/(βN) + Σ_b J_b/(4N);   S(π)/N = ⟨(Σ_i φ_i S^z_i)²⟩/N², φ_i = (−1)^{x+y+ℓ}   (equal time, z component)
  m_s² estimate (finite N): 3 S(π)/N  (the rotationally averaged staggered moment squared, ⟨m_s²⟩ = 3⟨(m^z)²⟩)
=#
using Random, Printf, Statistics
kv(k, d) = (i = findfirst(a -> startswith(a, k * "="), ARGS); i === nothing ? d : split(ARGS[i], "=", limit = 2)[2])
const L = parse(Int, ARGS[1]); const JP = parse(Float64, ARGS[2])
const LAY = kv("GEOM", "bilayer") == "dimer" ? 1 : parse(Int, kv("LAYERS", "2")); const N = L * L * LAY
const β = parse(Float64, kv("BETA", string(4L)))
const NEQ = parse(Int, kv("NEQ", "5000")); const NMEAS = parse(Int, kv("NMEAS", "50000")); const NBINS = parse(Int, kv("BINS", "50"))
Random.seed!(parse(Int, kv("SEED", "1")))

site(x, y, l) = (l - 1) * L * L + mod(y, L) * L + mod(x, L) + 1
const GEOM = kv("GEOM", "bilayer")       # "dimer": columnar dimer on L×L sites (L even), J1 = 1 on x-bonds with x even, J2 = Jperp elsewhere
bsA = Int[]; bsB = Int[]; Jb = Float64[]
for l in 1:LAY, y in 0:L-1, x in 0:L-1
    push!(bsA, site(x, y, l)); push!(bsB, site(x + 1, y, l)); push!(Jb, GEOM == "dimer" ? (iseven(x) ? 1.0 : JP) : 1.0)
    push!(bsA, site(x, y, l)); push!(bsB, site(x, y + 1, l)); push!(Jb, GEOM == "dimer" ? JP : 1.0)
end
if LAY == 2 && GEOM != "dimer"
    for y in 0:L-1, x in 0:L-1
        push!(bsA, site(x, y, 1)); push!(bsB, site(x, y, 2)); push!(Jb, JP)
    end
end
const NB = length(Jb); const JT = sum(Jb); const CUM = cumsum(Jb) ./ JT
const BA = bsA; const BB = bsB
φ = zeros(Int, N)
for l in 1:LAY, y in 0:L-1, x in 0:L-1
    φ[site(x, y, l)] = iseven(x + y + l - 1) ? 1 : -1
end
const PHI = φ

pickbond() = (r = rand(); searchsortedfirst(CUM, r))

mutable struct SSE
    spin::Vector{Int}       # ±1
    ops::Vector{Int}        # 0 identity, 2b diagonal, 2b+1 off-diagonal (b = 1..NB)
    n::Int
end

function diag_update!(s::SSE)
    M = length(s.ops); spin = s.spin
    for p in 1:M
        op = s.ops[p]
        if op == 0
            b = pickbond()
            if spin[BA[b]] != spin[BB[b]] && rand() * (M - s.n) <= β * JT / 2
                s.ops[p] = 2b; s.n += 1
            end
        elseif iseven(op)
            if rand() * β * JT / 2 <= (M - s.n + 1)
                s.ops[p] = 0; s.n -= 1
            end
        else
            b = op ÷ 2; spin[BA[b]] = -spin[BA[b]]; spin[BB[b]] = -spin[BB[b]]
        end
    end
end

function loop_update!(s::SSE, vtx::Vector{Int}, first::Vector{Int}, last::Vector{Int})
    M = length(s.ops); fill!(first, 0); fill!(last, 0)
    @inbounds for p in 1:M
        op = s.ops[p]; v0 = 4(p - 1) + 1
        if op == 0
            vtx[v0] = vtx[v0+1] = vtx[v0+2] = vtx[v0+3] = -1; continue
        end
        b = op ÷ 2
        for (leg, i) in ((0, BA[b]), (1, BB[b]))
            v1 = v0 + leg; v2 = last[i]
            if v2 != 0
                vtx[v2] = v1; vtx[v1] = v2
            else
                first[i] = v1
            end
            last[i] = v1 + 2
        end
    end
    @inbounds for i in 1:N
        f = first[i]
        if f != 0
            l = last[i]; vtx[f] = l; vtx[l] = f
        end
    end
    @inbounds for v0 in 1:2:4M                                       # legs 1,3 / 2,4 (1-based v0 odd): traverse loops
        vtx[v0] < 0 && continue
        v1 = v0
        if rand() < 0.5
            while true
                p = (v1 - 1) ÷ 4 + 1; s.ops[p] ⊻= 1                     # flip diagonal <-> off-diagonal
                vtx[v1] = -2
                v2 = ((v1 - 1) ⊻ 1) + 1                                  # partner leg on the same vertex (0<->1, 2<->3)
                v1 = vtx[v2]; vtx[v2] = -2
                v1 == v0 && break
            end
        else
            while true
                vtx[v1] = -1
                v2 = ((v1 - 1) ⊻ 1) + 1
                v1 = vtx[v2]; vtx[v2] = -1
                v1 == v0 && break
            end
        end
    end
    @inbounds for i in 1:N                                             # free spins / spins on flipped loops
        f = first[i]
        if f != 0
            vtx[f] == -2 && (s.spin[i] = -s.spin[i])
        else
            rand() < 0.5 && (s.spin[i] = -s.spin[i])
        end
    end
end

function run()
    s = SSE(rand([-1, 1], N), zeros(Int, max(20, round(Int, β * JT / 2 * 0.3))), 0)
    vtx = zeros(Int, 4 * length(s.ops)); first = zeros(Int, N); last = zeros(Int, N)
    for it in 1:NEQ
        diag_update!(s)
        if length(s.ops) < s.n + s.n ÷ 3                              # grow the cutoff during equilibration
            newM = s.n + s.n ÷ 3; append!(s.ops, zeros(Int, newM - length(s.ops))); resize!(vtx, 4newM)
        end
        loop_update!(s, vtx, first, last)
    end
    per = NMEAS ÷ NBINS; En = Float64[]; Sn = Float64[]
    for bin in 1:NBINS
        en = 0.0; sn = 0.0
        for it in 1:per
            diag_update!(s); loop_update!(s, vtx, first, last)
            en += s.n
            ms = 0.0
            @inbounds for i in 1:N; ms += PHI[i] * s.spin[i]; end
            sn += (ms / 2)^2
        end
        push!(En, -en / per / (β * N) + JT / (4N)); push!(Sn, sn / per / N^2)
    end
    se(x) = std(x) / sqrt(length(x))
    @printf("%d,%d,%.4f,%.1f,%d,%.7f,%.7f,%.7f,%.7f,%.6f,%.6f\n", L, LAY, JP, β, N, mean(En), se(En), mean(Sn), se(Sn), 3mean(Sn), 3se(Sn))
end
run()
