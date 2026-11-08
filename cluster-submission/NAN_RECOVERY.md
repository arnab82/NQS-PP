# Recovering PP-NQS runs with NaN correlations

`NaN+NaNi` at `t=0` is not a Pauli-propagation failure.  At the source site,
`C_cc(0) = <sigma_c sigma_c> = 1` exactly, so a non-finite value means the saved
RBM is unusable (non-finite parameters or numerically unstable amplitude ratios).

The fixed packages now:

- compare Metropolis moves in log space;
- reject non-finite energies, derivatives, updates, variances and parameters;
- revert recoverable minSR failures and reduce the learning rate;
- checkpoint and publish only a state that has already passed a sampled health check;
- validate an existing `.bin` before a submit script skips training;
- make `FORCE_TRAIN=1` start fresh by default instead of resuming a poisoned checkpoint;
- abort correlation jobs on the first non-finite estimator and enforce `C_cc(0)=1`;
- archive an existing non-finite correlation CSV as `*.invalid-<timestamp>` and recompute it.

## Replace the cluster package

Copy the refreshed package directory or ZIP to Quartz and run its environment setup once.
Do not mix the new submit script with old `train_rbm.jl`, `nqs_core.jl`, or
`pp_nqs_fused.jl` files.

## Retrain a failed campaign

Use the model-specific wrapper in `cluster/`.  For example:

```bash
FORCE_TRAIN=1 RESUME=0 STAGES="train fused post" ./submit_dimer.sh
```

```bash
FORCE_TRAIN=1 RESUME=0 STAGES="train fused post" ./submit_j1j2.sh
```

```bash
FORCE_TRAIN=1 RESUME=0 STAGES="train fused post" ./submit_bilayer_fused.sh
```

Keep the same `BASE_DIR`, sizes, couplings, truncations, and other campaign variables
used for the original run.  The valid cases are automatically skipped unless
`FORCE_TRAIN=1` is applied to them, so submit only the failed size/coupling selections.

If training still repeatedly reverts, retry with a smaller step and stronger regularizer:

```bash
ETA=0.005 DIAG_SHIFT=0.01 MAX_STEP=0.02 FORCE_TRAIN=1 RESUME=0 \
  STAGES="train fused post" ./submit_<model>.sh
```

Never reuse a `.bin` whose training log contains a non-finite energy or whose correlation
job fails the new `t=0` identity check.
