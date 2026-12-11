#!/usr/bin/env python3
"""Turn the UniRef90 search into the §6.1 verdict for each survivor.

Applies §6.1 exactly as frozen: a candidate must be < 50% identical to its best
UniRef90 match, measured over >= 70% of the shorter sequence. Also reports what
the best hit is annotated as, so a hit to a *characterised PET hydrolase* can be
told apart from a hit to another uncharacterised environmental sequence — the
orchestrator's drop rule is about the former.

Writes results/uniref90_novelty.tsv and prints a table.
"""
import argparse, csv, os, re

COV_SHORT_MIN = 0.70     # §6: identity counts only over >=70% of the shorter seq
ID_MAX = 0.50            # §6.1

# Annotation words that mean "this is a characterised plastic/polyester enzyme",
# as opposed to a hypothetical or generic hydrolase.
PET_WORDS = re.compile(
    r"poly\(ethylene terephthalate\)|polyethylene terephthalate|PETase|PET hydrolase"
    r"|terephthalate|cutinase|polyesterase|MHETase|BHET", re.I)
VAGUE = re.compile(r"uncharacteri[sz]ed|hypothetical|putative|predicted|DUF", re.I)

ap = argparse.ArgumentParser()
ap.add_argument("--m8", required=True)
ap.add_argument("--label", default="uniref90")
ap.add_argument("--out", required=True)
a = ap.parse_args()

FIELDS = ["qseqid", "sseqid", "pident", "length", "qlen", "slen",
          "evalue", "bitscore", "stitle"]

best, best_counting = {}, {}
for line in open(a.m8):
    f = line.rstrip("\n").split("\t")
    if len(f) < len(FIELDS): continue
    r = dict(zip(FIELDS, f[:len(FIELDS) - 1] + ["\t".join(f[len(FIELDS) - 1:])]))
    q = r["qseqid"]
    pid = float(r["pident"]) / 100.0
    aln, qlen, slen = int(r["length"]), int(r["qlen"]), int(r["slen"])
    cov = aln / min(qlen, slen) if min(qlen, slen) else 0.0
    bits = float(r["bitscore"])
    rec = dict(target=r["sseqid"], ident=pid, cov_short=cov, aln=aln,
               qlen=qlen, slen=slen, evalue=r["evalue"], bits=bits,
               title=r["stitle"].strip())
    if q not in best or bits > best[q]["bits"]:
        best[q] = rec
    # the hit that actually counts under §6: coverage >= 70% of the shorter seq
    if cov >= COV_SHORT_MIN:
        if q not in best_counting or pid > best_counting[q]["ident"]:
            best_counting[q] = rec

rows = []
for q in sorted(set(list(best) + list(best_counting))):
    b, c = best.get(q), best_counting.get(q)
    counting_id = c["ident"] if c else 0.0
    title = (c or b or {}).get("title", "")
    rows.append(dict(
        rep_id=q,
        best_bits_target=(b or {}).get("target", ""),
        best_bits_ident=f"{b['ident']:.3f}" if b else "",
        best_bits_cov_short=f"{b['cov_short']:.3f}" if b else "",
        counting_target=(c or {}).get("target", ""),
        counting_ident=f"{counting_id:.3f}" if c else "",
        counting_cov_short=f"{c['cov_short']:.3f}" if c else "",
        counting_evalue=(c or {}).get("evalue", ""),
        counting_title=title,
        annotation_is_plastic_enzyme="yes" if PET_WORDS.search(title) else "no",
        annotation_is_vague="yes" if VAGUE.search(title) else "no",
        novel_vs_uniref90="True" if counting_id < ID_MAX else "False",
    ))

cols = list(rows[0].keys()) if rows else []
with open(a.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
    w.writeheader()
    for r in rows: w.writerow(r)

npass = sum(1 for r in rows if r["novel_vs_uniref90"] == "True")
print(f"wrote {a.out}: {npass}/{len(rows)} pass §6.1 against {a.label} "
      f"(<{ID_MAX:.0%} id over >={COV_SHORT_MIN:.0%} of the shorter sequence)")
print()
for r in rows:
    flag = "PASS" if r["novel_vs_uniref90"] == "True" else "FAIL"
    print(f"{r['rep_id']}  {flag}")
    print(f"   counting hit : {r['counting_target'] or '(none at >=70% cov)'} "
          f"id={r['counting_ident'] or '-'} cov={r['counting_cov_short'] or '-'}")
    print(f"   annotated as : {r['counting_title'][:110] or '-'}")
    print(f"   plastic-enzyme annotation: {r['annotation_is_plastic_enzyme']}"
          f"   vague: {r['annotation_is_vague']}")
