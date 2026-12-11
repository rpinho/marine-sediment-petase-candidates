#!/usr/bin/env python3
"""Apply the frozen §8 safety screen and artefact screen.

§8 safety (hard stop — a candidate tripping any of these is DROPPED and never
appears in any public output; doubt resolves to dropping it):
  - source MAG assigned to a genus on refs/pathogen_watchlist.tsv, or to a select agent;
  - hazard similarity, as revised by Amendment 3 (the hazard reference has the target
    family removed, and the test is relative as well as absolute). A candidate is
    dropped if EITHER its best hazard bit score exceeds its best bit score against the
    benign target-family reference, OR it reaches >= 40% identity over >= 70% coverage
    of the shorter sequence to a hazard protein;
  - viral origin.

§8 artefact:
  - low-complexity / repeat content > 30%;
  - internal stop or ambiguous-residue run suggesting a frameshift or chimeric join;
  - >= 99% identity to a common laboratory-strain or reagent-contaminant protein;
  - source genome failing MGnify quality metadata, where metadata exists.

The script DROPS nothing silently: every candidate gets a row with every flag it
carries, and `drop_reason` says why if it is dropped.
"""
import argparse, csv, os, re, sys
from collections import Counter

HAZARD_ID_MAX = 0.40        # absolute test (Amendment 3)
HAZARD_COV_MIN = 0.70
LOWCOMPLEX_MAX = 0.30
LAB_ID_MAX = 0.99
LAB_GENERA = {"Escherichia", "Homo", "Saccharomyces", "Enterobacteria"}

ap = argparse.ArgumentParser()
ap.add_argument("--reps", required=True, help="cluster representative FASTA")
ap.add_argument("--hazard-m8", default=None, help="mmseqs m8 vs hazard_ref_filtered")
ap.add_argument("--family-m8", default=None, help="mmseqs m8 vs family_ref (benign target family)")
ap.add_argument("--uniprot-m8", default=None, help="mmseqs m8 vs uniprot_ref (lab check)")
ap.add_argument("--taxonomy", default=None, help="TSV: rep_id<TAB>genome<TAB>lineage")
ap.add_argument("--watchlist", default="refs/pathogen_watchlist.tsv")
ap.add_argument("--genome-meta", default=None, help="MGnify genomes-all_metadata.tsv")
ap.add_argument("--out", required=True)
a = ap.parse_args()

watch = {}
for i, line in enumerate(open(a.watchlist)):
    if i == 0: continue
    f = line.rstrip("\n").split("\t")
    if len(f) >= 2: watch[f[0].strip()] = (f[1], f[2] if len(f) > 2 else "")

def read_fasta(p):
    h, s = None, []
    for line in open(p):
        line = line.rstrip("\n")
        if line.startswith(">"):
            if h: yield h, "".join(s)
            h = line[1:].split()[0]; s = []
        else: s.append(line.strip())
    if h: yield h, "".join(s)

def low_complexity_frac(seq):
    """fraction of the sequence inside low-complexity or repeat stretches:
    windows of 12 with <= 4 distinct residues, plus homopolymer runs >= 5"""
    n = len(seq)
    if n < 12: return 1.0
    mask = [False] * n
    W = 12
    for i in range(n - W + 1):
        if len(set(seq[i:i+W])) <= 4:
            for j in range(i, i+W): mask[j] = True
    for m in re.finditer(r"(.)\1{4,}", seq):
        for j in range(m.start(), m.end()): mask[j] = True
    return sum(mask) / n

def best_hits(path):
    """-> {query: (target, fident, evalue, bits, cov_short)} ranked by bit score"""
    best = {}
    if not path or not os.path.exists(path): return best
    for line in open(path):
        f = line.rstrip("\n").split("\t")
        if len(f) < 10: continue
        q, t, fid, ev, bits = f[0], f[1], float(f[2]), float(f[8]), float(f[9])
        aln, qlen, tlen = int(f[3]), int(f[4]), int(f[5])
        cov_short = aln / max(1, min(qlen, tlen))
        if q not in best or bits > best[q][3]:
            best[q] = (t, fid, ev, bits, cov_short)
    return best

hazard = best_hits(a.hazard_m8)
family = best_hits(a.family_m8)
unip = best_hits(a.uniprot_m8)

tax = {}
if a.taxonomy and os.path.exists(a.taxonomy):
    for line in open(a.taxonomy):
        f = line.rstrip("\n").split("\t")
        if len(f) >= 3: tax[f[0]] = (f[1], f[2])

qc = {}
if a.genome_meta and os.path.exists(a.genome_meta):
    with open(a.genome_meta) as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        for r in rd:
            g = r.get("Genome") or r.get("genome") or ""
            qc[g] = r

rows = []
for name, seq in read_fasta(a.reps):
    seq = seq.upper()
    rec = dict(rep_id=name, length=len(seq),
               genome="", lineage="", genus="",
               watchlist_hit="", watchlist_category="",
               hazard_target="", hazard_evalue="", hazard_ident="", hazard_bits="",
               family_bits="", hazard_relative="", hazard_absolute="",
               low_complexity_frac=round(low_complexity_frac(seq), 3),
               ambiguous_frac=round(sum(seq.count(c) for c in "XBZJUO*") / max(1, len(seq)), 3),
               internal_stop="*" in seq[:-1],
               lab_contaminant="", genome_completeness="", genome_contamination="",
               flags="", drop_reason="", safety_pass=True, artefact_pass=True)

    g, lin = tax.get(name, ("", ""))
    rec["genome"], rec["lineage"] = g, lin
    genus = ""
    m = re.search(r"g__([A-Za-z0-9_\-]+)", lin)
    if m: genus = m.group(1)
    rec["genus"] = genus
    # GTDB splits a genus that is not monophyletic in its own tree into
    # Genus, Genus_A, Genus_B ... An exact-string test therefore lets a
    # watchlisted pathogen genus through under its suffixed name: this
    # catalogue contains Pseudomonas_E, which is Pseudomonas and which the
    # original exact test did not flag (referee round 1, finding 6). Match the
    # base name too. Only the GTDB suffix form (_ plus one or two capitals) is
    # stripped, so genera whose real names contain an underscore are untouched.
    genus_base = re.sub(r"_[A-Z]{1,2}$", "", genus) if genus else ""
    hit = (genus if genus in watch else
           genus_base if genus_base in watch else "")
    if hit:
        rec["watchlist_hit"] = genus if genus == hit else f"{genus} (GTDB split of {hit})"
        rec["watchlist_category"] = watch[hit][0]
        rec["safety_pass"] = False
        rec["drop_reason"] = f"source genus {genus} on pathogen watchlist ({watch[hit][0]})"
    if re.search(r"d__Viruses|k__Viruses", lin):
        rec["safety_pass"] = False
        rec["drop_reason"] = (rec["drop_reason"] + "; " if rec["drop_reason"] else "") + "viral origin"

    h = hazard.get(name)
    fm = family.get(name)
    fam_bits = fm[3] if fm else 0.0
    rec["family_bits"] = round(fam_bits, 1)
    if h:
        rec["hazard_target"], rec["hazard_ident"] = h[0], h[1]
        rec["hazard_evalue"], rec["hazard_bits"] = f"{h[2]:.2g}", round(h[3], 1)
        rel = h[3] > fam_bits
        ab = (h[1] >= HAZARD_ID_MAX and h[4] >= HAZARD_COV_MIN)
        rec["hazard_relative"], rec["hazard_absolute"] = rel, ab
        if rel or ab:
            rec["safety_pass"] = False
            why = []
            if rel: why.append(f"hazard bits {h[3]:.1f} > family bits {fam_bits:.1f}")
            if ab: why.append(f"{h[1]*100:.0f}% identity over {h[4]*100:.0f}% coverage")
            rec["drop_reason"] = (rec["drop_reason"] + "; " if rec["drop_reason"] else "") + \
                f"hazard match {h[0]} ({'; '.join(why)})"

    if rec["low_complexity_frac"] > LOWCOMPLEX_MAX:
        rec["artefact_pass"] = False
        rec["flags"] += "low_complexity;"
    if rec["internal_stop"]:
        rec["artefact_pass"] = False
        rec["flags"] += "internal_stop;"
    if rec["ambiguous_frac"] > 0.02:
        rec["artefact_pass"] = False
        rec["flags"] += "ambiguous_residues;"

    u = unip.get(name)
    if u and u[1] >= LAB_ID_MAX:
        og = u[0]
        if any(x.lower() in og.lower() for x in LAB_GENERA):
            rec["lab_contaminant"] = og
            rec["artefact_pass"] = False
            rec["flags"] += "lab_contaminant;"

    if g and g in qc:
        r = qc[g]
        comp = r.get("Completeness") or r.get("completeness") or ""
        cont = r.get("Contamination") or r.get("contamination") or ""
        rec["genome_completeness"], rec["genome_contamination"] = comp, cont
        try:
            if comp and float(comp) < 50.0:
                rec["artefact_pass"] = False; rec["flags"] += "genome_completeness<50;"
            if cont and float(cont) > 10.0:
                rec["artefact_pass"] = False; rec["flags"] += "genome_contamination>10;"
        except ValueError: pass

    if not rec["artefact_pass"] and not rec["drop_reason"]:
        rec["drop_reason"] = "artefact screen: " + rec["flags"].rstrip(";")
    rows.append(rec)

cols = list(rows[0].keys()) if rows else []
with open(a.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
    w.writeheader()
    for r in rows: w.writerow(r)

nsafe = sum(r["safety_pass"] for r in rows)
nart = sum(r["artefact_pass"] for r in rows)
nboth = sum(r["safety_pass"] and r["artefact_pass"] for r in rows)
print(f"{len(rows)} representatives: {nsafe} pass safety, {nart} pass artefact, "
      f"{nboth} pass both")
if len(rows) - nsafe:
    print("DROPPED ON SAFETY (never published):")
    for r in rows:
        if not r["safety_pass"]: print(f"  {r['rep_id']}: {r['drop_reason']}")
print(f"wrote {a.out}")
