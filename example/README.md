# Example: 4×4 triangular Heisenberg, end to end

```bash
example/run_example_4x4.sh                 # ~5–10 min; output in example/output/
ITERS=300 example/run_example_4x4.sh       # quicker (~0.2–0.5 % in energy); ITERS=100 only tests the pipeline
```

Trains a C6v-projected complex RBM (no sign prior), checks it on fresh samples against the exact energy, evolves the
exact ground state and the trained state exactly to t = 1, and compares the bands at every k. With the default 600
iterations the result reproduces `local_4x4_checks/data/triangular/` (+0.1 % in energy, bands within ~0.01 J).

The sampled PP-NQS pipeline (Pauli propagation + Monte Carlo contraction) is exercised by
`cluster-submission/smoke_test/run_smoke_test.sh` (4×4 square Heisenberg against exact results) and by `test/`.
