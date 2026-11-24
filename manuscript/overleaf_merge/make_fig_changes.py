import re, os
M="/Users/arnab/arnab/workspace/NQS-PP-study/manuscript"
N22=open(f"{M}/overleaf_upload/overleaf-Nov22.tex").read()
N21=open(f"{M}/overleaf_upload/overleaf_nov21.tex").read()
N20=open(f"{M}/overleaf_upload/overleaf_main_nov20.tex").read()
import re as _re
D22="\n".join(_re.sub(r"^(\s*)%\s?", r"\1", l) for l in N22.split("\n"))   # commented-out blocks of the current file, uncommented
def block(src, lab):
    i=src.index("\\label{"+lab+"}"); j=src.rindex("\\begin{figure",0,i); env="figure*" if src[j:j+15].startswith("\\begin{figure*}") else "figure"
    k=src.index("\\end{"+env+"}",i)+len("\\end{"+env+"}"); return src[j:k]
def render(b, tag):
    b=re.sub(r"\\begin\{figure\*?\}(\[[^]]*\])?", r"\\begin{figure}[H]", b); b=re.sub(r"\\end\{figure\*?\}", r"\\end{figure}", b)
    b=re.sub(r"\\label\{([^}]+)\}", lambda m: "\\label{"+tag+m.group(1)+"}", b)
    b=re.sub(r"width=0\.\d+\\linewidth", r"width=\\linewidth", b)
    return b
def src(b): return "\\begin{lstlisting}\n"+b.strip()+"\n\\end{lstlisting}\n"
NEW={}
NEW["tfim-gs"]=r"""\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{TFIM/fig_tfim_gs.pdf}
\caption{TFIM at $g_c$: ground states. (a) Energy per site relative to the CNN of Mendes-Santos \emph{et al.} \cite{MendesSantos2023} (negative: ours lower). (b) Energy variance per site, PP-NQS (RBM, $\alpha=4$) and CNN \cite{MendesSantos2023}. (c) $|S(\Gamma,t)|/S(\Gamma,0)$ for $L=8$--30 (shaded: $\pm2\,\%$), a check of the truncated operator on the uniform mode. (d) Training, $L=4$--24: energy per site relative to the exact energy (4$\times$4), the CNN ($L=8$, 12, 20, 24) or the final value (16$\times$16), in units of $10^{-4}$ (top), and variance per site (bottom; dashed: CNN). Faint: every iteration; solid: running median over 25 iterations.}
\label{fig:tfim-bench}
\end{figure*}"""
NEW["tfim-checks"]=r"""\begin{figure}[t]
\centering
\includegraphics[width=\linewidth]{TFIM/fig_tfim_checks.pdf}
\caption{TFIM checks at $g_c$. (a, b) 4$\times$4 against exact dynamics of the exact ground state: ${\rm Re}\,C_j(t)$ at the source, a nearest and a next-nearest neighbour (points: PP-NQS; lines: exact), and the dominant line along $\Gamma$--X--M--$\Gamma$ from $t\le0.5$ (exact signal, rank 3; PP-NQS, ranks 1 and 2; dotted: exact gap). (c) $\Gamma$ gap on 30$\times$30 against the fit window, ranks 1--3, jackknife errors over 24 tasks. (d) $\Delta(\Gamma)\cdot L$ (rank 1) for $L=8$--30; dashed: CNN on $L\le12$ \cite{MendesSantos2023}. (e, f) Weight cap on 20$\times$20: the same 8 tasks contracted with $W(t)$ at $w\le6$ and $w\le8$ ($10^{-6}$ cutoff), band (rank 1, $t\le0.5$) and paired difference $\omega_{w6}-\omega_{w8}$, jackknife errors.}
\label{fig:app-tfim-checks}
\end{figure}"""
NEW["corr-all"]=r"""\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{appendix/fig_correlations_all.pdf}
\caption{Normalised correlation functions ${\rm Re}\,C(\mathbf k,t)/C(\mathbf k,0)$ for every model, with the momenta of each lattice overlaid. Points: PP-NQS in the fit window (shaded), bootstrap errors over tasks; lines: the rank-2 PSD-Prony model fitted in the window and continued to $t=1$, shown only to display the fitted frequencies. (a) Square, 8$\times$8; (b, c) bilayer, $2\times8\times8$, $k_z=0$ and $\pi$ (window $t\le0.35$); (d--f) Shastry--Sutherland, 8$\times$8, $J'/J=0.63$ (exact dimer state, no sampling; $S(\mathrm M)=0$, so $(\pi/2,\pi/2)$ is shown), 0.72 and 0.80; (g, h) $J_1$--$J_2$, 6$\times$6, $J_2=0.2$ and 0.5; (i) TFIM, 30$\times$30, $g_c$ (window $t\le0.5$).}
\label{fig:corr-all}
\end{figure*}"""
NEW["fullbz-all"]=r"""\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{appendix/fig_fullbz_all.pdf}
\caption{Lowest line on every momentum of the lattice, all $L^2$ momenta fitted independently by rank-2 PSD-Prony: (a) square, 10$\times$10 (106\,000 samples, $t\le0.35$); (b, c) bilayer, $2\times8\times8$, $k_z=0$ and $\pi$ ($t\le0.35$); (d) $J_1$--$J_2$, 8$\times$8, $J_2=0.2$ ($t\le0.30$); (e--g) Shastry--Sutherland, 10$\times$10, $J'/J=0.63$ (exact dimer state, no sampling), 0.72 and 0.80 ($t\le0.30$); (h) TFIM, 30$\times$30, $g_c$ (dominant line, $t\le0.5$). Hatched: bootstrap error above 0.3\,$J$; open circle at $\Gamma$: Goldstone mode, not measured; dashed: the path $\Gamma$--X--M--$\Gamma$ of the band figures.}
\label{fig:fullbz-all}
\end{figure*}"""
NEW["bilayer-sizes"]=r"""\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{bilayer-heis/fig_bilayer_sizes.pdf}
\caption{Square bilayer, $J_\perp=J$, on three lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ in the $k_z=0$ (top) and $k_z=\pi$ (bottom) channels from the pooled rank-2 PSD-Prony poles ($\sigma=0.1\,J$, log scale), with the PP-NQS lowest line (circles; bars: bootstrap over tasks; open circles at $\Gamma$ of $k_z=0$: Goldstone mode, not fitted). (a, d) $2\times6\times6$, $(2C^{xx}+C^{zz})/3$, $t\le0.30$ (the record ends at $t=0.30$); (b, e) $2\times8\times8$, $(2C^{xx}+C^{zz})/3$, exploratory extension to $t\le0.35$; (c, f) $2\times10\times10$, $C^{zz}$ only (equal to $C^{xx}$ for a singlet; the channel that reaches $t=0.35$), 8000 samples, $t\le0.35$. Black lines: QMC with stochastic analytic continuation on $2\times20\times20$ sites \cite{Lohofer2015}.}
\label{fig:bilayer-sizes}
\end{figure*}"""
NEW["j1j2-sizes"]=r"""\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{J1J2/fig_j1j2_sizes.pdf}
\caption{$J_1$--$J_2$ model on all lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony poles (log scale) with the PP-NQS lowest line (circles; bars: bootstrap over tasks where available; open circles at $\Gamma$: $S(\Gamma)=0$ for a singlet, not fitted). Top, $J_2=0.2$: (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; bottom, $J_2=0.5$: (d) 4$\times$4, (e) 6$\times$6, (f) 10$\times$10. Windows $t\le0.30$, and $t\le0.35$ for 10$\times$10 ($(2C^{xx}+C^{zz})/3$ from the tasks that reach $t=0.35$: 36\,500 $xx$ and 52\,800 $zz$ samples). Open diamonds: exact Lanczos lines of the same lattice (4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 \cite{FerrariBecca2018}.}
\label{fig:j1j2}
\end{figure*}"""
# (section title, intro, [old blocks: (source, label)], [new keys], [(where, old text, new text)])
S=[
("TFIM appendix: 11 figures $\\to$ 4", "Ground-state benchmark and training merged into one figure (label \\texttt{fig:tfim-bench} kept); the 4$\\times$4 test, window scan and weight-cap test merged into \\texttt{fig:app-tfim-checks}; correlations and full zone moved into the combined figures; the spectrum (duplicate of \\texttt{fig:tfim}a) and the real-space figure dropped.",
 [(N21,"fig:tfim-bench")]+[(D22,l) for l in ("fig:tfim-corr","fig:tfim-rs","fig:tfim-fullbz","fig:tfim-spec","fig:app-tfim4","fig:app-tfim-win","fig:app-tfim-trunc","fig:app-tfim-train")],
 ["tfim-gs","tfim-checks"],
 [("TFIM text","(\\cref{fig:tfim-corr})","(\\cref{fig:corr-all}i)"),
  ("TFIM text","In real space (\\cref{fig:tfim-rs}) the autocorrelation $C(0,t)$ crosses zero at $t\\approx0.27$ and the longest-range correlation, $(L/2,L/2)$, is constant over the window.","(sentence deleted)"),
  ("TFIM text","Over the full zone (\\cref{fig:tfim-fullbz}) the line rises isotropically from the $\\Gamma$ gap, the cone of the critical point, to 9.7\\,$J$ at M, and $S^{zz}(\\mathbf k)$ is concentrated at $\\Gamma$.","Over the full zone (\\cref{fig:fullbz-all}h) the line rises isotropically from the $\\Gamma$ gap, the cone of the critical point, to 9.7\\,$J$ at M."),
  ("TFIM text","\\Cref{fig:tfim-spec} collects the 30$\\times$30 spectrum: one pole carries the weight at every momentum (ranks 1--3 coincide), $S^{zz}(\\mathbf k)$ falls by a factor 50 from $\\Gamma$ to M, and the time--momentum map shows the data ($t\\le0.5$) continuing smoothly into the one-pole model.","On 30$\\times$30 one pole carries the weight at every momentum: ranks 1--3 coincide, and $S^{zz}(\\mathbf k)$ falls by a factor 50 from $\\Gamma$ to M."),
  ("TFIM checks","\\cref{fig:app-tfim4}a","\\cref{fig:app-tfim-checks}a"),("TFIM checks","\\cref{fig:app-tfim-win}a","\\cref{fig:app-tfim-checks}c"),
  ("TFIM checks","\\cref{fig:app-tfim-win}b","\\cref{fig:app-tfim-checks}d"),("TFIM checks","(\\cref{fig:app-tfim-trunc})","(\\cref{fig:app-tfim-checks}e, f)"),
  ("TFIM checks","(\\cref{fig:app-tfim-train})","(\\cref{fig:tfim-bench}d)")]),
("Correlation functions: 5 figures $\\to$ 1", "All per-system correlation figures replaced by \\texttt{fig:corr-all} (placed after the System-by-system intro). The TFIM one is listed above.",
 [(D22,l) for l in ("fig:square-corr","fig:bilayer-corr","fig:ss-corr","fig:j1j2-corr")], ["corr-all"],
 [("square","\\Cref{fig:square-corr}","\\Cref{fig:corr-all}a"),("bilayer","\\cref{fig:bilayer-corr}","\\cref{fig:corr-all}b, c"),
  ("Shastry--Sutherland","\\Cref{fig:ss-corr}","\\Cref{fig:corr-all}d--f"),("J1--J2 0.5","\\cref{fig:j1j2-corr}","\\cref{fig:corr-all}g, h")]),
("Full-zone maps: 5 figures $\\to$ 1", "All per-system full-zone figures replaced by \\texttt{fig:fullbz-all} (lowest-line maps only; the $S(\\mathbf k)$ maps are dropped). The TFIM one is listed above.",
 [(D22,l) for l in ("fig:square-fullbz","fig:bilayer-fullbz","fig:ss-fullbz","fig:j1j2-fullbz")], ["fullbz-all"],
 [("square","\\Cref{fig:square-fullbz}","\\Cref{fig:fullbz-all}a"),("bilayer","(\\cref{fig:bilayer-fullbz})","(\\cref{fig:fullbz-all}b, c)"),
  ("Shastry--Sutherland","(\\cref{fig:ss-fullbz})","(\\cref{fig:fullbz-all}e--g)"),
  ("Shastry--Sutherland","with the soft mode at M, and $S(\\mathbf k)$ moves its weight from the zone edge (0.63) to M.","with the soft mode at M."),
  ("J1--J2 0.2","(\\cref{fig:j1j2}); \\cref{fig:j1j2-fullbz} gives","(\\cref{fig:j1j2}b, c); \\cref{fig:fullbz-all}d gives")]),
("Square bilayer: heat map $\\to$ three sizes", "\\texttt{fig:bilayer-heat} replaced by \\texttt{fig:bilayer-sizes}; \\texttt{fig:bilayer} kept and cited for its $S(\\mathbf k)$ panels.",
 [(N21,"fig:bilayer-heat")], ["bilayer-sizes"],
 [("bilayer","\\Cref{fig:bilayer-heat} shows the full spectrum of both channels. The $k_z=\\pi$ channel","\\Cref{fig:bilayer-sizes} shows the spectrum of both channels on all three lattices. On 2$\\times$8$\\times$8 the $k_z=\\pi$ channel")]),
("Shastry--Sutherland: \\texttt{fig:ss} dropped", "Duplicate of the main \\texttt{fig:bands-frustrated}(a--c).",
 [(D22,"fig:ss")], [], [("Shastry--Sutherland","(\\cref{fig:ss}a)","(\\cref{fig:bands-frustrated}a)")]),
("$J_1$--$J_2$: 6$\\times$6 $\\to$ all sizes", "\\texttt{fig:j1j2} keeps its label; the image becomes the six-panel sizes figure.",
 [(N21,"fig:j1j2")], ["j1j2-sizes"],
 [("J1--J2 0.5","is the reference (\\cref{fig:j1j2})","is the reference (\\cref{fig:j1j2}e)")]),
("Earlier replacements (21--22 Nov), for reference", "Square appendix (PP-QMC removed, 10$\\times$10 at 106k samples) and the 8$\\times$8 TDVP section (PP-QMC reference replaced by published QMC). Old blocks from the 20--21 Nov Overleaf copies.",
 [(N20,"fig:ppqmc"),(N21,"fig:square-heat"),(N21,"fig:app-tdvp8")], [], []),
]
out=[r"""\documentclass[10pt]{article}
\usepackage[letterpaper,margin=0.8in]{geometry}
\usepackage[T1]{fontenc}\usepackage{lmodern}
\usepackage{amsmath,amssymb,graphicx,float,xcolor,listings,hyperref,cleveref}
\graphicspath{{figures/}}
\renewcommand{\cite}[1]{[#1]}
\lstset{basicstyle=\ttfamily\scriptsize,breaklines=true,columns=fullflexible,frame=single,backgroundcolor=\color{gray!8},keepspaces=true}
\setlength{\parindent}{0pt}\setlength{\parskip}{0.4em}
\title{Figure changes, 22 Nov 2026: old and new blocks}
\author{PP-NQS manuscript}\date{}
\begin{document}\maketitle
To undo a change: copy the \emph{old} LaTeX source of a figure back into the Overleaf file (at the place named in the section), reverse the text edits listed under it (new $\to$ old), and delete the new figure if nothing else uses it. All old figure files are still in \texttt{figures/}. Cross-references to labels that are not in this document print as ??.
\tableofcontents\clearpage
"""]
for title, intro, olds, news, edits in S:
    out.append("\\section{"+title+"}\n"+intro+"\n")
    for srcf, lab in olds:
        b=block(srcf, lab); out.append("\\subsection*{OLD \\texttt{"+lab+"}}\n"+render(b,"old-")+"\n\\paragraph{Source (old).}\n"+src(b)+"\\clearpage\n")
    for k in news:
        out.append("\\subsection*{NEW \\texttt{"+k+"}}\n"+render(NEW[k],"new-")+"\n\\paragraph{Source (new).}\n"+src(NEW[k])+"\\clearpage\n")
    if edits:
        out.append("\\subsection*{Text edits (old $\\to$ new)}\n")
        for where, o, n in edits:
            out.append("\\textbf{"+where+"}\n\\begin{lstlisting}\nOLD: "+o+"\nNEW: "+n+"\n\\end{lstlisting}\n")
        out.append("\\clearpage\n")
out.append("\\end{document}\n")
open(f"{M}/figure_changes_nov22.tex","w").write("\n".join(out)); print("written")
