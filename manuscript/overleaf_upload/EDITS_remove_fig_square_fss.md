# Remove fig:square-fss (Heisenberg/fig_square_fss.pdf)

(a) repeats the main finite-size figure, fig:fss(b); (b) is now in tab:app-square (X, (pi/2,pi/2) and the dip at every size). Comment out the figure block. Then:

FIND
```latex
The equal-time structure factor remains close to QMC (\cref{fig:square-fss}a).
```
REPLACE
```latex
The equal-time structure factor remains close to QMC (\cref{fig:fss}b).
```
