# ed_j1j2_dsf.jl -- exact S^zz(k, omega) of the square-lattice J1-J2 Heisenberg model on L x L (periodic) by Lanczos (XDiag 0.6).
# (user 2026-11-30: exact 6x6 spectra at J2/J1 = 0.2 and 0.3 for the zone-boundary trend; tested on 4x4 against exact time evolution)
#
#   H = J1 sum_<ij> S_i.S_j + J2 sum_<<ij>> S_i.S_j   (spin-1/2 operators; energies and frequencies in units of J1)
#
# Ground state in S^z = 0, total momentum k = 0 (translation group). For each momentum k on the list:
#   |A_k> = S^z(k)|0>,  S^z(k) = symmetrize(Op("Sz",1), irrep_k) = (1/N) sum_j e^{...} S^z_j   (XDiag convention),
#   Lanczos from |A_k>/|A_k| in the momentum-k block -> tridiagonal (alpha, beta) -> poles omega_n = E_n - E0, weights |<n|A_k>|^2.
# With SU(2) symmetry S^zz = S^xx, so these are also the poles of our C_iso.
# Outputs (rewritten after every momentum, so a killed run keeps the momenta already done):
#   OUT_poles.csv    L,J2,kx,ky,m,n,E0,S_ed,niter,pole,omega,weight     (weight normalised to sum 1 per k; S_ed = N |A_k|^2)
#   OUT_signals.csv  L,kx,ky,real,t,Re,Im   C(k,t)/C(k,0) = sum_n w_n exp(-i 4 omega_n t) on t = 0:DT:TMAX (code time, as our signals)
#
#   L=4 J2=0.5 KSET=all NITER=200 OUT=ed_4x4_J0.5 julia --project=. -t 8 ed_j1j2_dsf.jl
#   L=6 J2=0.3 KSET=path NITER=300 OUT=ed_6x6_J0.3 julia --project=. -t 64 ed_j1j2_dsf.jl      (KSET=path: the 11 Ferrari-Becca path momenta)
using XDiag, LinearAlgebra, Printf

const L = parse(Int, get(ENV, "L", "4")); const N = L * L
const J2 = parse(Float64, get(ENV, "J2", "0.5"))
const NITER = parse(Int, get(ENV, "NITER", "200"))
const OUT = get(ENV, "OUT", "ed_$(L)x$(L)_J$(J2)")
const TMAX = parse(Float64, get(ENV, "TMAX", "1.0")); const DT = 0.05
const KSET = get(ENV, "KSET", "all")
const ONLY = get(ENV, "KONLY", "")            # optional "m,n" to run one momentum (one cluster job per momentum)

site(x, y) = 1 + mod(x, L) + L * mod(y, L)

function hamiltonian()
    ops = OpSum()
    for y in 0:L-1, x in 0:L-1
        s = site(x, y)
        ops += "J1" * Op("SdotS", [s, site(x + 1, y)])
        ops += "J1" * Op("SdotS", [s, site(x, y + 1)])
        if J2 != 0
            ops += "J2" * Op("SdotS", [s, site(x + 1, y + 1)])
            ops += "J2" * Op("SdotS", [s, site(x + 1, y - 1)])
        end
    end
    ops["J1"] = 1.0
    J2 != 0 && (ops["J2"] = J2)
    return ops
end

# translation group T_(a,b): site (x,y) -> (x+a, y+b); momentum k = 2pi (m,n)/L has character exp(i k.(a,b))
function translations()
    shifts = [(a, b) for b in 0:L-1 for a in 0:L-1]
    perms = [Permutation([site(x + a, y + b) for y in 0:L-1 for x in 0:L-1]) for (a, b) in shifts]
    return PermutationGroup(perms), shifts
end
irrep(G, shifts, m, n) = Representation(G, [exp(2im * pi * (m * a + n * b) / L) for (a, b) in shifts])

# momenta: all L^2, or the Ferrari-Becca path (pi/2,pi/2)-(pi,0)-(pi,pi)-(pi/2,pi/2)-(0,0)-(0,pi) on the L x L grid (6x6: 11 points)
function kset()
    KSET == "all" && return [(m, n) for n in 0:L-1 for m in 0:L-1]
    pts = Tuple{Int,Int}[]
    for m in 0:L-1, n in 0:L-1
        kx, ky = 2pi * m / L, 2pi * n / L
        onpath = (isapprox(kx + ky, pi; atol = 1e-9) && kx >= pi / 2 - 1e-9 && kx <= pi + 1e-9) ||   # Sigma - X (zone boundary)
                 (isapprox(kx, pi; atol = 1e-9) && ky <= pi + 1e-9) ||                                # X - M
                 (isapprox(kx, ky; atol = 1e-9) && kx <= pi + 1e-9) ||                                # M - Sigma - Gamma (diagonal)
                 (m == 0 && ky < pi - 1e-9)                                                           # Gamma - X' (X' = X by C4v, not repeated)
        onpath && push!(pts, (m, n))
    end
    return pts
end

function main()
    ops = hamiltonian(); G, shifts = translations()
    t0 = time()
    b0 = Spinhalf(N, N ÷ 2, irrep(G, shifts, 0, 0))
    e0, gs = eig0(ops, b0); make_complex!(gs)
    @printf("L=%d J2=%.3f  E0=%.10f  E0/N=%.8f  (%.1f s)\n", L, J2, e0, e0 / N, time() - t0); flush(stdout)
    ks = isempty(ONLY) ? kset() : [Tuple(parse.(Int, split(ONLY, ",")))]
    fp = OUT * "_poles.csv"; fs = OUT * "_signals.csv"
    isfile(fp) || open(fp, "w") do f; println(f, "L,J2,kx,ky,m,n,E0,S_ed,niter,pole,omega,weight"); end
    isfile(fs) || open(fs, "w") do f; println(f, "L,kx,ky,real,t,Re,Im"); end
    ts = collect(0:DT:TMAX + 1e-9)
    for (m, n) in ks
        kx, ky = 2pi * m / L, 2pi * n / L; t1 = time()
        Sq = symmetrize(Op("Sz", 1), irrep(G, shifts, m, n))
        A = apply(Sq, gs); nrm = norm(A)
        if nrm < 1e-10                                      # Gamma: S^z(0) commutes with H, no weight
            @printf("k=(%d,%d): no weight\n", m, n); flush(stdout); continue
        end
        A /= nrm
        r = eigvals_lanczos_inplace(ops, A; neigvals = 1, precision = 1e-14, max_iterations = NITER)
        α = real.(r.alphas); β = real.(r.betas); nα = length(α)
        T = SymTridiagonal(α, β[1:nα-1]); es, U = eigen(T)
        w = abs2.(U[1, :]); ω = es .- e0
        S_ed = N * nrm^2
        open(fp, "a") do f
            for i in eachindex(ω)
                w[i] > 1e-10 && @printf(f, "%d,%.3f,%.6f,%.6f,%d,%d,%.10f,%.8f,%d,%d,%.8f,%.10e\n", L, J2, kx, ky, m, n, e0, S_ed, nα, i, ω[i], w[i])
            end
        end
        open(fs, "a") do f
            for t in ts
                c = sum(w .* exp.(-4im .* ω .* t)) / sum(w)
                @printf(f, "%d,%.9f,%.9f,0,%.4f,%.10e,%.10e\n", L, kx, ky, t, real(c), imag(c))
            end
        end
        ok = [i for i in eachindex(ω) if w[i] / sum(w) >= 0.2 && ω[i] > 0.05]; lo = isempty(ok) ? NaN : minimum(ω[ok])
        @printf("k=(%d,%d)=(%.3f,%.3f)pi  S=%.5f  Lanczos %d steps  lowest(>=20%%)=%.5f  (%.1f s)\n",
                m, n, kx / pi, ky / pi, S_ed, nα, lo, time() - t1); flush(stdout)
    end
end

main()
