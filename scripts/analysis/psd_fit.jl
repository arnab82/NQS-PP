# psd_fit.jl -- PSD-Prony fits of C(k,t) signals on every bootstrap / jackknife replica (band extraction).
#
# Input SIG: CSV with columns L,kx,ky,real,t,Re,Im (real 0 = pooled data, 1..NB = replicas), t in the time units of the
# Hamiltonian used for the propagation. The time step is read from the data.
# Output OUT: L,kx,ky,real,tmax,eta,rank,omega,weight, with omega = (angular frequency of the fit) / OMEGA_DIV.
#   OMEGA_DIV = 4 for Heisenberg-type models written with Pauli matrices (H = Σ J σ·σ = 4 Σ J S·S, omega in units of J),
#   OMEGA_DIV = 1 when H is already in the reporting units (e.g. the TFIM with J = 1).
# Options: TMAX (0.30), RANKS ("2"), ETAS ("0": damping C(t) -> C(t) e^{-eta |t|}, eta in reporting units; e^{-eta|t|} has a
# positive spectrum, so the damped Toeplitz matrix stays PSD -- a diagnostic, damping biases the lowest line down).
#   SIG=signals.csv OUT=poles.csv TMAX=0.30 RANKS="1 2 3" julia --project=<PauliNQS> -t 8 scripts/analysis/psd_fit.jl
using PauliNQS.PSDProny, Printf, Base.Threads
const TM = parse(Float64, get(ENV, "TMAX", "0.30")); const RANKS = parse.(Int, split(get(ENV, "RANKS", "2")))
const ETAS = parse.(Float64, split(get(ENV, "ETAS", "0"))); const DIV = parse(Float64, get(ENV, "OMEGA_DIV", "4"))
lines = readlines(ENV["SIG"]); c = Dict(String(x) => i for (i, x) in enumerate(split(lines[1], ",")))
S = Dict{Tuple{Int,Float64,Float64,Int},Vector{Tuple{Float64,ComplexF64}}}()
for l in lines[2:end]
    p = split(l, ","); key = (parse(Int, p[c["L"]]), parse(Float64, p[c["kx"]]), parse(Float64, p[c["ky"]]), parse(Int, p[c["real"]]))
    push!(get!(S, key, Tuple{Float64,ComplexF64}[]), (parse(Float64, p[c["t"]]), complex(parse(Float64, p[c["Re"]]), parse(Float64, p[c["Im"]]))))
end
ks = collect(keys(S)); res = [String[] for _ in 1:nthreads()]
@threads for key in ks
    v = sort(S[key]; by = first); dt = v[2][1] - v[1][1]; n = count(x -> x[1] <= TM + 1e-9, v)
    ts = first.(v)[1:n]; s0 = last.(v)[1:n]
    for eta in ETAS, r in RANKS
        s = s0 .* exp.(-eta * DIV .* ts)
        m = try psd_prony(s; dt = dt, rank = r, enforce_f0 = real(s[1]) > 0) catch; nothing end
        m === nothing && continue
        for (ω, w) in zip(m.frequencies, m.weights)
            push!(res[threadid()], @sprintf("%d,%.6f,%.6f,%d,%.3f,%.3f,%d,%.6f,%.8g", key..., TM, eta, r, ω / DIV, w))
        end
    end
end
open(ENV["OUT"], "w") do f
    println(f, "L,kx,ky,real,tmax,eta,rank,omega,weight"); foreach(r -> foreach(x -> println(f, x), r), res)
end
println("wrote ", ENV["OUT"], " (", length(ks), " signals, ranks ", RANKS, ", eta ", ETAS, ", t <= ", TM, ")")
