#!/usr/bin/env julia
#=
weights.jl -- momentum weights W[q, j] such that C(q, t) = Σ_j W[q, j] C_j(t) for the source-site-1 correlators of the
cluster runs, on the full L×L site grid q = 2π(m, n)/L. Lattices with several sites per cell (Shastry–Sutherland, 4)
rebuild the other basis sites by symmetry as in ShastrySutherland/ss_bands.jl: for each basis site s an operation π
(point group ∘ cell translation) with π(1) = s, C^(s)_{π(j)} = C^(1)_j, so
    W[q, j] = (1/m) Σ_s exp(i q·(r_{π_s(j)} − r_s)).
With one site per cell (J1–J2) this is exp(i q·(r_j − r_1)).
    LATTICE=j1j2 LX=8 LY=8 J2=0.2 julia weights.jl <out.csv>
    SS=1 L=8 JP=0.72 julia weights.jl <out.csv>
Writes m,n,kx,ky,site,wre,wim (and the site positions x,y).
=#
const NQS = "/Users/arnab/arnab/workspace/NQS-PP/code"
include(joinpath(NQS, "cluster", "pp_nqs_lib.jl")); include(joinpath(NQS, "projected.jl")); using Printf
if get(ENV, "SS", "0") == "1"
    L = parse(Int, ENV["L"]); jp = parse(Float64, ENV["JP"])
    l = shastry_sutherland(L ÷ 2, L ÷ 2; J = 1.0, Jp = jp, prior = jp < 0.7 ? :dimer : :neel)
else
    l = lattice_from_env(); L = l.Lcell[1] * (l.m == 1 ? 1 : 1)
end
N = l.N; perms = best_point_group(l); pos = l.pos
ops = Dict{Int,Vector{Int}}()
if l.m == 1
    ops[1] = collect(1:N)
else
    for g in perms, tr in l.trans
        π = [tr[g[q]] for q in 1:N]; s = π[1]
        (l.cell[s] == (1, 1)) && !haskey(ops, s) && (ops[s] = π)
    end
    length(ops) == l.m || error("found operations for $(length(ops)) of $(l.m) basis sites")
end
Ls = round(Int, sqrt(N))                                  # L×L site grid (square-type site lattices)
open(ARGS[1], "w") do io
    println(io, "m,n,kx,ky,site,x,y,wre,wim")
    for n in 0:Ls-1, m in 0:Ls-1
        q = (2π * m / Ls, 2π * n / Ls); w = zeros(ComplexF64, N)
        for (s, π) in ops, j in 1:N
            r = pos[π[j]] .- pos[s]; w[j] += cis(q[1] * r[1] + q[2] * r[2]) / length(ops)
        end
        for j in 1:N
            @printf(io, "%d,%d,%.9f,%.9f,%d,%.4f,%.4f,%.12e,%.12e\n", m, n, q[1], q[2], j, pos[j][1], pos[j][2], real(w[j]), imag(w[j]))
        end
    end
end
println("wrote ", ARGS[1], " (N = $N, m = $(l.m), L×L grid $Ls)")
