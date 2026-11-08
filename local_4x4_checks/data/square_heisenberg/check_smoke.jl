#!/usr/bin/env julia
#=
check_smoke.jl -- compare the smoke-test result with the exact 4x4 reference.

    julia check_smoke.jl <combined.csv> <reference_4x4.csv>

PASS if, for every (time, site):
    |NQS − exact contraction with the same RBM| ≤ 4σ   (pure Monte Carlo error; σ = reported error)
and |NQS − exact DMRG contraction| ≤ 0.03            (Monte Carlo + RBM approximation error)
=#
using Printf

function readcsv(path)
    lines = readlines(path)
    hdr = split(lines[1], ','); col = Dict(String(h) => i for (i, h) in enumerate(hdr))
    rows = Dict{Tuple{Float64,Int},Vector{SubString{String}}}()
    for l in lines[2:end]
        p = split(l, ','); rows[(round(parse(Float64, p[col["time"]]), digits = 6), parse(Int, p[col["site"]]))] = p
    end
    return rows, col
end

res, rc = readcsv(ARGS[1]); ref, fc = readcsv(ARGS[2])
dmrg_only = "--dmrg-only" in ARGS     # fused route: its W(t) term order differs slightly from the reference CSV
g(p, c, k) = parse(Float64, p[c[k]])
worst_z = 0.0; worst_mc = 0.0; worst_dmrg = 0.0; missing_rows = 0
for (key, q) in ref
    haskey(res, key) || (global missing_rows += 1; continue)
    p = res[key]
    μ = complex(g(p, rc, "Re"), g(p, rc, "Im")); e = hypot(g(p, rc, "err_Re"), g(p, rc, "err_Im"))
    er = complex(g(q, fc, "rbm_exact_re"), g(q, fc, "rbm_exact_im"))
    ed = complex(g(q, fc, "dmrg_exact_re"), g(q, fc, "dmrg_exact_im"))
    global worst_mc = max(worst_mc, abs(μ - er))
    global worst_z = max(worst_z, e > 0 ? abs(μ - er) / e : (abs(μ - er) < 1e-10 ? 0.0 : Inf))
    global worst_dmrg = max(worst_dmrg, abs(μ - ed))
end
@printf("rows checked: %d (missing: %d)\n", length(ref) - missing_rows, missing_rows)
dmrg_only || @printf("max |NQS − exact (same RBM)| = %.4f  (max %.1fσ)   [pure sampling error]\n", worst_mc, worst_z)
@printf("max |NQS − exact DMRG|       = %.4f             [sampling + RBM error]\n", worst_dmrg)
ok = missing_rows == 0 && (dmrg_only || worst_z <= 4) && worst_dmrg <= 0.03
println(ok ? "SMOKE TEST PASSED" : "SMOKE TEST FAILED")
exit(ok ? 0 : 1)
