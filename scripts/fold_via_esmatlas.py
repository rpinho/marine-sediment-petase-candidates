#!/usr/bin/env python3
"""Fold sequences with the ESM Atlas ESMFold v1 endpoint and write one PDB each.
pLDDT is read from the B-factor column, which is where ESM Atlas puts it.

DISCLOSURE NOTE: this sends each sequence to an external service. It is used here
only for sequences that are already published and whose identity reveals nothing
about this study's direction -- the control enzymes (IsPETase, LCC, PHL7) and the
negative controls. Candidate sequences from the metagenome search are folded
locally with scripts/predict_structures.py instead, so that no candidate leaves
this machine.
"""
import argparse, os, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("fasta")
ap.add_argument("--outdir", required=True)
ap.add_argument("--tsv", required=True)
a = ap.parse_args()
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

rows = []
for name, seq in read_fasta(a.fasta):
    seq = "".join(c for c in seq.upper() if c.isalpha())
    out = os.path.join(a.outdir, f"{name}.pdb")
    if not (os.path.exists(out) and os.path.getsize(out) > 1000):
        r = subprocess.run(["curl", "-sS", "-L", "--max-time", "300", "-X", "POST",
                            "--data-binary", seq,
                            "https://api.esmatlas.com/foldSequence/v1/pdb/"],
                           capture_output=True, text=True)
        if not r.stdout.startswith("HEADER"):
            print(f"  FAIL {name}: {r.stdout[:140]}", file=sys.stderr)
            continue
        open(out, "w").write(r.stdout)
    pl = np.array([float(l[60:66]) for l in open(out)
                   if l.startswith("ATOM") and l[12:16].strip() == "CA"])
    if pl.size == 0:
        print(f"  FAIL {name}: no CA atoms", file=sys.stderr); continue
    # ESM Atlas writes pLDDT in the B-factor column on a 0-1 scale; rescale to 0-100
    if pl.max() <= 1.0: pl = pl * 100.0
    np.save(out + ".plddt.npy", pl)
    rows.append((name, len(seq), out, f"{pl.mean():.1f}"))
    print(f"  {name}: {len(seq)} aa, mean pLDDT {pl.mean():.1f}", flush=True)

with open(a.tsv, "w") as f:
    f.write("name\tlength\tpdb_path\tmean_plddt\n")
    for r in rows: f.write("\t".join(map(str, r)) + "\n")
print(f"wrote {a.tsv} ({len(rows)} structures)")
