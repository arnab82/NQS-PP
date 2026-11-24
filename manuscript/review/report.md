# Developmental review of `overleaf-Nov22.tex`

## Overall assessment

The manuscript has a clear scientific spine: prepare and certify an NQS ground state, propagate a reusable Heisenberg-picture operator, contract it by Monte Carlo, and extract dominant low-energy lines from short-time signals. The four main-text figures each serve a distinct purpose and should be retained. The main issue is not missing physics data but excessive repetition between the main Theory, the technical appendices, the Results, the Discussion, and the system-by-system appendices.

The current draft compiles to 68 pages without the bibliography in the local copy. It contains four main-text figures and one main-text table, followed by 41 appendix figures and 12 appendix tables. The appendix can be shortened substantially without weakening the evidentiary chain.

## Submission blockers

1. There is no abstract.
2. The Conclusion, Acknowledgements, and Data Availability sections are empty (lines 955--959).
3. The author list still contains `NCState Folks` (line 70).
4. A visible orange drafting note remains in the main Results at line 858.
5. The preamble loads `hyperref` and `natbib` twice (lines 5--6 and 18--23).
6. The combined local upload does not contain `references2.bib`; this may exist only on Overleaf, but the upload package is not self-contained.
7. Several malformed inline-math delimiters remain, especially at lines 324, 378--380, 428--451, 518--544. They often take the form `$(x$)` rather than `$x$`.

## Highest-value reductions in prose

### 1. Main Theory versus derivational appendices

- The RBM amplitude-ratio derivation at lines 323--342 substantially repeats lines 1013--1024. Keep the physical reason and the final scaling in the main text; keep the full ratio derivation and implementation details in the appendix.
- The contraction estimator, variance statement, and flip-set grouping at lines 415--477 repeat the estimator, proof, and kernel discussion at lines 1557--1645. The main text should retain the estimator, the bounded-variance result, and one sentence on grouping. The proof, support cases, grouping algorithm, and operation counts belong only in the appendix.
- The spectral-extension discussion at lines 528--605 overlaps the full derivation at lines 1718--1939 and the numerical diagnostics at lines 2307--2428. Keep the spectral representation, PSD/positive-weight constraint, and operational band-selection rule in the main Theory. Keep Toeplitz/ESPRIT derivations and all rank/window comparisons in the appendices.

### 2. Results versus Discussion

The common protocol and convergence checks at lines 613--723 are repeated numerically in the Discussion at lines 891--929. The Results should state what was done and show the benchmarks. The Discussion should state the conclusion of the error analysis: for strong lines, propagation is controlled and the dominant limitations are state quality, sampling at weak momenta, and short-window extraction. Detailed cutoff values and repeated square-lattice offsets do not need to appear again.

The square-lattice short-window offset is stated at lines 797--811, repeated at line 900, and developed again at lines 2627--2635. Keep the quantitative result in the main Results and the detailed explanation in the square-lattice appendix; remove it from the Discussion.

### 3. Comparison sections

MPS and TDVP limitations are discussed in the Introduction, main Theory, Discussion, the comparison appendix, the large-lattice TDVP appendix, and the final PP-MPS appendix. Use the following division:

- Introduction: one short motivation sentence.
- Main Theory: conceptual comparison only.
- Discussion: one paragraph stating the measured conclusion.
- Appendix: all equations, settings, fidelity tests, and timing data.

The 4x4 TDVP fidelity is shown in `fig_tdvp_dt_4x4.pdf` and `fig_tdvp_vs_ppnqs.pdf`, then shown again in the unreferenced `fig_tdvp_fidelity_4x4.pdf` at line 3244. The last figure should be removed.

## Figure triage

### Main text

Retain all four main figures:

1. Sign-problem-free bands: central physical results and reference comparisons.
2. Frustrated bands: central application beyond sign-free QMC.
3. Accuracy plot: the clearest method-validation summary.
4. Finite-size plot: establishes that the reported behavior is not a single-size artifact.

The retained-norm table at lines 654--683 is useful but could move to the appendix. Its main-text space would be better used by a compact systems table listing model, coupling, lattice sizes, ground-state ansatz, reference, truncation, and fitting window. Line 221 currently claims that these items are summarized by `tab:norm`, but that table does not include the TFIM or the full model setup.

### Immediate appendix cuts

These figures are unreferenced or directly duplicated:

- `fig_bilayer_8x8.pdf` (line 2734): unreferenced and substantially overlaps the bilayer panels in the main band figure.
- `fig_training.pdf` (line 3021): unreferenced and overlaps `fig_var_energy.pdf` and the two ground-state tables.
- `fig_tdvp_fidelity_4x4.pdf` (line 3244): unreferenced and duplicates the earlier 4x4 TDVP figures.

### Consolidate repeated figure classes

- Time traces are shown separately for the TFIM, square lattice, bilayer, Shastry--Sutherland model, and J1--J2 model. Keep one sign-free and one frustrated example; move the remaining traces to a data repository or separate Supplementary Material.
- Full-Brillouin-zone maps are shown for nearly every family. Keep those that reveal information not visible on the high-symmetry path, preferably the frustrated models, and combine or archive the others.
- The TFIM appendix alone contains ten figures. A sufficient set is: one spectrum/size figure, one ground-state-and-truncation benchmark, one 4x4 exact validation, and one window/convergence figure. The separate real-space, full-zone, path-spectrum, and multi-size heatmap figures overlap heavily.
- For the bilayer, keep either the detailed QMC comparison or the heatmap plus one full-zone map, not all three plus a time-trace figure.
- For Shastry--Sutherland, retain the coupling-dependent band and finite-size figure; the time traces and full-zone maps can be supplementary unless a specific off-path conclusion depends on them.
- For J1--J2, retain the 6x6 exact-spectrum comparison and the Marshall-sign figure. The 0.2 full-zone map and time traces are lower priority.

A reasonable target is 12--18 appendix figures rather than 41.

## One new figure and one new table worth adding

1. **Method workflow schematic (main text):** certified ground state -> Pauli propagation and truncation -> grouping by flip set -> Monte Carlo contraction -> PSD-constrained line extraction -> separate error controls. This would replace several repeated orientation paragraphs.
2. **Systems/protocol table (main text):** model and coupling, sizes, ansatz/sign prior, independent reference, truncation, and time window. This should replace the inaccurate reference to `tab:norm` at line 221.

No additional physics-result figure is needed before the appendix is pruned.

## Consistency and presentation issues

- The Pauli-versus-spin-unit convention is not currently explained in the active main text: the clarifying sentences at lines 259--260 are commented out, while the appendix states `delta t=0.05 (delta t J=0.2)` at line 1505. Explain this conversion once in the main Theory and use one convention consistently thereafter.
- `Translation-tied filters place the RBM in the zero-momentum sector sector` contains a duplicated word at line 307.
- Add a nonbreaking space before citations and cross-references in places such as lines 253, 257, 352, and 857.
- `Sparse Pauli` at line 352 needs a space before the citation and should use a consistent proper-name convention.
- The bibliography appears before the appendices. If the appendices are part of the article, put the bibliography last; if they are intended as Supplementary Material, label and package them as such.
- The appendix figure `fig:extract` is an unused second label on the same figure as `fig:app-rank`; remove the unused alias.

## Recommended revision order

1. Add the abstract and conclusion; resolve the visible drafting note and author placeholder.
2. Fix malformed LaTeX and the Pauli/spin-unit convention.
3. Add the systems table and, if desired, the workflow schematic.
4. Remove direct main/appendix derivation duplication.
5. Reduce the Discussion to synthesis rather than repeated Results.
6. Cut the three unreferenced figures, then consolidate time traces and full-zone maps.
7. Recompile with the complete bibliography and perform a final cross-reference/citation audit.
