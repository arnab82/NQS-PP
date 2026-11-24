# factor_sign.jl -- which factor of a trained 4x4 RBM x pair-product state carries the non-Marshall sign (J1-J2, J2 = 0.5)?
# For each state, three projected vectors on the full basis (same irrep projection as the state):
#   full  = P[ RBM x PP ]         (the trained state)
#   rbm   = P[ RBM ]              (pair product switched off, RBM parameters unchanged)
#   pp    = P[ PP ]               (RBM parameters set to zero, i.e. a constant; pair product unchanged)
# For each vector X (global phase aligned to the exact ground state):
#   W_anti(X)  = weight, under the FULL state's |psi|^2, of configurations where X has the sign opposite to the Marshall sign
#   agree(X)   = weight, under the EXACT |psi0|^2, of configurations where X has the same sign as the exact ground state
# Usage: J2=0.5 julia --project=<env> -t 4 factor_sign.jl <stem> <alpha> [<stem> <alpha> ...]
ENV["LATTICE"] = "j1j2"; ENV["LX"] = "4"; ENV["LY"] = "4"; ENV["J2"] = get(ENV, "J2", "0.5")
using PauliNQS, LinearAlgebra, Printf
l = lattice_from_env(); N = l.N; E0, ψ0 = exact_ground_state(l); ψ0 = ComplexF64.(ψ0)
Asub = [((q - 1) % 4 + (q - 1) ÷ 4) % 2 == 0 for q in 1:N]
marsh = [(-1)^count(q -> Asub[q] && ((i >> (q - 1)) & 1) == 0, 1:N) for i in 0:(1 << N) - 1]
align(v, ref) = v .* cis(-angle(sum(conj(ref[i]) * v[i] for i in eachindex(v))))      # remove the global phase relative to ref
function report(name, v, wfull)
    m = align(v, ψ0)
    anti = sum(wfull[i] for i in eachindex(m) if abs(m[i]) > 1e-14 && real(m[i] * marsh[i] * sign(real(ψ0[findmax(abs.(ψ0))[2]]) * marsh[findmax(abs.(ψ0))[2]])) < 0; init = 0.0)
    w0 = abs2.(ψ0) ./ sum(abs2, ψ0)
    agree = sum(w0[i] for i in eachindex(m) if abs(m[i]) > 1e-14 && real(m[i] * conj(ψ0[i])) > 0; init = 0.0)
    fid = abs2(dot(ψ0, v)) / (sum(abs2, v) * sum(abs2, ψ0))
    wown = abs2.(v) ./ sum(abs2, v)
    anti_own = sum(wown[i] for i in eachindex(m) if abs(m[i]) > 1e-14 && real(m[i] * marsh[i] * sign(real(ψ0[findmax(abs.(ψ0))[2]]) * marsh[findmax(abs.(ψ0))[2]])) < 0; init = 0.0)
    @printf("   %-5s  W_anti(under full |psi|^2) %6.3f %%   W_anti(own |psi|^2) %6.3f %%   sign agreement with exact %8.5f   fidelity %.5f\n", name, 100anti, 100anti_own, agree, fid)
end
w0 = abs2.(ψ0) ./ sum(abs2, ψ0)
report0 = sum(w0[i] for i in eachindex(ψ0) if real(ψ0[i] * marsh[i] * sign(real(ψ0[findmax(abs.(ψ0))[2]]) * marsh[findmax(abs.(ψ0))[2]])) < 0; init = 0.0)
@printf("exact ground state: anti-Marshall weight %.3f %%\n", 100report0)
for k in 1:2:length(ARGS)
    stem, α = ARGS[k], parse(Int, ARGS[k+1])
    PauliNQS.PG_CHARS[] = parse.(Float64, split(strip(read(stem * ".irrep", String)), ","))
    perms = best_point_group(l)
    sp = isfile(stem * ".spinparity") ? parse(Int, strip(read(stem * ".spinparity", String))) : 0
    sp != 0 && (perms = PauliNQS.with_spin_parity(perms, sp))
    sym = SymRBM(l, α * l.m; T = ComplexF64); read!(stem * ".sym", sym.p); r = rbm_for(l, α * l.m; T = ComplexF64); expand!(r, sym)
    isfile(stem * ".ppmeta") && occursin("MARSHALL=0", read(stem * ".ppmeta", String)) && (r.A .= false)
    pp = PauliNQS.PairProduct(l); PauliNQS.load_pp!(pp, stem * ".pp")
    PauliNQS.PPF[] = pp;      vfull = prbm_vector(r, perms)
    PauliNQS.PPF[] = nothing; vrbm = prbm_vector(r, perms)
    r0 = deepcopy(r); r0.a .= 0; r0.b .= 0; r0.W .= 0
    PauliNQS.PPF[] = pp;      vpp = prbm_vector(r0, perms)
    wfull = abs2.(vfull) ./ sum(abs2, vfull)
    println(basename(stem), "  (alpha = ", α, ", spin parity ", sp, ", Marshall prior ", any(r.A), ")")
    report("full", vfull, wfull); report("rbm", vrbm, wfull); report("pp", vpp, wfull)
end
