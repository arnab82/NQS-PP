# psd_rank2_boot.jl -- PSD-Prony rank 2 at t ≤ TMAX on every replica of a signals file (L,kx,ky,real,t,Re,Im), for error
# bars. Writes poles/<OTAG>_boot_r2.csv: L,kx,ky,real,omega (J),weight.
#   SIG=j1j2_02_c8l4_fbpath_signals.csv OTAG=j1j2_02_c8l4_fbpath julia -t 6 psd_rank2_boot.jl
include("/Users/arnab/arnab/workspace/NQS-PP/code/psd_prony/src/PSDProny.jl"); using .PSDProny, Printf, Base.Threads
H = @__DIR__; TM = parse(Float64, get(ENV, "TMAX", "0.40"))
lines = readlines(joinpath(H, ENV["SIG"])); c = Dict(String(x) => i for (i, x) in enumerate(split(lines[1], ",")))
S = Dict{Tuple{Int,Float64,Float64,Int},Vector{Tuple{Float64,ComplexF64}}}()
for l in lines[2:end]
    p = split(l, ","); key = (parse(Int, p[c["L"]]), parse(Float64, p[c["kx"]]), parse(Float64, p[c["ky"]]), parse(Int, p[c["real"]]))
    push!(get!(S, key, Tuple{Float64,ComplexF64}[]), (parse(Float64, p[c["t"]]), complex(parse(Float64, p[c["Re"]]), parse(Float64, p[c["Im"]]))))
end
ks = collect(keys(S)); res = [String[] for _ in 1:nthreads()]
@threads for key in ks
    v = sort(S[key]; by = first); n = count(x -> x[1] <= TM + 1e-9, v); s = last.(v)[1:n]
    m = try psd_prony(s; dt = 0.05, rank = 2, enforce_f0 = real(s[1]) > 0) catch; nothing end
    m === nothing && continue
    for (ω, w) in zip(m.frequencies, m.weights); push!(res[threadid()], @sprintf("%d,%.6f,%.6f,%d,%.6f,%.8g", key..., ω / 4, w)); end
end
open(joinpath(H, "poles", ENV["OTAG"] * "_boot_r2.csv"), "w") do f
    println(f, "L,kx,ky,real,omega,weight"); foreach(r -> foreach(x -> println(f, x), r), res)
end
println("wrote poles/", ENV["OTAG"], "_boot_r2.csv")
