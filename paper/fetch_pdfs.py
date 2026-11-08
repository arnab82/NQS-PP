#!/usr/bin/env python3
"""Re-download the arXiv PDFs listed in references_meta.json into <system>/pdfs/ (they are not committed to git)."""
import json, os, re, time, urllib.request
meta = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "references_meta.json")))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for base, m in meta.items():
    d0 = m["dirs"][0]; os.makedirs(f"{d0}/pdfs", exist_ok=True)
    pdf = f"{d0}/pdfs/{m['key']}_{base.replace('/', '_')}.pdf"
    if not os.path.exists(pdf):
        req = urllib.request.Request(f"https://arxiv.org/pdf/{base}", headers={"User-Agent": "NQS-PP-literature-fetch"})
        open(pdf, "wb").write(urllib.request.urlopen(req, timeout=60).read()); time.sleep(3); print("fetched", pdf)
    for d in m["dirs"][1:]:
        os.makedirs(f"{d}/pdfs", exist_ok=True); link = f"{d}/pdfs/{os.path.basename(pdf)}"
        if not os.path.lexists(link): os.symlink(os.path.relpath(pdf, f"{d}/pdfs"), link)
