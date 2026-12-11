#!/usr/bin/env python3
"""Map each cluster representative to its source MAG, that MAG's GTDB lineage and
quality metrics, and how many distinct MAGs carry a member of its MGnify 50% cluster.

MGnify protein ids are <genome_accession>_<index>, so the source MAG is in the id.
The catalogue's own protein_catalogue-50.tsv maps representative -> members, which
gives genuine replication across assemblies rather than replication within our hits.
"""
import argparse, csv, os, sys
from collections import defaultdict

ap = argparse.ArgumentParser()
ap.add_argument("--reps", required=True)
ap.add_argument("--cluster-tsv", required=True)
ap.add_argument("--genome-meta", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()

reps = [l[1:].split()[0] for l in open(a.reps) if l.startswith(">")]
repset = set(reps)

meta = {}
with open(a.genome_meta) as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        meta[r["Genome"]] = r

members = defaultdict(set)
for line in open(a.cluster_tsv):
    f = line.rstrip("\n").split("\t")
    if len(f) < 2: continue
    if f[0] in repset: members[f[0]].add(f[1])

with open(a.out, "w") as f:
    f.write("rep_id\tgenome\tlineage\tcompleteness\tcontamination\tgenome_type\t"
            "country\tstudy_accession\tmgnify_cluster_members\tdistinct_genomes\n")
    for r in reps:
        g = r.rsplit("_", 1)[0]
        m = meta.get(g, {})
        mem = members.get(r, {r})
        genomes = {x.rsplit("_", 1)[0] for x in mem}
        f.write("\t".join([r, g, m.get("Lineage", ""), m.get("Completeness", ""),
                 m.get("Contamination", ""), m.get("Genome_type", ""),
                 m.get("Country", ""), m.get("Study_accession", ""),
                 str(len(mem)), str(len(genomes))]) + "\n")
print(f"wrote {a.out} for {len(reps)} representatives")
