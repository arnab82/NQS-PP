# PP-NQS manuscript (Overleaf, 2026-11-16)

Every .tex file is a standalone document (own preamble, `\begin{document}`, no `\input`). Pick one as the main
document in Menu → Main document (compiler: pdfLaTeX):

- `theory_main.tex`: Sec. 2, theory and method
- `theory_appendix.tex`: the appendices
- `results_discussion.tex`: Secs. 4–5, results and discussion (figures in `figures/`)
- `outline.tex`: the outline with status marks

References between the first three resolve through `xr-hyper`; `latexmkrc` writes their `.aux` files before each
compile. Bibliography: `theory_refs.bib`.
