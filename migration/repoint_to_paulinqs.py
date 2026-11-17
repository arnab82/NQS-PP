"""repoint.py <root> [--apply] -- rewrite references to the old NQS-PP/code layout to the PauliNQS package layout.
Package checkout: ~/arnab/workspace/NQS-PP (branch main); study checkout: ~/arnab/workspace/NQS-PP-study (branch study)."""
import re, sys, os, glob
ROOT = sys.argv[1]; APPLY = "--apply" in sys.argv
PKG = os.path.expanduser("~/arnab/workspace/NQS-PP"); STUDY_ENV = os.path.expanduser("~/arnab/workspace/NQS-PP-study/env")
LIB = {"nqs_core.jl", "pairproduct.jl", "projected.jl", "lattices.jl", "lattices_pauli.jl", "pauli_w_io.jl", "pp_nqs_lib.jl", "vb_pp_qmc.jl"}
USING = "using PauliNQS, PauliOperators, LinearAlgebra, Random, Printf, Statistics"
SCRIPT_MAP = {"train_projected.jl": "scripts/train_projected.jl", "check_projected.jl": "scripts/check_projected.jl",
              "dump_projected.jl": "scripts/dump_projected.jl", "lattice_bands.jl": "scripts/lattice_bands.jl"}
inc = re.compile(r'include\(\s*joinpath\(([^()]*)\)\s*\)\s*;?\s*')
def fix_jl(path, s):
    ITENSORS = "ITensors" in s
    L = s.split("\n"); first = None
    for i, l in enumerate(L):
        for m in list(inc.finditer(l)):
            parts = re.findall(r'"([^"]+)"', m.group(1))
            if not parts or parts[-1] not in LIB or not ("code" in parts or "NQS" in m.group(1)): continue
            if ITENSORS and parts[-1] == "lattices.jl":           # ITensors environments load only the lattice code
                L[i] = L[i].replace(m.group(0), f'include("{PKG}/src/lattices.jl")' + ("; " if L[i].replace(m.group(0), "").strip() else ""), 1); continue
            L[i] = L[i].replace(m.group(0), "", 1)
            if first is None: first = i
    if first is not None:
        rest = L[first].strip(); L[first] = USING + ("; " + rest if rest and not rest.startswith("#") else ("   " + rest if rest else ""))
    s = "\n".join(L)
    s = re.sub(r'include\(\s*joinpath\([^()]*"code",\s*"psd_prony",\s*"src",\s*"PSDProny\.jl"\)\s*\)', f'include("{PKG}/src/PSDProny.jl")', s)
    s = s.replace('"/Users/arnab/arnab/workspace/NQS-PP/code/psd_prony/src/PSDProny.jl"', f'"{PKG}/src/PSDProny.jl"')
    s = s.replace('include(joinpath(NQS, "psd_prony", "src", "PSDProny.jl")); using .PSDProny', 'using PauliNQS.PSDProny')
    s = re.sub(r'^const NQS = "[^"]*NQS-PP/code"\n', "", s, flags=re.M)
    s = re.sub(r'^const NQS = joinpath\(@__DIR__(?:, "\.\.")+, "code"\)\n', "", s, flags=re.M)
    return s
def fix_sh_py(path, s):
    rel_env = os.path.relpath(STUDY_ENV, os.path.dirname(path)) if path.startswith(os.path.expanduser("~/arnab/workspace/NQS-PP-study")) else STUDY_ENV
    s = s.replace("NQS-PP/code/env", "NQS-PP").replace('"~/arnab/workspace/NQS-PP/code/env"', '"~/arnab/workspace/NQS-PP"')
    s = re.sub(r'(\.\./)+code/env', rel_env, s); s = s.replace("$H/code/env", "$H/env").replace("$R/code/env", "$R/env")
    for k, v in SCRIPT_MAP.items():
        s = re.sub(r'(\$[A-Z]+|(?:\.\./)+)/?code/' + re.escape(k), f"{PKG}/{v}", s)
    s = re.sub(r'(\$[A-Z]+|(?:\.\./)+)/?code/cluster', f"{PKG}/scripts/cluster", s)
    s = s.replace("/NQS-PP/code/psd_prony/src/PSDProny.jl", "/NQS-PP/src/PSDProny.jl")
    return s
changed = []
for f in glob.glob(os.path.join(ROOT, "**", "*"), recursive=True):
    if not os.path.isfile(f) or "/.git/" in f or "/_superseded" in f or "/overleaf_upload/" in f: continue
    ext = os.path.splitext(f)[1]
    if ext not in (".jl", ".sh", ".py"): continue
    try: s = open(f).read()
    except Exception: continue
    if not re.search(r'code/|"code"|NQS-PP/code', s): continue
    t = fix_jl(f, s) if ext == ".jl" else fix_sh_py(f, s)
    if ext == ".jl": t = fix_sh_py(f, t)
    if t != s:
        changed.append(f)
        if APPLY: open(f, "w").write(t)
print(f"{len(changed)} files {'changed' if APPLY else 'would change'}"); print("\n".join(c.replace(ROOT + '/', '') for c in changed))
