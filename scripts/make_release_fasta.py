#!/usr/bin/env python3
"""Write the candidate FASTA for release, with every piece of evidence in the header."""
import argparse, csv, os
ap = argparse.ArgumentParser()
ap.add_argument("--reps", required=True)
ap.add_argument("--table", required=True)
ap.add_argument("--ids", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
want = {l.strip() for l in open(a.ids) if l.strip()}
tab = {r["rep_id"]: r for r in csv.DictReader(open(a.table), delimiter="\t")}
seqs = {}
h = None; s = []
for line in open(a.reps):
    line = line.rstrip("\n")
    if line.startswith(">"):
        if h: seqs[h] = "".join(s)
        h = line[1:].split()[0]; s = []
    else: s.append(line)
if h: seqs[h] = "".join(s)
n = 0
with open(a.out, "w") as f:
    for i in sorted(want):
        if i not in seqs: continue
        r = tab.get(i, {})
        f.write(f">{i} biome={r.get('biome','')} genome={r.get('genome','')} "
                f"profile={r.get('profile','')} bits={r.get('bitscore','')} "
                f"uniprot_id={r.get('best_uniprot_id','')} pazy_id={r.get('best_pazy_id','')} "
                f"fold_ref={r.get('best_fold_ref','')} tm={r.get('best_fold_tm','')} "
                f"triad={r.get('triad','')} motif={r.get('motif','')} "
                f"plddt={r.get('catalytic_plddt','')} mags={r.get('distinct_genomes','')} "
                f"lineage={r.get('lineage','').replace(' ','_')}\n{seqs[i]}\n")
        n += 1
print(f"wrote {a.out} with {n} candidate sequences")
