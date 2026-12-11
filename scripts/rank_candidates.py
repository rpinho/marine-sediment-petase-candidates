#!/usr/bin/env python3
"""Join the stage tables into one candidate table and rank the survivors.

Reads, for one biome:
  work/<tag>/hmm_pass.tsv            §4 profile evidence
  work/<tag>/novelty.tsv             §6 novelty evidence
  work/<tag>/safety_artefact.tsv     §8 flags and drop reasons
  work/<tag>/fold_triad.tsv          §7 fold and triad evidence (optional at this point)

Ranking is only ever applied to candidates that have already PASSED every frozen
filter. It does not and cannot rescue anything. Rank key, in order:
  1. triad complete and fold passed (§7)      — booleans, best first
  2. lower best-PAZy identity                 — more novel against known plastic enzymes
  3. lower best-UniProt identity               — more novel against UniProt
  4. larger cluster size                      — seen in more than one assembly
  5. higher profile bit score                  — stronger family assignment
"""
import argparse, csv, os, sys

def read_tsv(p, key):
    out = {}
    if not p or not os.path.exists(p): return out
    with open(p) as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            k = r.get(key)
            if k: out[k] = r
    return out

def f(v, d=None):
    try: return float(v)
    except (TypeError, ValueError): return d

def b(v):
    return str(v).strip().lower() in ("true", "yes", "1")

ap = argparse.ArgumentParser()
ap.add_argument("workdir")
ap.add_argument("--biome", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--top", type=int, default=20)
ap.add_argument("--top-out", default=None)
ap.add_argument("--fold", default=None,
                help="§7 table to join (default <workdir>/fold_triad.tsv). "
                     "Use fold_triad_FROZEN.tsv to rank under the criteria "
                     "exactly as frozen before Amendment 4.")
a = ap.parse_args()

W = a.workdir
hmm = read_tsv(f"{W}/hmm_pass.tsv", "target")
nov = read_tsv(f"{W}/novelty.tsv", "rep_id")
saf = read_tsv(f"{W}/safety_artefact.tsv", "rep_id")
fld = read_tsv(a.fold or f"{W}/fold_triad.tsv", "name")
tax = read_tsv(f"{W}/taxonomy.tsv", "rep_id")
oc  = read_tsv(f"{W}/orf_chimera.tsv", "rep_id")

def fold_row(rep):
    if rep in fld: return fld[rep]
    k = rep.replace("|", "_").replace("/", "_")
    return fld.get(k, {})

rows = []
for rep, n in nov.items():
    h = hmm.get(rep, {})
    s = saf.get(rep, {})
    t = fold_row(rep)
    novelty_pass = b(n.get("novelty_pass"))
    safety_pass = b(s.get("safety_pass", "true"))
    artefact_pass = b(s.get("artefact_pass", "true"))
    fold_pass = b(t.get("fold_pass")) if t else None
    triad_pass = b(t.get("triad_pass")) if t else None
    s7 = b(t.get("s7_pass")) if t else None
    ocr = oc.get(rep, {})
    # §8's ORF-completeness / triad-truncation / chimera criteria were frozen
    # but unimplemented until referee round 1, finding 4. A representative with
    # no entry (not folded, so never reached this stage) is not treated as a
    # pass here: only an explicit "True" counts.
    oc_pass = (ocr.get("orf_chimera_pass") == "True") if ocr else False
    oc_pass_strict = (ocr.get("orf_chimera_pass_strict") == "True") if ocr else False
    all_pass = bool(novelty_pass and safety_pass and artefact_pass and s7 and oc_pass)
    all_pass_strict = bool(novelty_pass and safety_pass and artefact_pass
                           and s7 and oc_pass_strict)
    rows.append(dict(
        rep_id=rep, biome=a.biome,
        profile=h.get("profile", ""), bitscore=f(h.get("bitscore"), 0.0),
        hmm_evalue=h.get("full_evalue", ""), target_cov=h.get("target_cov", ""),
        length=h.get("target_len", s.get("length", "")),
        cluster_size=int(f(n.get("cluster_size"), 1)),
        mgnify_cluster_members=tax.get(rep, {}).get("mgnify_cluster_members", ""),
        distinct_genomes=tax.get(rep, {}).get("distinct_genomes", ""),
        completeness=tax.get(rep, {}).get("completeness", ""),
        contamination=tax.get(rep, {}).get("contamination", ""),
        country=tax.get(rep, {}).get("country", ""),
        study_accession=tax.get(rep, {}).get("study_accession", ""),
        single_assembly=n.get("single_assembly", ""),
        best_uniprot_id=n.get("best_uniprot_id", ""),
        best_uniprot_target=n.get("best_uniprot_target", ""),
        best_pazy_id=n.get("best_pazy_id", ""),
        best_pazy_target=n.get("best_pazy_target", ""),
        best_pdb_id=n.get("best_pdb_id", ""),
        novelty_pass=novelty_pass,
        genus=s.get("genus", ""),
        lineage=s.get("lineage", "") or tax.get(rep, {}).get("lineage", ""),
        genome=s.get("genome", ""),
        watchlist_hit=s.get("watchlist_hit", ""),
        hazard_target=s.get("hazard_target", ""), hazard_evalue=s.get("hazard_evalue", ""),
        safety_pass=safety_pass, artefact_pass=artefact_pass,
        orf_incomplete=oc.get(rep, {}).get("orf_incomplete", ""),
        starts_with_met=oc.get(rep, {}).get("starts_with_met", ""),
        stop_codon_called=oc.get(rep, {}).get("stop_codon_called", ""),
        contig_edge=oc.get(rep, {}).get("contig_edge", ""),
        bp_to_contig_end=oc.get(rep, {}).get("bp_to_contig_end", ""),
        triad_margin_residues=oc.get(rep, {}).get("triad_margin_residues", ""),
        chimera_suspect=oc.get(rep, {}).get("chimera_suspect", ""),
        orf_chimera_flags=oc.get(rep, {}).get("orf_chimera_flags", ""),
        orf_chimera_pass=oc.get(rep, {}).get("orf_chimera_pass", ""),
        orf_chimera_pass_strict=oc.get(rep, {}).get("orf_chimera_pass_strict", ""),
        mgnify_product=oc.get(rep, {}).get("mgnify_product", ""),
        mgnify_pfam=oc.get(rep, {}).get("mgnify_pfam", ""),
        mgnify_ec=oc.get(rep, {}).get("mgnify_ec", ""),
        artefact_flags=s.get("flags", ""), drop_reason=s.get("drop_reason", ""),
        best_fold_ref=t.get("best_fold_ref", ""), best_fold_tm=f(t.get("best_fold_tm"), 0.0),
        triad=f"{t.get('ser','')}/{t.get('asp','')}/{t.get('his','')}" if t else "",
        motif=t.get("motif", ""), hb_ser_his=t.get("hb_ser_his", ""),
        mean_plddt=t.get("mean_plddt", ""), catalytic_plddt=t.get("catalytic_plddt", ""),
        hb_his_asp=t.get("hb_his_asp", ""),
        fold_pass=fold_pass, triad_pass=triad_pass, s7_pass=s7,
        all_filters_pass=all_pass,
        all_filters_pass_strict=all_pass_strict,
    ))

def sort_key(r):
    return (
        not r["all_filters_pass"],
        f(r["best_pazy_id"], 0.0),
        f(r["best_uniprot_id"], 0.0),
        -r["cluster_size"],
        -r["bitscore"],
    )

rows.sort(key=sort_key)
cols = list(rows[0].keys()) if rows else []
with open(a.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
    w.writeheader()
    for r in rows: w.writerow(r)

survivors = [r for r in rows if r["all_filters_pass"]]
print(f"{len(rows)} representatives written to {a.out}")
print(f"  §6 novelty pass : {sum(r['novelty_pass'] for r in rows)}")
print(f"  §8 safety pass  : {sum(r['safety_pass'] for r in rows)}")
print(f"  §8 artefact pass: {sum(r['artefact_pass'] for r in rows)}")
print(f"  §7 fold+triad   : {sum(1 for r in rows if r['s7_pass'])}")
print(f"  §8 ORF/chimera  : {sum(1 for r in rows if r['orf_chimera_pass']=='True')}")
print(f"  ALL FILTERS PASS: {len(survivors)}")
print(f"  (stricter contig-edge reading: "
      f"{sum(1 for r in rows if r['all_filters_pass_strict'])})")
dropped = [r for r in rows if not r["safety_pass"]]
if dropped:
    print(f"\n  dropped on safety (never published): {len(dropped)}")
    for r in dropped[:20]:
        print(f"    {r['rep_id']}: {r['drop_reason']}")

if a.top_out:
    top = survivors[: a.top]
    with open(a.top_out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
        w.writeheader()
        for r in top: w.writerow(r)
    print(f"\ntop {len(top)} written to {a.top_out}")
