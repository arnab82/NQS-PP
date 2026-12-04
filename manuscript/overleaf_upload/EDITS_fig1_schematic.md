# Fig. 1 schematic: new figure and caption (30 Nov; panels (a)-(g), amplitude table is its own panel (c))

**Figure file:** `upload_figures_nov30/main/fig_schematic_flipgroups.pdf`. Upload it to `main/` in Overleaf, replacing the old file of the same name. The `\includegraphics` line stays as it is. The old file is kept locally as `figures/main/fig_schematic_flipgroups.bak_nov22.pdf`.

**Source:** `manuscript/schematic/draft_general.py`. Run `python3 draft_general.py draft_general`.

Only the caption changes. `\label{fig:schematic}` stays, and the two references to the figure (L453 and the caption's own `\cref{sec:kernel}`) use no panel letters, so nothing else needs editing.

---

## FIND (Nov27 mirror, L222–227)

```latex
\caption{Contraction of the Heisenberg operator with the neural-network state.
(a)~The operator $W_c(t)=U^\dagger\sigma^a_cU$ at source site $c$ spreads with time.
(b)~It is a sum of Pauli strings; each string flips the spins on its $X$ and $Y$ sites (colored) and multiplies by signs on its $Z$ and $Y$ sites.
(c)~Strings with the same flipped sites $F$ form one flip group, and their coefficients and signs are summed with bit operations.
(d)~For a sample $\sigma\sim|\psi|^2$, each group needs one amplitude ratio $\psi(\sigma\oplus F)/\psi(\sigma)$ of the neural-network state, obtained from the stored hidden fields through the weights of the flipped spins only (one evaluation per group, stacked; the front one is $F_1$), and one pass over the groups gives the correlator at every site $j$ (\cref{sec:kernel}).
(e)~A Fourier sum over $j$ gives $C(\mathbf k,t)$ at every momentum from the single source.}
```

## REPLACE WITH

```latex
\caption{The neural-network state and the contraction of the Heisenberg operator with it.
Top row, the state, trained once and then kept fixed.
(a)~A spin configuration $\sigma$ with $S^z_{\rm tot}=0$ (up spins shaded), one of many.
(b)~The network maps $\sigma$ to one complex amplitude $\psi_\theta(\sigma)$ through $\alpha N$ hidden units with weights $\theta$.
(c)~The same network gives the amplitude of every configuration (values illustrative): $|\psi|^2$ sets the sampling distribution and the phase carries the sign structure.
Bottom row, the contraction, repeated with fresh samples $\sigma\sim|\psi|^2$ at every time step.
(d)~The operator $W_c(t)=U^\dagger\sigma^a_cU$ at source site $c$ spreads with time. It is propagated once and stored.
(e)~It is a sum of Pauli strings. Each string flips the spins on its $X$ and $Y$ sites (colored) and multiplies by signs on its $Y$ and $Z$ sites. Strings with the same flipped sites $F$ form one flip group, and their coefficients and signs are summed with bit operations into $g_F(\sigma)$.
(f)~Each group needs one amplitude ratio $r_F=\psi(\sigma\oplus F)/\psi(\sigma)$, obtained from the stored hidden fields through the weights of the flipped spins only (blue lines). The groups are independent and are evaluated in parallel (stacked frames, the front one is $F_1$).
(g)~One pass over the groups gives the correlator at every site $j$. Here $s_j$ is the spin at $j$ in $\sigma\oplus F$ for the $z$ channel, and the ratio $\psi(\sigma\oplus F\oplus j)/\psi(\sigma\oplus F)$ for one more flip at $j$ for the $x$ channel (\cref{sec:kernel}). A Fourier sum over $j$ then gives $C(\mathbf k,t)$ at every momentum from the single source.}
```

---

### How the caption matches the paper

- **$g_F(\sigma)$:** $\sum_{P\in F} c_P(-i)^{|\mathcal Y|}\prod_{q\in\mathcal Y\cup\mathcal Z}\sigma_q$, the group sum of \cref{eq:m-K}.
- **$s_j$:** with it, $\Sigma_F\, g_F(\sigma)\,r_F\,s_j$ equals $K_j(\sigma)$ of \cref{eq:m-K} for the $x$ channel. For the $z$ channel it follows the sentence after that equation.
- **"Fresh samples at every time step":** as in L517 and Algorithm 1.
- **Phase dials:** they follow the Marshall sign. σ (a Néel configuration with one neighbouring pair swapped) is −, and the Néel and two-domain configurations are +. The caption only says the values are illustrative.
