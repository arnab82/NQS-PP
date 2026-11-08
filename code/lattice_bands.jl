#!/usr/bin/env julia
#=
lattice_bands.jl -- bands of a small multi-band cluster (any lattice of lattices.jl) from short-time
correlators, against ED. Generalises bilayer_bands.jl to m basis sites and m sources.

    LATTICE=collinear1 LX=2 LY=2 J1=1 J2=0.5 julia --project=. -t 8 NQS/lattice_bands.jl <DATA_DIR> <TAG> [cut:tmax ...]

Inputs in DATA_DIR (source s = site s = basis s of cell (1,1)):
    exact_<TAG>_c<s>.csv                         test_lattice_trotter.jl, one per source
    results/nqs_corr_{xtx,ztz}_<TAG>_c<s>_cut<cut>_t1_s1.csv   pp_nqs_fused.jl (SOURCE_SITE=s), one per source
Basis-resolved correlator matrix (cell gauge, R = cell position):
    C_ss′(q,t) = Σ_{j ∈ basis s′} e^{iq·(R_j − R_s)} C^{(s)}_j(t),      C^{(s)}_j = ⟨σ_s(t) σ_j⟩
Fitted signals, each PSD: the diagonal C_ss(q,t) and the physical structure factor
    S(q,t) = Σ_{s,s′} e^{iq·(b_s′ − b_s)} C_ss′(q,t)                      (b_s = basis position)
PSD-Prony ranks 1..m on t ≤ tmax; ED reference: Lanczos spectra of the same operators.
Outputs in DATA_DIR/bands/: ed_<TAG>.csv, poles_<TAG>.csv, signals_<TAG>.csv, extended_<TAG>.csv
=#
const CLDIR = get(ENV, "NQS_CLUSTER_DIR", isdir(joinpath(@__DIR__, "cluster")) ? joinpath(@__DIR__, "cluster") : joinpath(@__DIR__, "..", "cluster"))
include(joinpath(CLDIR, "pp_nqs_lib.jl"))
include(joinpath(get(ENV, "PSD_PRONY_DIR", isdir(joinpath(@__DIR__, "psd_prony")) ? joinpath(@__DIR__, "psd_prony") :
                  isdir(joinpath(@__DIR__, "..", "psd_prony")) ? joinpath(@__DIR__, "..", "psd_prony") :
                                             "/Users/arnab/arnab/workspace/PSD-Prony"), "src", "PSDProny.jl")); using .PSDProny
using Printf, LinearAlgebra

const DIR, TAG = ARGS[1], ARGS[2]
const RUNS = [(split(a, ':')[1], parse(Float64, split(a, ':')[2])) for a in ARGS[3:end]]
const OUT = joinpath(DIR, "bands"); mkpath(OUT)
const DT = 0.05; const NEXT = 41
lat = lattice_from_env(); lat === nothing && error("set LATTICE")
N, m = lat.N, lat.m
Lx, Ly = lat.Lcell
R(j) = ((lat.cell[j][1] - 1) .* lat.a1) .+ ((lat.cell[j][2] - 1) .* lat.a2)
bpos(s) = lat.pos[s] .- R(s)                                      # basis offset (site s is in cell (1,1))
qs = [let b1 = 2π .* (lat.a2[2], -lat.a2[1]) ./ (lat.a1[1] * lat.a2[2] - lat.a1[2] * lat.a2[1]),
          b2 = 2π .* (-lat.a1[2], lat.a1[1]) ./ (lat.a1[1] * lat.a2[2] - lat.a1[2] * lat.a2[1])
          (mx / Lx) .* b1 .+ (ny / Ly) .* b2
      end for ny in 0:Ly-1 for mx in 0:Lx-1]
dotq(q, r) = q[1] * r[1] + q[2] * r[2]

"time -> N-vector C_j(t)."
function load_cj(path, recol, imcol; tmax = Inf)
    lines = readlines(path); h = split(lines[1], ','); c = Dict(String(x) => i for (i, x) in enumerate(h))
    out = Dict{Float64,Vector{ComplexF64}}()
    for l in lines[2:end]
        p = split(l, ','); t = round(parse(Float64, p[c["time"]]), digits = 6); t > tmax + 1e-9 && continue
        get!(() -> fill(NaN + 0im, N), out, t)[parse(Int, p[c["site"]])] = complex(parse(Float64, p[c[recol]]), parse(Float64, p[c[imcol]]))
    end
    ts = sort([t for (t, v) in out if !any(isnan, v)]); return ts, [out[t] for t in ts]
end

"C[s][k] = per-source data at time k → C_ss′(q, t) matrices (m×m) per q and time."
function cmatrix(Csrc, nt)
    [[begin
          M = zeros(ComplexF64, m, m)
          for s in 1:m, j in 1:N
              M[s, lat.basis[j]] += cis(dotq(q, R(j) .- R(s))) * Csrc[s][k][j]
          end
          M
      end for k in 1:nt] for q in qs]
end

signals(Mq, iq) = (q = qs[iq]; ph = [cis(dotq(q, bpos(s2) .- bpos(s1))) for s1 in 1:m, s2 in 1:m];
    merge(Dict("S" => [sum(ph .* M) for M in Mq], ("C$(s)$(s)" => [M[s, s] for M in Mq] for s in 1:m)...),
          m == 2 ? Dict("Cplus" => [(M[1, 1] + M[2, 2] + M[1, 2] + M[2, 1]) / 2 for M in Mq],
                        "Cminus" => [(M[1, 1] + M[2, 2] - M[1, 2] - M[2, 1]) / 2 for M in Mq]) :
          m == 3 ? Dict("Codd" => [(M[1, 1] + M[3, 3] - M[1, 3] - M[3, 1]) / 2 for M in Mq],
                        "Ceven" => [(M[1, 1] + M[3, 3] + M[1, 3] + M[3, 1]) / 2 for M in Mq]) :
          m == 4 ? Dict("CdAminus" => [(M[1, 1] + M[4, 4] - M[1, 4] - M[4, 1]) / 2 for M in Mq],     # Shastry–Sutherland:
                        "CdAplus" => [(M[1, 1] + M[4, 4] + M[1, 4] + M[4, 1]) / 2 for M in Mq],      # dimer A = sites 1–4,
                        "CdBminus" => [(M[2, 2] + M[3, 3] - M[2, 3] - M[3, 2]) / 2 for M in Mq]) :  # dimer B = 2–3
          Dict{String,Vector{ComplexF64}}()))

"""
QSYM=1 (single-site square-type cells): average each signal over the point-group images of q
(kx,ky) → (±kx,±ky), (±ky,±kx) on the lattice grid, which leaves the exact S(q,t) unchanged and
reduces the Monte Carlo noise by up to √8.
"""
function qsym_average(Mqs)
    get(ENV, "QSYM", "0") == "1" && m == 1 && Lx == Ly || return Mqs
    key(q) = (mod(round(Int, q[1] * Lx / 2π), Lx), mod(round(Int, q[2] * Ly / 2π), Ly))
    idx = Dict(key(q) => iq for (iq, q) in enumerate(qs))
    out = similar(Mqs)
    for (iq, q) in enumerate(qs)
        a, b = key(q)
        imgs = unique([idx[(mod(x, Lx), mod(y, Ly))] for (x, y) in ((a, b), (-a, b), (a, -b), (-a, -b), (b, a), (-b, a), (b, -a), (-b, -a))])
        out[iq] = [sum(Mqs[i][k] for i in imgs) / length(imgs) for k in eachindex(Mqs[iq])]
    end
    return out
end

function fit_all(name, Mqs, tmax, io, ext, sio)
    Mqs = qsym_average(Mqs)
    for (iq, q) in enumerate(qs)
        for (key, sig) in signals(Mqs[iq], iq)
            for (k, v) in enumerate(sig)
                @printf(sio, "%s,%s,%d,%.6f,%.6f,%.4f,%.10g,%.10g\n", name, key, iq, q[1], q[2], (k - 1) * DT, real(v), imag(v))
            end
            if real(sig[1]) < 1e-3 * N                    # total spin at Γ (singlet) etc.: zero weight
                @printf(io, "%s,%s,%d,%.6f,%.6f,0,1,0,0,%.3f\n", name, key, iq, q[1], q[2], tmax); continue
            end
            for rk in (haskey(ENV, "RANKS") ? parse.(Int, split(ENV["RANKS"], ',')) : (1:m))
                mdl = try psd_prony(sig; dt = DT, rank = rk) catch; continue end
                for p in 1:mdl.rank
                    @printf(io, "%s,%s,%d,%.6f,%.6f,%d,%d,%.6f,%.6g,%.3f\n", name, key, iq, q[1], q[2], rk, p, mdl.frequencies[p], mdl.weights[p], tmax)
                end
                for (n, v) in enumerate(extend_signal(mdl, NEXT))
                    @printf(ext, "%s,%s,%d,%d,%.4f,%.10g,%.10g\n", name, key, iq, rk, (n - 1) * DT, real(v), imag(v))
                end
            end
        end
    end
end

# ---------------------------------------------------------------- ED spectra of the same operators
function ed(io)
    E0, ψ = exact_ground_state(lat)
    zj(j) = [((i >> (j - 1)) & 1 == 1 ? -1.0 : 1.0) * ψ[i + 1] for i in 0:length(ψ)-1]
    xj(j) = (v = similar(ψ); for i in 0:length(ψ)-1; v[(i ⊻ (1 << (j - 1))) + 1] = ψ[i + 1]; end; v)
    chans = [(1 / 3, [zj(j) for j in 1:N]), (2 / 3, [xj(j) for j in 1:N])]     # iso = (2 xx + zz)/3
    for (iq, q) in enumerate(qs)
        ops = Dict("S" => [cis(dotq(q, lat.pos[j])) for j in 1:N],
                   ("C$(s)$(s)" => [lat.basis[j] == s ? cis(dotq(q, R(j))) : 0.0im for j in 1:N] for s in 1:m)...)
        sgn(par) = m == 2 ? (b -> b == 1 ? 1.0 : par) : (b -> b == 1 ? 1.0 : b == 3 ? par : 0.0)
        if m in (2, 3)                                    # symmetry channels (bonding/antibonding, trimer-end parity)
            names = m == 2 ? ("Cplus", "Cminus") : ("Ceven", "Codd")
            for (nm, par) in zip(names, (1.0, -1.0))
                ops[nm] = [cis(dotq(q, R(j))) * sgn(par)(lat.basis[j]) / sqrt(2) for j in 1:N]
            end
        end
        if m == 4                                         # Shastry–Sutherland dimer channels
            dw(b, pair, par) = b == pair[1] ? 1.0 : b == pair[2] ? par : 0.0
            for (nm, pair, par) in (("CdAminus", (1, 4), -1.0), ("CdAplus", (1, 4), 1.0), ("CdBminus", (2, 3), -1.0))
                ops[nm] = [cis(dotq(q, R(j))) * dw(lat.basis[j], pair, par) / sqrt(2) for j in 1:N]
            end
        end
        for (key, w) in ops, (cw, Z) in chans
            v = sum(w[j] .* Z[j] for j in 1:N)
            nv = norm(v); nv < 1e-8 && (@printf(io, "%d,%s,%.6f,%.6f,0,0\n", iq, key, q[1], q[2]); continue)
            V = [v / nv]; a = Float64[]; b = Float64[]
            for k in 1:parse(Int, get(ENV, "ED_ITERS", "80"))
                x = ComplexF64.(hmul_lattice(V[end], lat)); push!(a, real(dot(V[end], x)))
                for u in V; x .-= dot(u, x) .* u; end
                bk = norm(x); bk < 1e-10 && break; push!(b, bk); push!(V, x / bk)
            end
            ev = eigen(SymTridiagonal(a, b[1:length(a)-1]))
            for n in eachindex(ev.values)
                wt = cw * nv^2 * abs2(ev.vectors[1, n]); wt > 1e-4 * cw * nv^2 && @printf(io, "%d,%s,%.6f,%.6f,%.6f,%.6g\n", iq, key, q[1], q[2], ev.values[n] - E0, wt)
            end
        end
    end
end
edf = joinpath(OUT, "ed_$(TAG).csv")
isfile(edf) || open(io -> (println(io, "iq,signal,kx,ky,omega,weight"); ed(io)), edf, "w")

open(joinpath(OUT, "poles_$(TAG).csv"), "w") do io
    ext = open(joinpath(OUT, "extended_$(TAG).csv"), "w"); sio = open(joinpath(OUT, "signals_$(TAG).csv"), "w")
    println(io, "source,signal,iq,kx,ky,rank,pole,omega,weight,tmax")
    println(ext, "source,signal,iq,rank,time,Re,Im"); println(sio, "source,signal,iq,kx,ky,time,Re,Im")
    # exact Trotter (C^xx = C_iso exactly), short window and long window
    exs = map(1:m) do s
        f = joinpath(DIR, "exact_$(TAG)_c$(s).csv")
        tx, Cx = load_cj(f, "xx_re", "xx_im"); _, Cz = load_cj(f, "zz_re", "zz_im")
        (tx, [(2Cx[k] + Cz[k]) / 3 for k in eachindex(tx)])           # C_iso (= C^xx for a singlet)
    end
    for T in parse.(Float64, split(get(ENV, "EXACT_WINDOWS", "0.3,1.0"), ','))
        nt = count(<=(T + 1e-9), exs[1][1])
        fit_all("exact Trotter t≤$T", cmatrix([e[2][1:nt] for e in exs], nt), T, io, ext, sio)
    end
    for (cut, T) in RUNS
        f(ob, s) = joinpath(DIR, "results", "nqs_corr_$(ob)_$(TAG)_c$(s)_cut$(cut)_t1_s1.csv")
        all(s -> isfile(f("xtx", s)) && isfile(f("ztz", s)), 1:m) || (println("skip c=$cut: missing files"); continue)
        per = map(1:m) do s
            tx, Cx = load_cj(f("xtx", s), "Re", "Im"; tmax = T); tz, Cz = load_cj(f("ztz", s), "Re", "Im"; tmax = T)
            n = min(length(tx), length(tz)); (tx[1:n], [(2Cx[k] + Cz[k]) / 3 for k in 1:n])
        end
        nt = minimum(length(p[1]) for p in per)
        per[1][1][nt] < T - 1e-6 && (println("skip c=$cut: data only to t=$(per[1][1][nt])"); continue)
        fit_all("PP-NQS c=$cut t≤$T", cmatrix([p[2][1:nt] for p in per], nt), T, io, ext, sio)
    end
    close(ext); close(sio)
end
println("wrote ", OUT)
