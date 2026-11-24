using PauliNQS, PauliOperators   # term order of the PP Strang step (pauli_hamiltonian), with z/x bit masks (site q = bit q-1)
l = lattice_from_env(); N = l.N
open(ARGS[1], "w") do f
    for (p, c) in pauli_hamiltonian(l); println(f, pauli_text(p, N), " ", Int(p.z), " ", Int(p.x), " ", real(c)); end
end
