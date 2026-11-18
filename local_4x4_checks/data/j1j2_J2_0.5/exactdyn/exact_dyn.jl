# exact_dyn.jl -- exact time evolution (no Pauli truncation, no sampling) of a saved 4x4 J1-J2 (J2 = 0.5) NQS state, and of
# the exact ground state, on the full 2^16 basis.  C^aa(j,t) = <v| e^{iHt} s^a_c e^{-iHt} s^a_j |v>, c = site 1, a = x, z.
# Output <tag>_signals.csv: kx,ky,t,Re,Im for C_iso(k,t) = (2C^xx + C^zz)/3 (same convention as compare_proj_exact.jl).
# Usage: STEM=<path stem> ALPHA=<a> [PP=1] [SPIN_PARITY=±1] TAG=<name> julia --project=<env> -t 8 exact_dyn.jl   (STEM=exact: ground state)
ENV["LATTICE"] = "j1j2"; ENV["LX"] = "4"; ENV["LY"] = "4"; ENV["J2"] = "0.5"
using PauliNQS, LinearAlgebra, Printf, Random
l = lattice_from_env(); N = l.N; L = 4; D = 1 << N
stem = ENV["STEM"]; tag = ENV["TAG"]
E0, ψ0 = exact_ground_state(l)
if stem == "exact"
    v = ComplexF64.(ψ0)
else
    ENV["PG_CHARS"] = strip(read(stem * ".irrep", String)); PauliNQS.PG_CHARS[] = parse.(Float64, split(ENV["PG_CHARS"], ","))
    α = parse(Int, ENV["ALPHA"]); T = ComplexF64; perms = best_point_group(l)
    sp = parse(Int, get(ENV, "SPIN_PARITY", "0")); sp != 0 && (perms = PauliNQS.with_spin_parity(perms, sp))
    sym = SymRBM(l, α * l.m; T = T); read!(stem * ".sym", sym.p); r = rbm_for(l, α * l.m; T = T); expand!(r, sym)
    if get(ENV, "PP", "0") == "1"
        PauliNQS.PPF[] = PauliNQS.PairProduct(l); PauliNQS.load_pp!(PauliNQS.PPF[], stem * ".pp")
    end
    # trained with MARSHALL=0 (<stem>.ppmeta): no Marshall sign prior on the RBM, as in pp_nqs_fused.jl
    isfile(stem * ".ppmeta") && occursin("MARSHALL=0", read(stem * ".ppmeta", String)) && (r.A .= false)
    v = prbm_vector(r, perms)
end
E = real(dot(v, hmul_lattice(v, l)))
@printf("%s: E/N = %.6f (Pauli), exact %.6f, rel err %+.4f %%, fidelity %.5f\n", tag, E / N, E0 / N, 100 * (E - E0) / abs(E0), abs2(dot(ψ0, v)))
H(x) = hmul_lattice(x, l)
function expstep(x, dt; m = 30)                       # e^{-iH dt} x by Lanczos
    β = norm(x); V = zeros(ComplexF64, length(x), m); a = zeros(m); b = zeros(m - 1); V[:, 1] = x / β; k = m
    for j in 1:m
        w = H(V[:, j]); a[j] = real(dot(V[:, j], w)); w .-= a[j] .* V[:, j]; j > 1 && (w .-= b[j-1] .* V[:, j-1])
        for i in 1:j; w .-= dot(V[:, i], w) .* V[:, i]; end
        if j < m; nb = norm(w); nb < 1e-12 && (k = j; break); b[j] = nb; V[:, j+1] = w / nb; end
    end
    F = eigen(SymTridiagonal(a[1:k], b[1:k-1])); c = F.vectors * (exp.(-im * dt .* F.values) .* F.vectors[1, :])
    β .* (V[:, 1:k] * c)
end
flipx(x, j) = (y = similar(x); m = 1 << (j - 1); for i in 0:length(x)-1; y[(i ⊻ m) + 1] = x[i + 1]; end; y)
zsgn(x, j) = (m = 1 << (j - 1); [((i & m) != 0 ? -1 : 1) * x[i + 1] for i in 0:length(x)-1])
coord(q) = ((q - 1) % L, (q - 1) ÷ L)          # row-major, as compare_proj_exact.jl
dt = 0.05; nt = 20                               # t = 0 ... 1.0 (code time)
C = zeros(ComplexF64, nt + 1, N, 2)
for (ia, op) in enumerate((flipx, zsgn))
    a = copy(v); bs = [op(v, j) for j in 1:N]
    for it in 0:nt
        oa = op(a, 1)
        for j in 1:N; C[it + 1, j, ia] = dot(oa, bs[j]); end
        it == nt && break
        a = expstep(a, dt); Threads.@threads for j in 1:N; bs[j] = expstep(bs[j], dt); end
    end
end
open("$(tag)_signals.csv", "w") do io
    println(io, "kx,ky,t,Re,Im")
    for my in 0:L-1, mx in 0:L-1, it in 0:nt
        kx, ky = 2π * mx / L, 2π * my / L
        s = sum(cis(kx * coord(j)[1] + ky * coord(j)[2]) * (2C[it + 1, j, 1] + C[it + 1, j, 2]) / 3 for j in 1:N) / N
        @printf(io, "%.6f,%.6f,%.4f,%.10g,%.10g\n", kx, ky, it * dt, real(s), imag(s))
    end
end
println("wrote $(tag)_signals.csv")
