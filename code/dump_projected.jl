#!/usr/bin/env julia
# dump_projected.jl -- exact state vector of a trained point-group-projected RBM (optionally × pair product) on a small
# lattice (N ≤ 20), for exact checks: energy, ⟨S²⟩, fidelity, exact dynamics. Same loading as check_projected.jl.
#   LATTICE=j1j2 LX=4 LY=4 J2=0.5 ALPHA=4 COMPLEX=1 STEM=<stem> julia --project=env dump_projected.jl <out.txt>
# Output: lines "i Re ψ Im ψ" for every basis state i with nonzero amplitude, normalised; basis convention of
# nqs_core.jl (site j at bit j − 1, bit 1 = σ = −1); lattices.jl site order (j1j2_square: j = x + L y + 1).
include(joinpath(@__DIR__, "cluster", "pp_nqs_lib.jl")); include(joinpath(@__DIR__, "projected.jl"))
using Printf
l = lattice_from_env(); l.N <= 20 || error("exact vector only for N ≤ 20")
VPRIOR[] = phase_prior(l); α = env_int("ALPHA", 4); T = env_bool("COMPLEX", false) ? ComplexF64 : Float64; stem = ENV["STEM"]
isfile(stem * ".irrep") && (ENV["PG_CHARS"] = strip(read(stem * ".irrep", String)))
perms = load_spin_parity(best_point_group(l), stem); sym = SymRBM(l, α * l.m; T = T); read!(stem * ".sym", sym.p); r = rbm_for(l, α * l.m; T = T)
if isfile(stem * ".pp")
    PPF[] = load_pp!(PairProduct(l), stem * ".pp")
    isfile(stem * ".ppmeta") && occursin("MARSHALL=0", read(stem * ".ppmeta", String)) && (r.A .= false)
end
isfile(stem * ".jas") && (JASF[] = load_jas!(ProjJastrow(l), stem * ".jas"))
expand!(r, sym)
v = prbm_vector(r, perms); E0, ψ0 = exact_ground_state(l); E = real(dot(v, hmul_lattice(v, l)))
open(ARGS[1], "w") do f
    for i in eachindex(v); abs(v[i]) > 0 && println(f, i - 1, " ", real(v[i]), " ", imag(v[i])); end
end
@printf("wrote %s: E/N = %.6f (S·S), exact %.6f, ΔE %+.3f %%, fidelity %.5f\n", ARGS[1], E / 4l.N, E0 / 4l.N, 100 * (E - E0) / abs(E0), abs2(dot(ψ0, v)))
