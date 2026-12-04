# Remove the 16-site bilayer table tab:app-bilayer16 (tab:4x4 stays, user 2 Dec)

Comment out the tab:app-bilayer16 block. Then:

FIND
```latex
of which $0.08\,J$ is operator truncation; \cref{tab:app-bilayer16})
```
REPLACE
```latex
of which $0.08\,J$ is operator truncation; \cref{app:sys-bilayer})
```

FIND
```latex
(operator $10^{-6}+w_{10}$, \cref{tab:app-bilayer16})
```
REPLACE
```latex
(operator $10^{-6}+w_{10}$, \cref{app:sys-bilayer})
```

FIND
```latex
 (\cref{tab:app-bilayer16})
```
REPLACE
```latex

```

Kept: tab:4x4 (trained states on 16 sites) and tab:app-ansatz.
