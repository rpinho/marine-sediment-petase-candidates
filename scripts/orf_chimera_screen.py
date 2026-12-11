#!/usr/bin/env python3
"""The two §8 artefact criteria that were written down but never implemented.

Referee round 1, finding 4. §8 of CRITERIA_FROZEN.md lists among the artefact
screens:

  - "the ORF is incomplete at either end in a way that truncates the triad"
  - "evidence of a frameshift or of a chimeric join inside the aligned region"

scripts/safety_artefact_screen.py implements neither. That matters most for the
candidates with the least assembly support, which is exactly where this result
has three of its four headline candidates (one MAG each). RESULT.md conceded the
gap in prose; conceding it is not screening for it.

Three tests, all absolute, none of them able to rescue anything:

1. ORF completeness, from MGnify's own Prodigal/Prokka GFF for the source MAG,
   which is what §8 actually froze: "the ORF is incomplete at either end in a
   way that truncates the triad". An ORF is incomplete if it has no initiator
   Met, or if its CDS carries no stop codon (a complete CDS spans 3*(aa+1)
   bases: three per residue plus the stop). Flag `orf_incomplete`.

   A first version of this test instead flagged any CDS lying within EDGE_BP of
   a contig end, and that flagged two proteins including the best candidate.
   That test does not measure what was frozen. Both flagged ORFs turned out to
   be complete genes that merely sit near a contig end: MGYG000520514_00783
   begins 16,219 bp inside its contig and its stop codon is called 37 bp before
   the end, and MGYG000528915_01875 likewise. Proximity of a *finished* gene to
   a contig end says nothing about whether that gene is truncated. So
   `contig_edge` is still measured and written out for every candidate, but it
   is reported rather than used to drop, and RESULT.md gives the candidate count
   both ways so the stricter reading is visible and costed.
   The contig length comes from the genome's .fna.fai.

2. Triad truncation. Even a complete-looking ORF is no use if the catalytic
   triad sits at the very edge of the modelled sequence, because a truncated
   C-terminus is the common way an assembly break produces a plausible-looking
   partial hydrolase. Flag `triad_near_terminus` when any triad residue is
   within TRIAD_MARGIN residues of either end of the protein.

3. Chimera / frameshift. Split the protein at its midpoint and search each half
   separately, against both the §6 UniProt reference and the benign
   target-family reference (PF12740 + PF01083 + PAZy).

   A first version of this test asked whether the two halves' single best
   UniProt hits were the same accession, and flagged five of the eleven. That
   test was wrong, and the output showed why: for every one of the eleven the
   full-length bit score was approximately the sum of the two halves' scores,
   and all three identities sat at the same ~30%. That is one contiguous domain
   matching many near-equivalent remote homologues, where which homologue wins
   is a coin toss — not a chimeric join. Exact-target equality is the wrong
   question at 30% identity.

   The test implemented is family consistency plus score additivity, which is
   what a chimera would actually break:
     - `halves_family_disagree`: one half's best hit is a target-family member
       and the other half has a good hit that is not, or neither half hits the
       family. Two halves of a real cutinase both land in the cutinase family
       even when they pick different relatives.
     - `full_not_additive`: the full-length best hit scores less than
       ADDITIVITY x the better half. A genuine single domain gains score when
       aligned whole; a chimera does not, because no single reference protein
       spans the join.
   `chimera_suspect` requires both halves to have a good hit AND
   (family disagreement OR non-additivity). A half with no hit at all is
   reported as `half_unaligned` rather than silently passing.

Nothing is dropped silently: every flag and every measurement is written out.

Usage:
  orf_chimera_screen.py --ids <file> --faa <survivors.faa> --gffdir <dir>
      --uniprot-db <mmseqs db> --out <tsv> [--tmp <dir>]
"""
import argparse, csv, os, re, subprocess, sys, tempfile

EDGE_BP = 100          # a CDS within this many bp of a contig end is at the edge
TRIAD_MARGIN = 10      # triad residue this close to either terminus is suspect
HALF_COV = 0.60        # a half "has a good hit" at this coverage of the half
ADDITIVITY = 1.20      # full-length best hit must beat this x the better half

ap = argparse.ArgumentParser()
ap.add_argument("--ids", required=True)
ap.add_argument("--faa", required=True)
ap.add_argument("--gffdir", required=True)
ap.add_argument("--uniprot-db", required=True)
ap.add_argument("--family-db", required=True,
                help="mmseqs db of the benign target family (PF12740+PF01083+PAZy)")
ap.add_argument("--fold-triad", default=None,
                help="fold_triad tsv, for the triad positions")
ap.add_argument("--out", required=True)
ap.add_argument("--tmp", default=None)
a = ap.parse_args()

tmp = a.tmp or tempfile.mkdtemp(prefix="orfchim")
os.makedirs(tmp, exist_ok=True)

want = [l.strip() for l in open(a.ids) if l.strip()]

def read_fasta(p):
    out, h, s = {}, None, []
    for line in open(p):
        line = line.rstrip("\n")
        if line.startswith(">"):
            if h: out[h.split()[0]] = "".join(s)
            h = line[1:]; s = []
        else: s.append(line)
    if h: out[h.split()[0]] = "".join(s)
    return out

seqs = read_fasta(a.faa)

triad = {}
if a.fold_triad and os.path.exists(a.fold_triad):
    for r in csv.DictReader(open(a.fold_triad), delimiter="\t"):
        pos = []
        for k in ("ser", "asp", "his"):
            m = re.search(r"(\d+)", r.get(k, "") or "")
            if m: pos.append(int(m.group(1)))
        if pos: triad[r["name"]] = pos

# ---------- 1 + 2: ORF completeness from the GFF, triad position ----------
def gff_info(pid):
    genome = pid.split("_")[0]
    gff = os.path.join(a.gffdir, f"{genome}.gff")
    fai = os.path.join(a.gffdir, f"{genome}.fna.fai")
    if not (os.path.exists(gff) and os.path.getsize(gff) > 1000):
        return dict(gff_found="no")
    contig_len = {}
    if os.path.exists(fai):
        for line in open(fai):
            f = line.split("\t")
            if len(f) >= 2: contig_len[f[0]] = int(f[1])
    for line in open(gff):
        if line.startswith("#") or f"ID={pid};" not in line: continue
        f = line.rstrip("\n").split("\t")
        if len(f) < 9 or f[2] != "CDS": continue
        contig, start, end, strand, attrs = f[0], int(f[3]), int(f[4]), f[6], f[8]
        clen = contig_len.get(contig, 0)
        d_start, d_end = start - 1, (clen - end if clen else -1)
        partial = ""
        m = re.search(r"partial=(\d+)", attrs)
        if m: partial = m.group(1)
        prod = (re.search(r"product=([^;]*)", attrs) or [None, ""])[1]
        pfam = (re.search(r"pfam=([^;]*)", attrs) or [None, ""])[1]
        ec = (re.search(r"eC_number=([^;]*)", attrs) or [None, ""])[1]
        edge = (d_start <= EDGE_BP) or (clen and d_end <= EDGE_BP)
        cds_len = end - start + 1
        return dict(gff_found="yes", contig=contig, contig_len=str(clen),
                    cds_len=str(cds_len),
                    cds_start=str(start), cds_end=str(end), strand=strand,
                    bp_to_contig_start=str(d_start),
                    bp_to_contig_end=str(d_end),
                    prodigal_partial=partial,
                    contig_edge="yes" if edge else "no",
                    mgnify_product=prod, mgnify_pfam=pfam, mgnify_ec=ec)
    return dict(gff_found="cds_not_in_gff")

# ---------- 3: chimera by split-half best-hit consistency ----------
halves = os.path.join(tmp, "halves.faa")
with open(halves, "w") as fh:
    for i in want:
        s = seqs.get(i)
        if not s: continue
        mid = len(s) // 2
        fh.write(f">{i}__N\n{s[:mid]}\n>{i}__C\n{s[mid:]}\n")
        fh.write(f">{i}__FULL\n{s}\n")

qdb = os.path.join(tmp, "qdb")
subprocess.run(["mmseqs", "createdb", halves, qdb], check=True,
               stdout=subprocess.DEVNULL)

def search(db, tag):
    res = os.path.join(tmp, f"res_{tag}")
    m8 = os.path.join(tmp, f"halves_{tag}.m8")
    subprocess.run(["mmseqs", "search", qdb, db, res,
                    os.path.join(tmp, f"s_{tag}"), "-s", "7.5",
                    "--max-seqs", "500", "-e", "1e-3", "--threads", "8"],
                   check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["mmseqs", "convertalis", qdb, db, res, m8,
                    "--format-output",
                    "query,target,fident,alnlen,evalue,bits,qlen,tlen,qstart,qend"],
                   check=True, stdout=subprocess.DEVNULL)
    out = {}
    for line in open(m8):
        f = line.rstrip("\n").split("\t")
        if len(f) < 10: continue
        q, t, fid, aln, bits, qlen = f[0], f[1], float(f[2]), int(f[3]), float(f[5]), int(f[6])
        cur = out.get(q)
        if cur is None or bits > cur["bits"]:
            out[q] = dict(target=t, fident=fid, alnlen=aln, bits=bits,
                          qlen=qlen, cov=aln / qlen if qlen else 0.0)
    return out

best = search(a.uniprot_db, "uni")
fam = search(a.family_db, "fam")

rows = []
for i in want:
    s = seqs.get(i, "")
    rec = dict(rep_id=i, length=str(len(s)))
    rec.update(gff_info(i))

    # §8 as frozen: is the ORF itself incomplete?
    has_met = bool(s) and s[0] == "M"
    cl = rec.get("cds_len", "")
    has_stop = (cl.isdigit() and int(cl) == 3 * (len(s) + 1)) if cl else None
    rec["starts_with_met"] = "yes" if has_met else "no"
    rec["stop_codon_called"] = ("yes" if has_stop else
                                "no" if has_stop is False else "unknown")
    rec["orf_incomplete"] = "yes" if (not has_met or has_stop is False) else "no"

    # triad position relative to the termini
    tp = triad.get(i, [])
    if tp and s:
        margin = min(min(tp), len(s) - max(tp))
        rec["triad_positions"] = "/".join(str(x) for x in sorted(tp))
        rec["triad_margin_residues"] = str(margin)
        rec["triad_near_terminus"] = "yes" if margin < TRIAD_MARGIN else "no"
    else:
        rec["triad_positions"] = ""; rec["triad_margin_residues"] = ""
        rec["triad_near_terminus"] = "unknown"

    n, c, full = best.get(f"{i}__N"), best.get(f"{i}__C"), best.get(f"{i}__FULL")
    for tag, h in (("n", n), ("c", c), ("full", full)):
        rec[f"{tag}_target"] = h["target"] if h else ""
        rec[f"{tag}_fident"] = f"{h['fident']:.3f}" if h else ""
        rec[f"{tag}_cov"] = f"{h['cov']:.3f}" if h else ""
        rec[f"{tag}_bits"] = f"{h['bits']:.1f}" if h else ""
    both_good = bool(n and c and n["cov"] >= HALF_COV and c["cov"] >= HALF_COV)
    rec["halves_both_good"] = "yes" if both_good else "no"
    rec["half_unaligned"] = "yes" if (n is None or c is None) else "no"

    # does each half land in the benign target family at all?
    fn, fc = fam.get(f"{i}__N"), fam.get(f"{i}__C")
    rec["n_family_hit"] = fn["target"] if fn else ""
    rec["c_family_hit"] = fc["target"] if fc else ""
    rec["n_family_bits"] = f"{fn['bits']:.1f}" if fn else ""
    rec["c_family_bits"] = f"{fc['bits']:.1f}" if fc else ""
    n_in = bool(fn and fn["cov"] >= HALF_COV)
    c_in = bool(fc and fc["cov"] >= HALF_COV)
    fam_disagree = (n_in != c_in) or (not n_in and not c_in)
    rec["halves_family_disagree"] = "yes" if fam_disagree else "no"

    # a real single domain gains score when aligned whole
    nb = n["bits"] if n else 0.0
    cb = c["bits"] if c else 0.0
    fb = full["bits"] if full else 0.0
    rec["full_bits_vs_better_half"] = f"{fb / max(nb, cb, 1.0):.2f}"
    not_add = fb < ADDITIVITY * max(nb, cb)
    rec["full_not_additive"] = "yes" if not_add else "no"

    rec["chimera_suspect"] = ("yes" if (both_good and (fam_disagree or not_add))
                              else "no")

    # §8 as frozen: ORF incompleteness, triad truncation, chimera/frameshift
    flags = [k for k in ("orf_incomplete", "triad_near_terminus",
                         "chimera_suspect", "half_unaligned")
             if rec.get(k) == "yes"]
    rec["orf_chimera_flags"] = ",".join(flags)
    rec["orf_chimera_pass"] = "False" if flags else "True"
    # the stricter alternative reading, reported but not used to drop
    strict = flags + (["contig_edge"] if rec.get("contig_edge") == "yes" else [])
    rec["orf_chimera_flags_strict"] = ",".join(strict)
    rec["orf_chimera_pass_strict"] = "False" if strict else "True"
    rows.append(rec)

# union of keys, in first-seen order: a row whose genome has no GFF carries
# fewer keys, so taking the first row's keys would drop columns
cols = []
for r in rows:
    for k in r:
        if k not in cols: cols.append(k)
with open(a.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", restval="")
    w.writeheader()
    for r in rows: w.writerow(r)

npass = sum(1 for r in rows if r["orf_chimera_pass"] == "True")
nstrict = sum(1 for r in rows if r["orf_chimera_pass_strict"] == "True")
print(f"wrote {a.out}: {npass}/{len(rows)} pass §8 as frozen "
      f"(ORF completeness, triad truncation, chimera)")
print(f"  under the stricter contig-edge reading: {nstrict}/{len(rows)}")
for r in rows:
    if r["orf_chimera_flags_strict"] or r["gff_found"] != "yes":
        print(f"  {r['rep_id']}: gff={r['gff_found']} "
              f"flags={r['orf_chimera_flags'] or '-'} "
              f"strict={r['orf_chimera_flags_strict'] or '-'} "
              f"met={r.get('starts_with_met','?')} stop={r.get('stop_codon_called','?')} "
              f"bp_to_ends={r.get('bp_to_contig_start','?')}/{r.get('bp_to_contig_end','?')} "
              f"triad_margin={r.get('triad_margin_residues','?')}")
