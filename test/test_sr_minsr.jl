# SR (P × P) and minSR (N_s × N_s) give the same projected-RBM update (push-through identity); difference ~1e-12.
const NQS = joinpath(@__DIR__, "..", "code")
include(joinpath(NQS, "cluster", "pp_nqs_lib.jl")); include(joinpath(NQS, "projected.jl"))
using Printf
for L in (4, 6)
ENV["LATTICE"]="j1j2"; ENV["LX"]=string(L); ENV["LY"]=string(L); ENV["J2"]="0.5"
l = lattice_from_env(); α = 4; T = ComplexF64; perms = best_point_group(l)
sym = SymRBM(l, α; σ0 = 0.05, rng = Xoshiro(3), T = T); r = rbm_for(l, α; T = T); expand!(r, sym)
sy2 = SymRBM(sym.idx, copy(sym.p)); r2 = deepcopy(r); expand!(r2, sy2); p0 = copy(sym.p)
a = psr_step!(r, sym, perms, l.bonds, l.J; nsamples = 1000, rng = Xoshiro(9), s2_lambda = 4.0, sr_mode = :minsr, max_step = 10.0)
b = psr_step!(r2, sy2, perms, l.bonds, l.J; nsamples = 1000, rng = Xoshiro(9), s2_lambda = 4.0, sr_mode = :sr, max_step = 10.0)
rd = norm(sym.p - sy2.p) / norm(sym.p - p0)
@printf("L=%d P=%d Ns=1000: E %.6f vs %.6f  S2 %.4f vs %.4f | step norm %.3e, rel diff SR vs minSR %.1e -> %s\n", L, length(p0), a[1], b[1], a[5], b[5],
        norm(sym.p - p0), rd, rd < 1e-8 ? "PASS" : "FAIL")
end
