# PauliNQS.jl

Dynamical correlation functions of quantum spin models from **Pauli-propagated operators contracted with
neural-quantum-state ground states** (PP-NQS):

$$
C_j(t) = \langle\psi|\, O_c(t)\, O_j \,|\psi\rangle, \qquad
O_c(t) = e^{iHt} O_c\, e^{-iHt} = \sum_S c_S(t)\, S \quad (\text{Pauli strings } S)
$$

The Heisenberg-picture operator is propagated as a truncated Pauli sum (coefficient cutoff + weight cap) and contracted
with samples of a trained NQS through a local estimator whose variance is bounded by 1 at every time. Spectra are read
from the short-time signal by PSD-Prony.

This branch (`main`) is the software package. The paper and the research runs live on the `study` branch of the same
repository and use this package.

## Contents

| | |
|---|---|
| `src/nqs_core.jl` | RBM and translation-symmetric RBM ansätze, Metropolis sampling, local energies, stochastic reconfiguration |
| `src/lattices.jl`, `src/lattices_pauli.jl` | lattices (square, J1–J2, bilayer, Shastry–Sutherland, triangular, TFIM, ...) and their Pauli Hamiltonians |
| `src/projected.jl`, `src/pairproduct.jl` | point-group-projected complex RBMs with Jastrow, pair-product and spin-parity factors |
| `src/pp_nqs_lib.jl`, `src/pauli_w_io.jl` | Pauli propagation $W(t)$, save/load, PP-NQS contraction kernels |
| `src/vb_pp_qmc.jl` | valence-bond projector QMC states and the PP-QMC contraction (sign-free models) |
| `src/PSDProny.jl` | `PauliNQS.PSDProny`: positive-semidefinite Prony fits of correlation functions |
| `scripts/` | drivers: training (`train_projected.jl`), checks, cluster pipeline (`scripts/cluster/`: propagate, contract, combine, submit libraries), analysis (`scripts/analysis/`: `psd_fit.jl`, `superres.py`) |
| `test/` | validation suite: every check compares two independent computations or an exact result on 4×4 clusters |

## Install

Julia 1.11. PauliOperators.jl is pinned to a fixed commit through `[sources]` in `Project.toml`.

```julia
julia> ] dev /path/to/NQS-PP        # or: add https://github.com/arnab82/NQS-PP#main
julia> using PauliNQS
```

From a checkout: `julia --project -e 'using Pkg; Pkg.instantiate()'`.

## Usage

Scripts read their settings from environment variables and run in the package environment:

```bash
# train a C4v-projected complex RBM on the 4x4 J1-J2 model at J2 = 0.5
LATTICE=j1j2 LX=4 LY=4 J2=0.5 ALPHA=4 COMPLEX=1 ITERS=600 OUT=states/j1j2_4x4 \
    julia --project -t 8 scripts/train_projected.jl
# propagate W(t) and contract it with the trained state (x and z channels)
LATTICE=j1j2 LX=4 LY=4 J2=0.5 RBM_FILE=states/j1j2_4x4.bin PROJECTED=1 OBSERVABLE=ztz T_MAX=0.3 \
    julia --project -t 8 scripts/cluster/pp_nqs_fused.jl
# PSD-Prony bands from the k-space signals
SIG=signals.csv OUT=poles.csv TMAX=0.30 RANKS="1 2 3" julia --project -t 8 scripts/analysis/psd_fit.jl
```

Each script documents its variables in its header.

## Tests

```bash
julia --project -e 'using Pkg; Pkg.test()'        # quick suite, ~10 min (CI runs this)
PAULINQS_FULL_TESTS=1 julia --project -e 'using Pkg; Pkg.test()'   # + slower checks
bash test/run_tests.sh                              # same quick suite, step-by-step output
```

The shell-based tests need Python with numpy and pandas. CI: `.github/workflows/CI.yml` (GitHub Actions, Julia 1.11).
