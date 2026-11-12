#!/usr/bin/env julia
#=
dimer_pp_exact.jl -- truncated Pauli propagation contracted EXACTLY with a dimer-singlet product state |D⟩ (the exact
Shastry–Sutherland ground state for J′/J ≲ 0.675, any size): no NQS, no sampling. Same Strang order and truncation as
pp_nqs_fused.jl, so the only approximation is the Pauli truncation; converged in cutoff and weight it is the exact-state
reference for the bands at sizes beyond exact diagonalization (6×6, 8×8, ...).

⟨D|Q|D⟩ factorises over dimers: a Hermitian Pauli string Q restricted to a dimer (a, b) gives ⟨s|σ^α_a σ^β_b|s⟩ =
1 (II), −δ_αβ (α, β ∈ X, Y, Z), 0 otherwise. For C_j(t) = Σ_P c_P ⟨D|P σ^μ_j|D⟩ a term P contributes only if exactly one
dimer is "bad" (pattern not II / αα) and j lies on it: σ^μ_j repairs that dimer; with zero bad dimers P σ^μ_j breaks
j's own dimer. So per term one pass over the dimers and at most two evaluations.

    LATTICE=shastry_sutherland LX=3 LY=3 J1=1 J2=0.63 PAULI_CUTOFF=1e-5 WEIGHT_TRUNCATION=8 \
        julia --project=. -t 8 dimer_pp_exact.jl <source> <t_max> <out.csv>
DIMERS: bonds with coupling J1 (the Shastry–Sutherland dimers). CHANNELS=x or z: propagate one channel only (the other
columns are NaN); CHANNELS=xz (default) both. DENSE_CHECK=1 (N ≤ 20): also contract with the dense
dimer-product vector (contract_dense_wht) and print the largest difference — validates the factorised formula.
Writes time,site,xx_re,xx_im,zz_re,zz_im,n_terms_x,n_terms_z (format of test_lattice_trotter.jl).
=#
include(joinpath(@__DIR__, "pp_nqs_lib.jl"))
using PauliOperators, Printf
include(joinpath(@__DIR__, "lattices_pauli.jl"))

function strang_step!(W, H_terms, dt, tr)
    for (P, h) in H_terms; evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    for (P, h) in Iterators.reverse(H_terms); evolve!(W, P, real(h) * dt); truncate!(W, tr); end
    return W
end

# single-site Paulis: 0 = I, 1 = X, 2 = Y, 3 = Z, from the (z, x) bits of a Hermitian Pauli string
@inline pcode(z::Bool, x::Bool) = x ? (z ? 2 : 1) : (z ? 3 : 0)
"Pauli code (0 I, 1 X, 2 Y, 3 Z) of site s in the string with bit masks x, z."
@inline function site_code(x::Unsigned, z::Unsigned, s::Int)
    xb = isodd(x >> (s - 1)); zb = isodd(z >> (s - 1))
    return xb ? (zb ? 2 : 1) : (zb ? 3 : 0)
end
"σ^p σ^m = phase · σ^r (single site)."
@inline function pmul(p::Int, m::Int)
    p == 0 && return (1.0 + 0im, m); m == 0 && return (1.0 + 0im, p); p == m && return (1.0 + 0im, 0)
    r = 6 - p - m                                                  # the third Pauli
    cyc = (p == 1 && m == 2) || (p == 2 && m == 3) || (p == 3 && m == 1)   # XY = iZ, YZ = iX, ZX = iY
    return (cyc ? 1.0im : -1.0im, r)
end
"⟨s|σ^α σ^β|s⟩ for the singlet."
@inline dimer_ev(α::Int, β::Int) = (α == 0 && β == 0) ? 1.0 : (α == β && α != 0 ? -1.0 : 0.0)

"Product of the good-dimer expectation values, the index of the first bad dimer and the number of bad dimers."
function dimer_scan(x::Unsigned, z::Unsigned, dimers)
    g = 1.0; bad = 0; nbad = 0
    for k in eachindex(dimers)
        p, q = dimers[k]
        αk = site_code(x, z, p); βk = site_code(x, z, q)
        v = (αk == 0 && βk == 0) ? 1.0 : (αk == βk ? -1.0 : 0.0)      # = dimer_ev, written inline: calling the helper
                                                                    # here was miscompiled on Julia 1.11.7 (wrong v)
        if v == 0.0                      # no early return: an early `return` inside this loop was miscompiled on
            nbad += 1                    # Julia 1.11 (wrong nbad unless a print was present); counting every dimer is cheap
            nbad == 1 && (bad = k)
        else
            g *= v
        end
    end
    return (g, bad, nbad)
end

"C_j for all j from one operator W and observable Pauli μ (1 = X, 3 = Z), contracted with the dimer product."
function contract_dimers(W, dimers, partner, N, μ)
    C = zeros(ComplexF64, N); nt = Threads.nthreads(); Cs = [zeros(ComplexF64, N) for _ in 1:nt]
    Threads.@threads for t in 1:nt
        Ct = Cs[t]
        for e in t:nt:W.n
            x = W.x[e]; z = W.z[e]; cP = W.c[e]           # word type of the operator (UInt64, UInt128, …)
            g, bad, nbad = dimer_scan(x, z, dimers)
            nbad == 1 || continue
            sa, sb = dimers[bad]
            αa = site_code(x, z, sa); βb = site_code(x, z, sb)
            ph1, αj = pmul(αa, μ); v1 = (αj == 0 && βb == 0) ? 1.0 : (αj == βb ? -1.0 : 0.0)
            v1 == 0.0 || (Ct[sa] += cP * g * ph1 * v1)    # j = sa
            ph2, βj = pmul(βb, μ); v2 = (αa == 0 && βj == 0) ? 1.0 : (αa == βj ? -1.0 : 0.0)
            v2 == 0.0 || (Ct[sb] += cP * g * ph2 * v2)    # j = sb
        end
    end
    for Ct in Cs; C .+= Ct; end
    return C
end

c = parse(Int, ARGS[1]); tmax = parse(Float64, ARGS[2]); out = ARGS[3]
l = lattice_from_env(); l === nothing && error("set LATTICE")
N = l.N; dt = env_float("DT", 0.05)
cutoff = env_float("PAULI_CUTOFF", 1e-5); wmax = env_int("WEIGHT_TRUNCATION", 0)
tr = wmax > 0 ? CompositeTruncation([CoeffTruncation(cutoff), WeightTruncation(wmax)]) : CoeffTruncation(cutoff)
J1 = env_float("J1", 1.0)
dimers = [b for (b, J) in zip(l.bonds, l.J) if abs(J - J1) < 1e-12]
length(dimers) == N ÷ 2 || error("found $(length(dimers)) bonds with J = $J1, expected N/2 = $(N ÷ 2) dimers")
partner = zeros(Int, N); for (a, b) in dimers; partner[a] = b; partner[b] = a; end
all(>(0), partner) || error("dimers do not cover every site")
dense = env_bool("DENSE_CHECK", false) && N <= 20
if dense                                                  # dense dimer product: Π (|01⟩ − |10⟩)/√2, bit 1 = σ = −1
    ψ = zeros(ComplexF64, 1 << N)
    for i in 0:(1 << N) - 1
        amp = 1.0
        for (a, b) in dimers
            sa = (i >> (a - 1)) & 1; sb = (i >> (b - 1)) & 1
            sa == sb && (amp = 0.0; break); amp *= sa == 0 ? 1 / sqrt(2) : -1 / sqrt(2)
        end
        ψ[i + 1] = amp
    end
    @printf("dense check: ⟨D|H|D⟩/N = %.8f (Pauli)\n", real(dot(ψ, hmul_lattice(ψ, l))) / N)
end
H_terms = pauli_hamiltonian(l)
WT = PauliOperators.word_type(N)
chans = env_str("CHANNELS", "xz")              # "x", "z" or "xz": one channel per job halves the memory (6×6 on 256 GB nodes)
all(ch -> ch in ('x', 'z'), chans) && !isempty(chans) || error("CHANNELS must be x, z or xz")
Ws = map((:x, :z)) do ch
    occursin(string(ch), chans) || return nothing
    W0 = PauliSum(N, ComplexF64)
    ch == :x ? (W0[PauliBasis{N,WT}(WT(0), WT(1) << (c - 1))] = 1.0) : (W0[PauliBasis{N,WT}(WT(1) << (c - 1), WT(0))] = 1.0)
    SparsePauliVector(W0; capacity_factor = 8.0)
end
maxterms = env_int("MAX_TERMS", 0)            # > 0: stop cleanly before a step whose projected size (current × last growth) exceeds it
@printf("%s: %d dimers, source %d, cutoff %.1e, weight %d, dt %.3f, t ≤ %.2f, %d threads, max terms %d\n", l.name, length(dimers), c, cutoff, wmax, dt, tmax, Threads.nthreads(), maxterms)
nprev = 1
open(out, "w") do io
    println(io, "time,site,xx_re,xx_im,zz_re,zz_im,n_terms_x,n_terms_z")
    for step in 0:round(Int, tmax / dt)
        ncur = maximum(W -> W === nothing ? 0 : W.n, Ws)
        if step > 1 && maxterms > 0 && ncur * max(ncur / nprev, 1.0) > maxterms
            @printf("STOPPED at t=%.2f: |W| = %d, next step projected %.3g > MAX_TERMS = %d (all steps so far are written)\n",
                    (step - 1) * dt, ncur, ncur * ncur / nprev, maxterms); flush(stdout); break
        end
        global nprev = max(ncur, 1)
        t0 = time(); step > 0 && foreach(W -> W === nothing || strang_step!(W, H_terms, dt, tr), Ws); tp = time() - t0
        Cx = Ws[1] === nothing ? fill(complex(NaN), N) : contract_dimers(Ws[1], dimers, partner, N, 1)
        Cz = Ws[2] === nothing ? fill(complex(NaN), N) : contract_dimers(Ws[2], dimers, partner, N, 3)
        nx = Ws[1] === nothing ? 0 : Ws[1].n; nz = Ws[2] === nothing ? 0 : Ws[2].n
        if dense && chans == "xz"
            terms = [[(Int(W.z[e]), Int(W.x[e]), W.c[e]) for e in 1:W.n] for W in Ws]
            dmax = maximum(max(abs(contract_dense_wht(ψ, ψ, terms[1]; xV = 1 << (j - 1)) - Cx[j]),
                               abs(contract_dense_wht(ψ, ψ, terms[2]; zV = 1 << (j - 1)) - Cz[j])) for j in 1:N)
            @printf("  dense check t=%.2f: max |factorised − dense| = %.2e\n", step * dt, dmax)
        end
        for j in 1:N
            @printf(io, "%.6f,%d,%.12g,%.12g,%.12g,%.12g,%d,%d\n", step * dt, j, real(Cx[j]), imag(Cx[j]), real(Cz[j]), imag(Cz[j]), nx, nz)
        end
        flush(io); @printf("t=%.2f |W| = %d, %d  C_c = %.5f%+.5fi  prop %.1fs  RSS %.1f GB\n", step * dt, nx, nz, real(chans == "z" ? Cz[c] : Cx[c]),
                           imag(chans == "z" ? Cz[c] : Cx[c]), tp, Sys.maxrss() / 2^30); flush(stdout)
    end
end
