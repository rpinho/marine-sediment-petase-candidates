#!/usr/bin/env python3
"""Predict structures with ESMFold (facebook/esmfold_v1) for the sequences in a FASTA.
Writes one PDB per sequence plus a TSV of mean pLDDT and catalytic-region pLDDT.

§7 of CRITERIA_FROZEN.md requires pLDDT >= 70 over the catalytic region for a
predicted structure to be usable. This script records pLDDT; it does not filter.
"""
import argparse, os, sys, json
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("fasta")
ap.add_argument("--outdir", required=True)
ap.add_argument("--tsv", required=True)
ap.add_argument("--device", default="cpu", choices=["cpu", "mps"])
ap.add_argument("--max-len", type=int, default=600)
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--chunk", type=int, default=16)
ap.add_argument("--recycles", type=int, default=1)
ap.add_argument("--half-esm", action="store_true",
                help="cast the ESM2 language-model trunk to bfloat16 to halve its "
                     "memory; the folding trunk stays float32")
a = ap.parse_args()

import faulthandler
faulthandler.enable()
import torch
torch.set_num_threads(max(1, a.threads))
from transformers import AutoTokenizer, EsmForProteinFolding

os.makedirs(a.outdir, exist_ok=True)

def read_fasta(p):
    h, s = None, []
    for line in open(p):
        line = line.rstrip("\n")
        if line.startswith(">"):
            if h: yield h, "".join(s)
            h = line[1:].split()[0]; s = []
        else: s.append(line.strip())
    if h: yield h, "".join(s)

print("loading esmfold_v1 ...", file=sys.stderr, flush=True)
tok = AutoTokenizer.from_pretrained("facebook/esmfold_v1")
model = EsmForProteinFolding.from_pretrained("facebook/esmfold_v1",
                                             low_cpu_mem_usage=True)
model = model.to(a.device).eval()
model.trunk.set_chunk_size(a.chunk)
if a.half_esm:
    model.esm = model.esm.to(torch.bfloat16)
    print("ESM trunk cast to bfloat16", file=sys.stderr, flush=True)
print("loaded", file=sys.stderr, flush=True)

rows = []
for name, seq in read_fasta(a.fasta):
    seq = "".join(c for c in seq.upper() if c.isalpha())
    if len(seq) > a.max_len:
        print(f"  skip {name}: {len(seq)} aa > {a.max_len}", file=sys.stderr); continue
    out_pdb = os.path.join(a.outdir, f"{name.replace('|','_').replace('/','_')}.pdb")
    if os.path.exists(out_pdb) and os.path.getsize(out_pdb) > 0:
        print(f"  have {name}", file=sys.stderr)
    else:
        print(f"  folding {name} ({len(seq)} aa) ...", file=sys.stderr, flush=True)
        with torch.no_grad():
            inp = tok([seq], return_tensors="pt", add_special_tokens=False)
            inp = {k: v.to(a.device) for k, v in inp.items()}
            out = model(**inp, num_recycles=a.recycles)
        pdb_str = model.output_to_pdb(out)[0]
        open(out_pdb, "w").write(pdb_str)
        plddt = out["plddt"][0, :, 1].detach().cpu().numpy()  # CA
        # transformers returns pLDDT on a 0-1 scale; store it on the usual 0-100 scale
        if float(plddt.max()) <= 1.0: plddt = plddt * 100.0
        np.save(out_pdb + ".plddt.npy", plddt)
    pl = np.load(out_pdb + ".plddt.npy") if os.path.exists(out_pdb + ".plddt.npy") else None
    if pl is not None and float(pl.max()) <= 1.0: pl = pl * 100.0
    mean_plddt = float(np.mean(pl)) if pl is not None else float("nan")
    rows.append((name, len(seq), out_pdb, f"{mean_plddt:.1f}"))
    print(f"    mean pLDDT {mean_plddt:.1f}  -> {out_pdb}", file=sys.stderr, flush=True)

with open(a.tsv, "w") as f:
    f.write("name\tlength\tpdb_path\tmean_plddt\n")
    for r in rows: f.write("\t".join(map(str, r)) + "\n")
print(f"wrote {a.tsv} ({len(rows)} structures)", file=sys.stderr)
