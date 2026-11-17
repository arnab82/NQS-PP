# tfim_ranks.jl -- PSD-Prony ranks 1-3 for TFIM signals (L,kx,ky,real,t,Re,Im): t <= TMAX, dt taken from the data (0.025),
# frequencies in units of J (the TFIM Hamiltonian is written with J = 1: no Pauli-to-J factor, unlike psd_rank2_boot.jl).
#   SIG=<file> OUT=<file> TMAX=0.5 RANKS="1 2 3" julia -t 8 tfim_ranks.jl   -> OUT: L,kx,ky,real,rank,omega,weight
include("/Users/arnab/arnab/workspace/NQS-PP/code/psd_prony/src/PSDProny.jl"); using .PSDProny, Printf, Base.Threads
TM = parse(Float64, get(ENV, "TMAX", "0.5")); RANKS = parse.(Int, split(get(ENV, "RANKS", "1 2 3")))
lines = readlines(ENV["SIG"]); c = Dict(String(x) => i for (i, x) in enumerate(split(lines[1], ",")))
S = Dict{Tuple{Int,Float64,Float64,Int},Vector{Tuple{Float64,ComplexF64}}}()
for l in lines[2:end]
    p = split(l, ","); key = (parse(Int, p[c["L"]]), parse(Float64, p[c["kx"]]), parse(Float64, p[c["ky"]]), parse(Int, p[c["real"]]))
    push!(get!(S, key, Tuple{Float64,ComplexF64}[]), (parse(Float64, p[c["t"]]), complex(parse(Float64, p[c["Re"]]), parse(Float64, p[c["Im"]]))))
end
ks = collect(keys(S)); res = [String[] for _ in 1:nthreads()]
@threads for key in ks
    v = sort(S[key]; by = first); dt = v[2][1] - v[1][1]; n = count(x -> x[1] <= TM + 1e-9, v); s = last.(v)[1:n]
    for r in RANKS
        m = try psd_prony(s; dt = dt, rank = r, enforce_f0 = real(s[1]) > 0) catch; nothing end
        m === nothing && continue
        for (ω, w) in zip(m.frequencies, m.weights); push!(res[threadid()], @sprintf("%d,%.6f,%.6f,%d,%d,%.6f,%.8g", key..., r, ω, w)); end
    end
end
open(ENV["OUT"], "w") do f; println(f, "L,kx,ky,real,rank,omega,weight"); foreach(r -> foreach(x -> println(f, x), r), res); end
println("wrote ", ENV["OUT"])
