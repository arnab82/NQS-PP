# s2_eval.jl -- exact E, fidelity and <S^2_tot> of saved 4x4 J1-J2 (J2 = 0.5) states on the full 2^16 basis.
# Also the Marshall-sign overlap  <s>_M = sum_sigma |psi|^2 cos(arg psi(sigma) - arg M(sigma)),  M = (-1)^{N_up on sublattice A},
# maximised over a global phase (sign convention), for the state and for the exact ground state.
# Usage: julia --project=<env> -t 8 s2_eval.jl <stem> <alpha> <pp 0/1> [<stem> <alpha> <pp> ...]   (spin parity read from <stem>.spinparity)
ENV["LATTICE"] = "j1j2"; ENV["LX"] = "4"; ENV["LY"] = "4"; ENV["J2"] = get(ENV, "J2", "0.5")   # J2 from the environment (default 0.5)
using PauliNQS, LinearAlgebra, Printf
l = lattice_from_env(); N = l.N; E0, ψ0 = exact_ground_state(l)
Asub = [((q - 1) % 4 + (q - 1) ÷ 4) % 2 == 0 for q in 1:N]           # row-major 4x4, checkerboard sublattice A
marsh = [(-1)^count(q -> Asub[q] && ((i >> (q - 1)) & 1) == 0, 1:N) for i in 0:(1 << N) - 1]   # bit 0 = up
msign(v) = (z = sum(v[i] * marsh[i] * abs(v[i]) for i in eachindex(v) if v[i] != 0); abs(z) / sum(abs2, v))   # |sum |psi| psi M| / sum |psi|^2
@printf("exact ground state: Marshall overlap %.5f\n", msign(ComplexF64.(ψ0)))
function dumpphase(v, file)        # weight |psi|^2 and phase arg(psi M) minus the global phase, nonzero amplitudes only
    zg = angle(sum(v[i] * marsh[i] * abs(v[i]) for i in eachindex(v) if v[i] != 0)); w = abs2.(v) ./ sum(abs2, v)
    open(file, "w") do io; println(io, "w,phi"); for i in eachindex(v); w[i] > 1e-14 && println(io, w[i], ",", angle(v[i] * marsh[i] * cis(-zg))); end; end
end
haskey(ENV, "PHASEDIR") && dumpphase(ComplexF64.(ψ0), joinpath(ENV["PHASEDIR"], "phase_exact4.csv"))
function pairmul(v, N)
    out = zeros(eltype(v), length(v))
    Threads.@threads for i in 0:length(v)-1
        acc = zero(eltype(v))
        @inbounds for a in 1:N-1, b in a+1:N
            acc += ((i >> (a - 1)) & 1) == ((i >> (b - 1)) & 1) ? v[i + 1] : -v[i + 1] + 2v[(i ⊻ ((1 << (a - 1)) | (1 << (b - 1)))) + 1]
        end
        out[i + 1] = acc
    end
    out
end
for k in 1:3:length(ARGS)
    stem, α, pp = ARGS[k], parse(Int, ARGS[k+1]), ARGS[k+2] == "1"
    PauliNQS.PG_CHARS[] = parse.(Float64, split(strip(read(stem * ".irrep", String)), ","))
    perms = best_point_group(l)
    sp = isfile(stem * ".spinparity") ? parse(Int, strip(read(stem * ".spinparity", String))) : 0
    sp != 0 && (perms = PauliNQS.with_spin_parity(perms, sp))
    sym = SymRBM(l, α * l.m; T = ComplexF64); read!(stem * ".sym", sym.p); r = rbm_for(l, α * l.m; T = ComplexF64); expand!(r, sym)
    PauliNQS.PPF[] = nothing
    if pp; PauliNQS.PPF[] = PauliNQS.PairProduct(l); PauliNQS.load_pp!(PauliNQS.PPF[], stem * ".pp"); end
    isfile(stem * ".ppmeta") && occursin("MARSHALL=0", read(stem * ".ppmeta", String)) && (r.A .= false)
    v = prbm_vector(r, perms); E = real(dot(v, hmul_lattice(v, l))); S2 = 3N / 4 + 0.5 * real(dot(v, pairmul(v, N)))
    Hv = hmul_lattice(v, l); var = real(dot(Hv, Hv)) - E^2
    haskey(ENV, "PHASEDIR") && dumpphase(v, joinpath(ENV["PHASEDIR"], "phase_" * basename(stem) * ".csv"))
    @printf("%-60s sp=%+d  dE %+.3f %%  var/N %.4f  F %.5f  S2 %.4f  Marshall %.5f\n", basename(stem), sp, 100 * (E - E0) / abs(E0), var / N, abs2(dot(ψ0, v)), S2, msign(v))
end
