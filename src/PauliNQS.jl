"""
    PauliNQS

Pauli propagation of operators contracted with neural-quantum-state (and other) ground states: dynamical
correlation functions C_j(t) = <psi|O_c(t) O_j|psi> of quantum spin models on finite lattices.

Components
- RBM / symmetric RBM ground states, stochastic reconfiguration, local estimators   (nqs_core.jl)
- lattices (square, J1-J2, bilayer, Shastry-Sutherland, triangular, TFIM, ...)          (lattices.jl, lattices_pauli.jl)
- point-group-projected complex RBMs with Jastrow / pair-product / spin-parity factors (projected.jl, pairproduct.jl)
- Pauli-propagated operators W(t): build, save/load, contraction with an NQS          (pp_nqs_lib.jl, pauli_w_io.jl)
- valence-bond projector QMC states and PP-QMC contraction (sign-free models)          (vb_pp_qmc.jl)
- PSD-Prony spectral extraction                                                        (PauliNQS.PSDProny)
"""
module PauliNQS

using LinearAlgebra, Random, Printf, Statistics, DelimitedFiles, Serialization, Dates
using PauliOperators

include("nqs_core.jl")
include("lattices.jl")
include("lattices_pauli.jl")
include("pauli_w_io.jl")
include("pp_nqs_lib.jl")
include("pairproduct.jl")
include("projected.jl")
include("vb_pp_qmc.jl")
include("PSDProny.jl")

# Export every name the library defines (functions, types, constants), so that the drivers and study scripts, which
# used to `include` these files, find the same names after `using PauliNQS`. Underscore names stay internal.
for n in names(@__MODULE__; all = true)
    s = string(n)
    (startswith(s, "_") || startswith(s, "#") || n in (:eval, :include, :PauliNQS)) && continue
    @eval export $n
end

export PSDProny

end # module
