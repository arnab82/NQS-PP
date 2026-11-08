#!/usr/bin/env julia
#=
bilayer_post.jl -- post-processing of a bilayer PP-NQS run: symmetrise, C_iso, layer channels, PSD-Prony bands.

    julia [--project=$PSD_PRONY_DIR] bilayer_post.jl <RESULTS_DIR> <TAG> [PSD_TMAX=0.35] [RANKS=1,2] [NLONG=400]

Inputs (from pp_nqs_fused.jl + combine_nqs_corr.jl):
    RESULTS_DIR/nqs_corr_xtx_<TAG>_combined.csv, nqs_corr_ztz_<TAG>_combined.csv (ztz optional)
    RESULTS_DIR/geometry_xtx_<TAG>_s1.csv … any geometry_*<TAG>*.csv  (site, cell_i, cell_j, basis, x, y)
Steps:
    1. lattice symmetrisation: C_j(t) averaged over all sites j′ in the same layer whose displacement from the
       source is a D4 image of j's (square layers, PBC); errors combined as err/√(orbit size)
    2. C_iso = (2 C^xx + C^zz)/3 (C^xx alone if no ztz) -> <TAG>_iso_sym.csv
    3. layer channels for every q = 2π(m, n)/L:  C_±(q,t) = C₁₁ ± C₁₂ (k_z = 0 / π), including propagated
       sampling errors -> <TAG>_channels.csv
    4. PSD-Prony (if PSDProny is loadable: PSD_PRONY_DIR or --project of the PSD-Prony repo) on C_± with t ≤ PSD_TMAX,
       for each rank in RANKS: poles -> <TAG>_poles.csv, extended signals (t ≤ (NLONG−1)·dt) -> <TAG>_extended.csv
       k_z = 0 at Γ is the conserved total spin.  Its pole is fixed at ω = 0, but its measured weight and error are
       retained: zero weight is a singlet diagnostic and must not be imposed by hand.
Rank 2 needs sampling errors that are independent between times (RESAMPLE=1 in pp_nqs_fused.jl).
=#
using Printf, LinearAlgebra

const HAVE_PRONY = let d = get(ENV, "PSD_PRONY_DIR", "")
    f = isempty(d) ? "" : joinpath(d, "src", "PSDProny.jl")
    if isfile(f)
        include(f); true
    else
        try
            @eval using PSDProny; true
        catch
            false
        end
    end
end
HAVE_PRONY && @eval using .PSDProny: psd_prony, extend_signal

kv(args, k, d) = (i = findfirst(a -> startswith(a, k * "="), args); i === nothing ? d : split(args[i], "=", limit = 2)[2])

function readcsv(path)
    lines = readlines(path); hdr = split(lines[1], ','); col = Dict(String(h) => i for (i, h) in enumerate(hdr))
    rows = [split(l, ',') for l in lines[2:end] if !isempty(l)]
    return col, rows
end

"time -> (C, err) vectors over sites."
function load_combined(path, N)
    col, rows = readcsv(path)
    C = Dict{Float64,Vector{ComplexF64}}(); E = Dict{Float64,Vector{Float64}}()
    for p in rows
        t = round(parse(Float64, p[col["time"]]), digits = 6); j = parse(Int, p[col["site"]])
        get!(() -> fill(NaN + 0im, N), C, t)[j] = complex(parse(Float64, p[col["Re"]]), parse(Float64, p[col["Im"]]))
        get!(() -> zeros(N), E, t)[j] = hypot(parse(Float64, p[col["err_Re"]]), parse(Float64, p[col["err_Im"]]))
    end
    ts = sort([t for (t, v) in C if !any(isnan, v)])
    return ts, [C[t] for t in ts], [E[t] for t in ts]
end

function main(args)
    R, tag = args[1], args[2]
    psd_tmax = parse(Float64, kv(args, "PSD_TMAX", "0.35"))
    ranks = parse.(Int, split(kv(args, "RANKS", "1,2"), ','))
    nlong = parse(Int, kv(args, "NLONG", "400"))
    gf = filter(f -> startswith(f, "geometry_") && occursin(tag, f) && endswith(f, ".csv"), readdir(R))
    isempty(gf) && error("no geometry_*$(tag)*.csv in $R (written by pp_nqs_fused.jl with LATTICE set)")
    gcol, grows = readcsv(joinpath(R, gf[1]))
    N = length(grows)
    gi(k) = [parse(Int, p[gcol[k]]) for p in grows]
    ci, cj, basis = gi("cell_i"), gi("cell_j"), gi("basis")
    Lx, Ly = parse(Int, grows[1][gcol["Lx"]]), parse(Int, grows[1][gcol["Ly"]])

    fx = joinpath(R, "nqs_corr_xtx_$(tag)_combined.csv"); fz = joinpath(R, "nqs_corr_ztz_$(tag)_combined.csv")
    tx, Cx, Ex = load_combined(fx, N)
    fcol, frows = readcsv(fx); src = parse(Int, frows[1][fcol["source_site"]])
    if isfile(fz)
        tz, Cz, Ez = load_combined(fz, N); ts = intersect(tx, tz)
        ix = [findfirst(==(t), tx) for t in ts]; iz = [findfirst(==(t), tz) for t in ts]
        Cs = [(2Cx[a] + Cz[b]) / 3 for (a, b) in zip(ix, iz)]; Es = [sqrt.(4Ex[a] .^ 2 .+ Ez[b] .^ 2) ./ 3 for (a, b) in zip(ix, iz)]
        name = "iso"
    else
        ts, Cs, Es, name = tx, Cx, Ex, "xx"
    end
    println("$tag: $N sites, $(Lx)x$(Ly) cells, source $src, $(length(ts)) times (t ≤ $(ts[end])), channel $name")

    # 1. D4 orbits of (displacement, layer) in square layers; Lx ≠ Ly keeps only the mirrors
    disp(j) = (mod(ci[j] - ci[src], Lx), mod(cj[j] - cj[src], Ly))
    imgs(d) = Lx == Ly ? [(a, b) for (a, b) in ((d[1], d[2]), (d[2], d[1]))
                          for a in (a, mod(-a, Lx)) for b in (b, mod(-b, Ly))] :
                         [(a, b) for a in (d[1], mod(-d[1], Lx)) for b in (d[2], mod(-d[2], Ly))]
    key(j) = (basis[j], minimum(imgs(disp(j))))
    orbit = Dict{Any,Vector{Int}}(); for j in 1:N; push!(get!(orbit, key(j), Int[]), j); end
    Cs = [begin
              out = similar(C); for (_, o) in orbit; out[o] .= sum(C[o]) / length(o); end; out
          end for C in Cs]
    Es = [begin
              out = similar(e); for (_, o) in orbit; out[o] .= sqrt(sum(abs2, e[o])) / length(o); end; out
          end for e in Es]
    open(joinpath(R, "$(tag)_$(name)_sym.csv"), "w") do io
        println(io, "time,source_site,site,observable,Re,Im,err")
        for (t, C, e) in zip(ts, Cs, Es), j in 1:N
            @printf(io, "%.6f,%d,%d,%s,%.12g,%.12g,%.4g\n", t, src, j, name, real(C[j]), imag(C[j]), e[j])
        end
    end
    println("  $(length(orbit)) symmetry classes")

    # 3. layer channels on the full q grid
    qs = [(2π * m / Lx, 2π * n / Ly) for n in 0:Ly-1 for m in 0:Lx-1]
    ph(q, j) = cis(q[1] * (ci[j] - ci[src]) + q[2] * (cj[j] - cj[src]))
    lsrc = basis[src]
    chan = Dict{Tuple{Int,String},Vector{ComplexF64}}()
    chanerr = Dict{Tuple{Int,String},Vector{Float64}}()
    for (iq, q) in enumerate(qs)
        c11 = [sum(ph(q, j) * C[j] for j in 1:N if basis[j] == lsrc) for C in Cs]
        c12 = [sum(ph(q, j) * C[j] for j in 1:N if basis[j] != lsrc) for C in Cs]
        # Diagonal propagation of the combined-run standard errors.  For publication errors, bootstrap the original
        # independent chunks through the same Fourier transform and fit; this column remains a useful online diagnostic.
        ec11 = [sqrt(sum(abs2, e[j] for j in 1:N if basis[j] == lsrc)) for e in Es]
        ec12 = [sqrt(sum(abs2, e[j] for j in 1:N if basis[j] != lsrc)) for e in Es]
        ech = hypot.(ec11, ec12)
        chan[(iq, "plus")] = c11 .+ c12; chan[(iq, "minus")] = c11 .- c12
        chanerr[(iq, "plus")] = ech; chanerr[(iq, "minus")] = ech
    end
    open(joinpath(R, "$(tag)_channels.csv"), "w") do io
        println(io, "channel,kx,ky,time,Re,Im,err")
        for (iq, q) in enumerate(qs), ch in ("plus", "minus"), (it, (t, v)) in enumerate(zip(ts, chan[(iq, ch)]))
            @printf(io, "%s,%.6f,%.6f,%.6f,%.12g,%.12g,%.4g\n",
                    ch, q[1], q[2], t, real(v), imag(v), chanerr[(iq, ch)][it])
        end
    end

    # 4. PSD-Prony
    if !HAVE_PRONY
        println("  PSDProny not available (set PSD_PRONY_DIR): channels written, no fits"); return
    end
    sel = findall(t -> t <= psd_tmax + 1e-9, ts); dt = ts[2] - ts[1]
    open(joinpath(R, "$(tag)_poles.csv"), "w") do io
        ext = open(joinpath(R, "$(tag)_extended.csv"), "w")
        println(io, "channel,kx,ky,rank,pole,omega,weight,omega_err,weight_err,tmax")
        println(ext, "channel,kx,ky,rank,time,Re,Im")
        for (iq, q) in enumerate(qs), ch in ("plus", "minus"), rk in ranks
            s = chan[(iq, ch)][sel]
            if ch == "plus" && iq == 1
                # H is SU(2)-invariant, so S_tot is conserved and this is an elastic ω=0 pole.  Its weight must be
                # measured: it vanishes for a singlet and is nonzero for a spin-contaminated variational state.
                @printf(io, "%s,%.6f,%.6f,%d,1,0,%.6g,0,%.4g,%.4f\n",
                        ch, q[1], q[2], rk, max(real(s[1]), 0.0), chanerr[(iq, ch)][sel[1]], ts[sel[end]])
                continue
            end
            m = try
                psd_prony(s; dt = dt, rank = rk)
            catch err
                @warn "PSD-Prony failed" ch q rk err; continue
            end
            for k in 1:m.rank
                @printf(io, "%s,%.6f,%.6f,%d,%d,%.6f,%.6g,NaN,NaN,%.4f\n",
                        ch, q[1], q[2], rk, k, m.frequencies[k], m.weights[k], ts[sel[end]])
            end
            for (n, v) in enumerate(extend_signal(m, nlong))
                @printf(ext, "%s,%.6f,%.6f,%d,%.4f,%.8g,%.8g\n", ch, q[1], q[2], rk, (n - 1) * dt, real(v), imag(v))
            end
        end
        close(ext)
    end
    println("  wrote $(tag)_{$(name)_sym,channels,poles,extended}.csv in $R (PSD-Prony t ≤ $psd_tmax, ranks $ranks)")
end

main(ARGS)
