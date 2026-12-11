#!/usr/bin/env python3
"""Apply Amendment 1(d) to the control panel FILES, and re-derive the panel counts.

Referee round 1 asked for the control bookkeeping to be made clean. Checking it
turned up something the referee did not see and that is worse than what it did:

  Amendment 1(d) of CRITERIA_FROZEN.md states that P0DX29 (AmCut) and Q9L2J6
  (BHETase) were "moved from decoys to positives as genuine PET-pathway
  enzymes". That was written before the metagenome search. It was never applied
  to the files. Both are still in refs/decoys.faa and neither is in
  refs/controls_positive.faa.

  Consequence: the reported decoy specificity, "0 of 1,274", is wrong three
  ways. refs/decoys.faa holds 1,334 sequences, not 1,274; two of them pass the
  §4 stage; and those two are the two real PET-active enzymes that the
  amendment says are not decoys at all. Both are PF12740 members at the curated
  gathering threshold (405.0 and 400.3 bits), so they are in scope by §2's own
  definition.

This script does what the amendment said: moves those two into the positive
panel, removes them from the decoy panel, and additionally removes from the
decoy panel any sequence whose MD5 matches a PAZy sequence or whose accession
is a PAZy accession, which is what VALIDATION.md already claimed had been done.
It writes the panels and prints the counts, so the numbers in VALIDATION.md are
derived here rather than copied forward by hand.

Originals are kept as refs/*_PRE_AMEND1D.faa.
"""
import csv, hashlib, os, re, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
R = os.path.join(ROOT, "refs")
MOVE = {"P0DX29", "Q9L2J6"}

def read_fasta(p):
    out, h, s = [], None, []
    for line in open(p):
        line = line.rstrip("\n")
        if line.startswith(">"):
            if h is not None: out.append((h, "".join(s)))
            h = line[1:]; s = []
        else: s.append(line)
    if h is not None: out.append((h, "".join(s)))
    return out

def write_fasta(p, recs):
    with open(p, "w") as fh:
        for h, s in recs: fh.write(f">{h}\n{s}\n")

def acc_of(hdr):
    t = hdr.split()[0]
    parts = t.split("|")
    return parts[1] if len(parts) >= 2 else t

def md5(s): return hashlib.md5(s.encode()).hexdigest()

pos_p = os.path.join(R, "controls_positive.faa")
dec_p = os.path.join(R, "decoys.faa")
pos, dec = read_fasta(pos_p), read_fasta(dec_p)

for src, dst in ((pos_p, os.path.join(R, "controls_positive_PRE_AMEND1D.faa")),
                 (dec_p, os.path.join(R, "decoys_PRE_AMEND1D.faa"))):
    if not os.path.exists(dst): shutil.copy2(src, dst)

# PAZy accessions and sequence hashes, for the removal VALIDATION.md claimed
pazy_acc, pazy_md5 = set(), set()
pe = os.path.join(R, "pazy_pet_entries.tsv")
if os.path.exists(pe):
    for r in csv.DictReader(open(pe), delimiter="\t"):
        if r.get("uniprot"): pazy_acc.add(r["uniprot"])
pa = os.path.join(R, "novelty", "pazy_all.faa")
if os.path.exists(pa):
    for h, s in read_fasta(pa):
        pazy_md5.add(md5(s)); pazy_acc.add(acc_of(h))

moved, dropped_pazy, kept = [], [], []
for h, s in dec:
    a = acc_of(h)
    if a in MOVE:
        moved.append((h, s))
    elif a in pazy_acc or md5(s) in pazy_md5:
        dropped_pazy.append((h, s))
    else:
        kept.append((h, s))

pos_acc = {acc_of(h) for h, _ in pos}
pos_md5 = {md5(s) for _, s in pos}
added = [(h, s) for h, s in moved
         if acc_of(h) not in pos_acc and md5(s) not in pos_md5]

write_fasta(pos_p, pos + added)
write_fasta(dec_p, kept)

print(f"positives: {len(pos)} -> {len(pos)+len(added)} "
      f"(+{len(added)}: {[acc_of(h) for h,_ in added]})")
print(f"decoys   : {len(dec)} -> {len(kept)} "
      f"(-{len(moved)} moved to positives, -{len(dropped_pazy)} PAZy-listed)")
if dropped_pazy:
    print("  PAZy-listed sequences removed from the decoy panel:")
    for h, _ in dropped_pazy[:20]: print("   ", h.split()[0])

# re-derive the panel counts with the real filter
work = os.path.join(ROOT, "work", "reval2"); os.makedirs(work, exist_ok=True)
py = os.path.join(ROOT, ".venv", "bin", "python")
rows = []
for name in ("controls_positive", "negative_controls", "decoys"):
    faa = os.path.join(R, f"{name}.faa")
    dt = os.path.join(work, f"{name}.domtbl")
    subprocess.run(["hmmsearch", "-Z", "1000000", "--domZ", "1000000",
                    "--domtblout", dt, "-o", os.devnull,
                    os.path.join(R, "petase_profiles.hmm"), faa], check=True)
    tsv = os.path.join(work, f"{name}.pass.tsv")
    subprocess.run([py, "-I", os.path.join(ROOT, "scripts", "hmm_filter.py"),
                    dt, "--tsv", tsv], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n = sum(1 for _ in read_fasta(faa))
    p = max(0, sum(1 for _ in open(tsv)) - 1)
    rows.append((name, n, p))
    print(f"{name}: n={n} pass={p} ({100*p/n:.1f}%)")

with open(os.path.join(ROOT, "results", "panel_counts.tsv"), "w", newline="") as fh:
    w = csv.writer(fh, delimiter="\t")
    w.writerow(["panel", "n", "pass_s4", "rate"])
    for name, n, p in rows: w.writerow([name, n, p, f"{p/n:.4f}"])
print("wrote results/panel_counts.tsv")
