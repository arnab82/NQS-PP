# psd_ranks_damp.jl -- PSD-Prony at several ranks on every replica of a signals file (L,kx,ky,real,t,Re,Im; t in code time,
# t·J = 4t), optionally after damping C(t) → C(t) e^{−η t·J}. e^{−η|t|} has a positive (Lorentzian) spectrum, so the damped
# Hermitian-Toeplitz matrix is a Schur product of two PSD matrices and stays PSD: PSD-Prony applies unchanged, and its
# frequencies should not move with η if the data were exactly a sum of a few lines.
#   SIG=<file> OUT=<file> TMAX=0.25 RANKS="1 2 3" ETAS="0 0.25 0.5 1" julia -t 8 psd_ranks_damp.jl
# Writes OUT: L,kx,ky,real,tmax,eta,rank,omega (J),weight
include("/Users/arnab/arnab/workspace/NQS-PP/code/psd_prony/src/PSDProny.jl"); using .PSDProny, Printf, Base.Threads
TM = parse(Float64, get(ENV, "TMAX", "0.25")); RANKS = parse.(Int, split(get(ENV, "RANKS", "1 2 3")))
ETAS = parse.(Float64, split(get(ENV, "ETAS", "0")))
lines = readlines(ENV["SIG"]); c = Dict(String(x) => i for (i, x) in enumerate(split(lines[1], ",")))
S = Dict{Tuple{Int,Float64,Float64,Int},Vector{Tuple{Float64,ComplexF64}}}()
for l in lines[2:end]
    p = split(l, ","); key = (parse(Int, p[c["L"]]), parse(Float64, p[c["kx"]]), parse(Float64, p[c["ky"]]), parse(Int, p[c["real"]]))
    push!(get!(S, key, Tuple{Float64,ComplexF64}[]), (parse(Float64, p[c["t"]]), complex(parse(Float64, p[c["Re"]]), parse(Float64, p[c["Im"]]))))
end
ks = collect(keys(S)); res = [String[] for _ in 1:nthreads()]
@threads for key in ks
    v = sort(S[key]; by = first); n = count(x -> x[1] <= TM + 1e-9, v); ts = first.(v)[1:n]; s0 = last.(v)[1:n]
    for η in ETAS, rk in RANKS
        s = s0 .* exp.(-η .* 4 .* ts)
        m = try psd_prony(s; dt = 0.05, rank = rk, enforce_f0 = real(s[1]) > 0) catch; nothing end
        m === nothing && continue
        for (ω, w) in zip(m.frequencies, m.weights)
            push!(res[threadid()], @sprintf("%d,%.6f,%.6f,%d,%.2f,%.3f,%d,%.6f,%.8g", key..., TM, η, rk, ω / 4, w))
        end
    end
end
open(ENV["OUT"], "w") do f
    println(f, "L,kx,ky,real,tmax,eta,rank,omega,weight"); foreach(r -> foreach(x -> println(f, x), r), res)
end
println("wrote ", ENV["OUT"])
