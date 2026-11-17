# poles_c8l4_ranks.jl -- PSD-Prony rank 1, 2, 3 on the pooled C4v-projected J1–J2 signals (j1j2_<tag>_signals.csv, real = 0),
# t ≤ TMAX (default 0.40), for the Ferrari–Becca-style heat maps. Writes poles/j1j2_<tag>_L<L>_r<rank>.csv: kx,ky,omega (J),weight.
#   J2=0.2 julia poles_c8l4_ranks.jl
include("/Users/arnab/arnab/workspace/NQS-PP/code/psd_prony/src/PSDProny.jl"); using .PSDProny, Printf
H = @__DIR__; TAG = replace(get(ENV, "J2", "0.2"), "." => "") * "_c8l4"; TM = parse(Float64, get(ENV, "TMAX", "0.40"))
SIGF = get(ENV, "SIG", "j1j2_$(TAG)_signals.csv"); OTAG = get(ENV, "OTAG", TAG)
lines = readlines(joinpath(H, SIGF)); c = Dict(String(x) => i for (i, x) in enumerate(split(lines[1], ",")))
S = Dict{Tuple{Int,Float64,Float64},Vector{Tuple{Float64,ComplexF64}}}()
for l in lines[2:end]
    p = split(l, ","); parse(Int, p[c["real"]]) == 0 || continue
    key = (parse(Int, p[c["L"]]), parse(Float64, p[c["kx"]]), parse(Float64, p[c["ky"]]))
    push!(get!(S, key, Tuple{Float64,ComplexF64}[]), (parse(Float64, p[c["t"]]), complex(parse(Float64, p[c["Re"]]), parse(Float64, p[c["Im"]]))))
end
mkpath(joinpath(H, "poles"))
for L in sort(unique(first.(collect(keys(S))))), rk in 1:3
    open(joinpath(H, "poles", "j1j2_$(OTAG)_L$(L)_r$(rk).csv"), "w") do f
        println(f, "kx,ky,omega,weight")
        for key in sort([k for k in keys(S) if k[1] == L]; by = k -> (k[2], k[3]))
            v = sort(S[key]; by = first); n = count(x -> x[1] <= TM + 1e-9, v); s = last.(v)[1:n]
            m = try psd_prony(s; dt = 0.05, rank = rk, enforce_f0 = real(s[1]) > 0) catch; nothing end
            m === nothing && continue
            for (ω, w) in zip(m.frequencies, m.weights); @printf(f, "%.6f,%.6f,%.6f,%.8g\n", key[2], key[3], ω / 4, w); end
        end
    end
end
println("wrote poles/j1j2_$(TAG)_L*_r{1,2,3}.csv")
