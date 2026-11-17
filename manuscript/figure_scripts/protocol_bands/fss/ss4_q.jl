# S(M,t) of the 16-site Shastry–Sutherland cluster from the 4-source exact-evolution files (compare_ss_exact.jl formula)
const NQS = "/Users/arnab/arnab/workspace/NQS-PP/code"
using PauliNQS, PauliOperators, LinearAlgebra, Random, Printf, Statistics; using Printf
const QX = parse(Float64, ARGS[2]) * π; const QY = parse(Float64, ARGS[3]) * π
B = "/Users/arnab/arnab/workspace/NQS-PP/local_4x4_checks/data/shastry_sutherland/bands"
open(ARGS[1], "w") do io
    println(io, "L,kx,ky,real,t,Re,Im,jp,src")
    for jp in ("0.63", "0.72", "0.80"), src in ("exact", "proj")
        ENV["LATTICE"] = "shastry_sutherland"; ENV["LX"] = "2"; ENV["LY"] = "2"; ENV["J1"] = "1"; ENV["J2"] = jp
        lat = lattice_from_env(); N = lat.N; m = lat.m; d = jp == "0.63" ? B : joinpath(B, "jp" * jp)
        acc = Dict{Float64,ComplexF64}()
        for s in 1:m
            lines = readlines(joinpath(d, "$(src)_ss4_c$(s).csv")); h = split(lines[1], ','); c = Dict(String(x) => i for (i, x) in enumerate(h))
            for l in lines[2:end]
                p = split(l, ','); t = round(parse(Float64, p[c["time"]]), digits = 6); j = parse(Int, p[c["site"]])
                C = (2complex(parse(Float64, p[c["xx_re"]]), parse(Float64, p[c["xx_im"]])) + complex(parse(Float64, p[c["zz_re"]]), parse(Float64, p[c["zz_im"]]))) / 3
                r = lat.pos[j] .- lat.pos[s]   # source s = basis site s of cell (1,1)
                acc[t] = get(acc, t, 0im) + cis(QX * r[1] + QY * r[2]) * C / m
            end
        end
        for t in sort(collect(keys(acc))); @printf(io, "4,%.9f,%.9f,0,%.4f,%.10e,%.10e,%s,%s\n", QX, QY, t, real(acc[t]), imag(acc[t]), jp, src); end
    end
end
