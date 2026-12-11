#!/usr/bin/env python3
"""Apply the frozen §4 HMM-stage criteria (Amendments 1 and 2, 2026-12-11) to a
hmmsearch --domtblout file. Prints passing target ids, one per line, to stdout
and a TSV of evidence to the path given by --tsv.

hmmsearch MUST be run with -Z 1000000 --domZ 1000000 so that the E-value guards
mean the same thing on a 1.5k validation set and on a 20M-sequence catalogue."""
import sys, argparse
GA = {"PETase": 28.0, "Cutinase": 25.9}      # Pfam curated gathering thresholds
CUSTOM = "PAZy_PETfold"
CUSTOM_BITS = 125.0                           # supplementary profile: bit-score floor
                                              # (Amendment 2; DB-size independent)
FULL_E, DOM_E, MIN_COV, LMIN, LMAX = 1e-10, 1e-8, 0.70, 150, 600

ap = argparse.ArgumentParser()
ap.add_argument("domtbl"); ap.add_argument("--tsv", default=None)
a = ap.parse_args()

best = {}
for line in open(a.domtbl):
    if line.startswith("#"): continue
    f = line.split()
    if len(f) < 23: continue
    t, tlen, q = f[0], int(f[2]), f[3]
    fe, fsc, de = float(f[6]), float(f[7]), float(f[11])
    af, at = int(f[17]), int(f[18])
    tcov = (at - af + 1) / tlen
    if not (LMIN <= tlen <= LMAX): continue
    if fe > FULL_E or de > DOM_E: continue
    if tcov < MIN_COV: continue
    if q in GA:
        if fsc < GA[q]: continue
    elif q == CUSTOM:
        if fsc < CUSTOM_BITS: continue
    else:
        continue
    k = t
    if k not in best or fe < best[k][2]:
        best[k] = (t, q, fe, de, fsc, tcov, tlen, af, at)

for t in sorted(best): print(t)
if a.tsv:
    with open(a.tsv, "w") as o:
        o.write("target\tprofile\tfull_evalue\tdom_evalue\tbitscore\ttarget_cov\t"
                "target_len\tali_from\tali_to\n")
        for t in sorted(best):
            r = best[t]
            o.write(f"{r[0]}\t{r[1]}\t{r[2]:.3g}\t{r[3]:.3g}\t{r[4]:.1f}\t"
                    f"{r[5]:.3f}\t{r[6]}\t{r[7]}\t{r[8]}\n")
