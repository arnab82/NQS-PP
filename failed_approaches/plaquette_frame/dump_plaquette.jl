# dump_plaquette.jl -- write log ψ̃(σ) of a trained plaquette-frame RBM (train_plaquette.jl) for every S^z = 0 configuration
# of a small lattice (N ≤ 20), for exact checks (energy, ⟨S²⟩, fidelity, exact dynamics) after rotating back with U.
#   L=4 J2=0.5 F=16 STEM=<stem> [U_FILE=...] julia --project=../../code/env dump_plaquette.jl <out.txt>
# Line format: s  Re log ψ̃  Im log ψ̃, with s the plaquette-major basis index (plaquette p = 1 in the most significant
# 4 bits; corner k of a plaquette at bit 3 − k; bit 0 = up), the convention of plaquette_frame.jl.
include(joinpath(@__DIR__, "plaquette_frame.jl"))
L = parse(Int, get(ENV, "L", "4")); J2 = parse(Float64, get(ENV, "J2", "0.5")); F = parse(Int, get(ENV, "F", "16"))
umat = haskey(ENV, "U_FILE") ? permutedims(reshape(parse.(Float64, split(read(ENV["U_FILE"], String))), 16, 16)) : nothing
l = PFLattice(L, J2; umat = umat); r = PFRBM(l, F)
v = Vector{ComplexF64}(undef, nparams(r)); read!(ENV["STEM"] * get(ENV, "EXT", ".pf"), v); setp!(r, l, v)
θ = zeros(ComplexF64, length(r.bt)); cfg = zeros(Int, l.Np)
open(ARGS[1], "w") do f
    for s in 0:(1 << l.N)-1
        count_ones(s) == l.N ÷ 2 || continue
        for p in 1:l.Np; cfg[p] = (s >> (4 * (l.Np - p))) & 15; end
        theta!(θ, r, cfg); lp = logpsi(r, θ, cfg); println(f, s, " ", real(lp), " ", imag(lp))
    end
end
@printf("wrote %s (exact E/N of this state %.6f S·S)\n", ARGS[1], pf_exact_energy(r, l))
