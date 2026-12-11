#!/usr/bin/env python3
"""Apply the frozen §6 novelty criteria to the MMseqs2 alignment tables.

§6 (CRITERIA_FROZEN.md), unchanged by either amendment. A sequence is novel only if
all three hold, each measured over an alignment covering >= 70% of the SHORTER of the
two sequences:
  1. < 50% amino-acid identity to any sequence in the UniProt-side reference;
  2. < 40% amino-acid identity to every known plastic-active enzyme (PAZy);
  3. no >= 95% identity hit to any protein chain in the PDB.

Writes one row per cluster representative with its best hit in each reference, so the
numbers behind every pass or fail are auditable.
"""
import argparse, os, csv

COV_SHORT_MIN = 0.70
ID_UNIPROT_MAX = 0.50
ID_PAZY_MAX = 0.40
ID_PDB_MAX = 0.95

ap = argparse.ArgumentParser()
ap.add_argument("workdir", help="work/<biome_tag>")
ap.add_argument("--out", required=True)
a = ap.parse_args()

def read_m8(path):
    """best counting hit and best hit overall, per query"""
    best_counting, best_any = {}, {}
    if not os.path.exists(path): return best_counting, best_any
    for line in open(path):
        f = line.rstrip("\n").split("\t")
        if len(f) < 10: continue
        q, t = f[0], f[1]
        fident = float(f[2]); alnlen = int(f[3])
        qlen = int(f[4]); tlen = int(f[5])
        cov_short = alnlen / max(1, min(qlen, tlen))
        rec = (fident, cov_short, t, alnlen, qlen, tlen, float(f[8]))
        if q not in best_any or fident > best_any[q][0]: best_any[q] = rec
        if cov_short >= COV_SHORT_MIN:
            if q not in best_counting or fident > best_counting[q][0]:
                best_counting[q] = rec
    return best_counting, best_any

uni_c, uni_a = read_m8(f"{a.workdir}/nov_uniprot_ref.m8")
paz_c, paz_a = read_m8(f"{a.workdir}/nov_pazy_all.m8")
pdb_c, pdb_a = read_m8(f"{a.workdir}/nov_pdb_prot.m8")

reps = [l[1:].split()[0] for l in open(f"{a.workdir}/clu_rep_seq.fasta")
        if l.startswith(">")]

# cluster sizes, for the single_assembly flag of §5
size = {}
cl = f"{a.workdir}/clu_cluster.tsv"
if os.path.exists(cl):
    for line in open(cl):
        r = line.split("\t")[0].strip()
        size[r] = size.get(r, 0) + 1

n_pass = 0
with open(a.out, "w", newline="") as fh:
    w = csv.writer(fh, delimiter="\t")
    w.writerow(["rep_id","cluster_size","single_assembly",
                "best_uniprot_id","best_uniprot_target","best_uniprot_cov_short",
                "best_pazy_id","best_pazy_target","best_pazy_cov_short",
                "best_pdb_id","best_pdb_target",
                "novel_vs_uniprot","novel_vs_pazy","not_in_pdb","novelty_pass"])
    for r in reps:
        u = uni_c.get(r); p = paz_c.get(r); d = pdb_c.get(r)
        nu = (u is None) or (u[0] < ID_UNIPROT_MAX)
        np_ = (p is None) or (p[0] < ID_PAZY_MAX)
        nd = (d is None) or (d[0] < ID_PDB_MAX)
        ok = nu and np_ and nd
        n_pass += ok
        cs = size.get(r, 1)
        w.writerow([r, cs, "yes" if cs == 1 else "no",
            f"{u[0]:.3f}" if u else "", u[2] if u else "", f"{u[1]:.2f}" if u else "",
            f"{p[0]:.3f}" if p else "", p[2] if p else "", f"{p[1]:.2f}" if p else "",
            f"{d[0]:.3f}" if d else "", d[2] if d else "",
            nu, np_, nd, ok])

print(f"{len(reps)} cluster representatives -> {n_pass} pass §6 novelty")
print(f"wrote {a.out}")
