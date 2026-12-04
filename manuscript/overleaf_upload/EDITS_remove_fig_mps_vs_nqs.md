# Remove fig:app-mps (appendix/fig_mps_vs_nqs.pdf); the text gives its numbers

Comment out the figure block. Then:

FIND
```latex
the MPS route already costs more per sample than the NQS route
(\cref{fig:app-mps}a): 3.3 times
```
REPLACE
```latex
the MPS route already costs more per sample than the NQS route:
3.3 times
```

FIND
```latex
needs $2\tau_{\rm int}$ times more samples (\cref{fig:app-mps}b).
```
REPLACE
```latex
needs $2\tau_{\rm int}$ times more samples.
```
