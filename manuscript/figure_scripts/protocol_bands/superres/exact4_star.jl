# exact4_star.jl -- 4x4 J1-J2 (J2 = 0.2, 0.5): PSD-Prony rank 2 on the C4v-STAR-AVERAGED signal C(k,t), exact and PP-NQS.
# The ground state is C4v-symmetric, so all momenta of one star carry the same C(k,t); averaging the sampled signals over the
# star before the fit removes the member-to-member Monte Carlo scatter. Lowest pole with >= 20 % weight and omega > 0.05 J.
# Output: exact4/star_lines.csv (sys, src, T, kx, ky [star representative], nstar, omega)
include("/Users/arnab/arnab/workspace/NQS-PP/src/PSDProny.jl"); using .PSDProny, Printf, DelimitedFiles
D = joinpath(@__DIR__, "exact4")
fold(k) = round(min(mod(k, 2π), 2π - mod(k, 2π)); digits = 6)
key(kx, ky) = Tuple(sort([fold(kx), fold(ky)]))
function lowest(s, dt)
    m = psd_prony(s; dt = dt, rank = 2, enforce_f0 = real(s[1]) > 0); f = m.frequencies ./ 4; W = sum(m.weights)
    ok = [i for i in eachindex(f) if m.weights[i] >= 0.2W && f[i] > 0.05]; isempty(ok) ? NaN : minimum(f[ok])
end
open(joinpath(D, "star_lines.csv"), "w") do io
    println(io, "sys,src,T,kx,ky,nstar,omega")
    for sysn in ("j1j2_02", "j1j2_05"), src in ("exact", "ppnqs")
        A, h = readdlm(joinpath(D, "$(sysn)_$(src)_signals.csv"), ','; header = true); c(n) = findfirst(==(n), vec(h))
        G = Dict{Any,Vector{Int}}()
        for i in 1:size(A, 1); push!(get!(G, key(A[i, c("kx")], A[i, c("ky")]), Int[]), i); end
        for (k, rows) in G
            k == (0.0, 0.0) && continue
            byk = Dict{Any,Vector{Int}}(); for i in rows; push!(get!(byk, (round(A[i, c("kx")]; digits=4), round(A[i, c("ky")]; digits=4)), Int[]), i); end
            ts = sort(unique(round.(Float64.(A[rows, c("t")]); digits = 4))); dt = ts[2] - ts[1]
            S = zeros(ComplexF64, length(ts))
            for (_, r) in byk, i in r
                j = findfirst(==(round(Float64(A[i, c("t")]); digits = 4)), ts); S[j] += complex(Float64(A[i, c("Re")]), Float64(A[i, c("Im")])) / length(byk)
            end
            for T in (0.30, 0.35, 0.40, 0.50)
                n = count(t -> t <= T + 1e-6, ts); n < 5 && continue; (T > ts[end] + 1e-6) && continue
                @printf(io, "%s,%s,%.2f,%.6f,%.6f,%d,%.6f\n", sysn, src, T, k[2], k[1], length(byk), lowest(S[1:n], dt))
            end
        end
    end
end
println("wrote exact4/star_lines.csv")
