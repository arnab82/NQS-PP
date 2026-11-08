#!/usr/bin/env julia
#=
combine_nqs_corr.jl -- pool the sample chunks of the PP-NQS correlation stage.

    julia combine_nqs_corr.jl <OUTDIR> <RUN_LABEL>

Reads OUTDIR/nqs_corr_<RUN_LABEL>_t*_s*.csv and writes OUTDIR/nqs_corr_<RUN_LABEL>_combined.csv with
one row per (time, site): the sample-weighted mean, the pooled per-sample standard deviation
(within-chunk variance plus the spread of chunk means), and err = sd/√(total samples).
=#
using Printf

function main(args)
    outdir, label = args[1], args[2]
    files = filter(f -> startswith(f, "nqs_corr_$(label)_t") && endswith(f, ".csv") && !occursin("combined", f),
                   readdir(outdir))
    isempty(files) && error("no chunk files for label $label in $outdir")
    # key (time, site) -> list of (n, mean_re, mean_im, sd_re, sd_im); plus metadata
    acc = Dict{Tuple{Float64,Int},Vector{NTuple{5,Float64}}}()
    meta = Dict{Tuple{Float64,Int},Tuple{Int,Int,Int}}()      # source_site, n_terms, n_groups
    obs = "xtx"
    for f in files
        lines = readlines(joinpath(outdir, f))
        hdr = split(lines[1], ','); col = Dict(String(h) => i for (i, h) in enumerate(hdr))
        for line in lines[2:end]
            p = split(line, ','); length(p) == length(hdr) || continue
            key = (round(parse(Float64, p[col["time"]]), digits = 6), parse(Int, p[col["site"]]))
            push!(get!(acc, key, NTuple{5,Float64}[]),
                  (parse(Float64, p[col["n_samples"]]), parse(Float64, p[col["Re"]]), parse(Float64, p[col["Im"]]),
                   parse(Float64, p[col["sd_Re"]]), parse(Float64, p[col["sd_Im"]])))
            meta[key] = (parse(Int, p[col["source_site"]]), parse(Int, p[col["n_terms"]]), parse(Int, p[col["n_groups"]]))
            obs = String(p[col["observable"]])
        end
    end
    out = joinpath(outdir, "nqs_corr_$(label)_combined.csv")
    open(out, "w") do io
        println(io, "time,source_site,site,observable,method,n_chunks,n_samples,n_terms,n_groups,Re,Im,sd_Re,sd_Im,err_Re,err_Im")
        for key in sort(collect(keys(acc)))
            v = acc[key]; n = sum(x[1] for x in v)
            mr = sum(x[1] * x[2] for x in v) / n; mi = sum(x[1] * x[3] for x in v) / n
            # pooled second moments: E[x²] = Σ n_k (sd_k² + mean_k²) / n
            sr = sqrt(max(sum(x[1] * (x[4]^2 + x[2]^2) for x in v) / n - mr^2, 0.0))
            si = sqrt(max(sum(x[1] * (x[5]^2 + x[3]^2) for x in v) / n - mi^2, 0.0))
            c, nt, ng = meta[key]
            @printf(io, "%.6f,%d,%d,%s,nqs_rbm,%d,%d,%d,%d,%.12g,%.12g,%.6g,%.6g,%.6g,%.6g\n",
                    key[1], c, key[2], obs, length(v), Int(n), nt, ng, mr, mi, sr, si, sr / sqrt(n), si / sqrt(n))
        end
    end
    println("combined $(length(files)) chunk files, $(length(acc)) (time, site) rows -> $out")
end

main(ARGS)
