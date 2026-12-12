#!/usr/bin/env python3
"""Build a known-chimera positive control panel for the §8 chimera test.

Why this exists. The blind referee's sharpest finding on the soil run
(`referee/soil_round1.md`, finding 6) was that the artefact screen has removed zero
candidates across two biomes and has **no known-chimera positive control**, so its
sensitivity is unmeasured. A screen that has never been shown to catch anything is not
evidence that the candidates are clean. This panel measures it.

Design. A chimera that matters here is an assembly artefact: two unrelated protein
fragments joined into one called ORF. So:

  POSITIVES (the test MUST flag these): the N-terminal fraction of a real target-family
  enzyme (PF12740/PF01083 control positive) fused to the C-terminal remainder of a
  protein from a different family. Built at three join points -- 30%, 50% and 70% of the
  first protein -- because a chimera test can easily catch a half-and-half join and miss
  a lopsided one, and the lopsided case is the realistic one.

  NEGATIVES (the test MUST NOT flag these): the intact parent proteins, both the
  family members and the unrelated partners, unmodified.

That gives sensitivity on the positives and specificity on the negatives, which is what
"validated screen" has to mean. The panel is synthetic by necessity: there is no public
set of confirmed metagenome chimeras with known coordinates, and saying so is better than
implying the control is natural.

Honest limits, which belong in any result that cites this:
  - Synthetic fusions are the *easy* case. Real assembly chimeras often join relatives,
    which share domains and so look additive. This panel measures the floor of the test's
    sensitivity, not its performance on real misassemblies.
  - The partners are Swiss-Prot proteins, better represented in the reference than a
    typical environmental sequence, which makes the halves easier to align and so makes
    the test's job easier here than in a real catalogue.
"""
import argparse, random, sys

ap = argparse.ArgumentParser()
ap.add_argument("--family", default="refs/controls_positive.faa",
                help="target-family enzymes (PF12740/PF01083) to supply N-halves")
ap.add_argument("--unrelated", default="refs/negative_controls.faa",
                help="proteins from other families to supply C-halves")
ap.add_argument("--n", type=int, default=12, help="number of chimeras to build")
ap.add_argument("--seed", type=int, default=20261211)
ap.add_argument("--out", required=True)
ap.add_argument("--truth-out", required=True)
a = ap.parse_args()

FRACTIONS = [0.30, 0.50, 0.70]


def read_fasta(p):
    h, s = None, []
    for line in open(p):
        line = line.rstrip("\n")
        if line.startswith(">"):
            if h:
                yield h, "".join(s)
            h = line[1:].split()[0]
            s = []
        else:
            s.append(line.strip())
    if h:
        yield h, "".join(s)


fam = [(h, s) for h, s in read_fasta(a.family) if 200 <= len(s) <= 600]
unr = [(h, s) for h, s in read_fasta(a.unrelated) if 200 <= len(s) <= 800]
if not fam or not unr:
    sys.exit(f"need both panels non-empty: family={len(fam)} unrelated={len(unr)}")

rng = random.Random(a.seed)
rng.shuffle(fam)
rng.shuffle(unr)

recs, truth = [], []

# negatives: intact parents, which the test must leave alone
for h, s in fam[: a.n]:
    recs.append((f"NEG_intact_family_{h}", s))
    truth.append((f"NEG_intact_family_{h}", "negative", "intact target-family enzyme",
                  h, "", str(len(s)), ""))
for h, s in unr[: min(a.n, len(unr))]:
    recs.append((f"NEG_intact_unrelated_{h}", s))
    truth.append((f"NEG_intact_unrelated_{h}", "negative", "intact unrelated protein",
                  h, "", str(len(s)), ""))

# positives: real fusions at three join points
made = 0
for i in range(a.n):
    fh, fs = fam[i % len(fam)]
    uh, us = unr[i % len(unr)]
    frac = FRACTIONS[i % len(FRACTIONS)]
    cut_f = max(40, int(len(fs) * frac))
    cut_u = max(40, int(len(us) * frac))
    chim = fs[:cut_f] + us[cut_u:]
    if len(chim) < 150:
        continue
    name = f"POS_chimera_{fh}__{uh}__f{int(frac*100)}"
    recs.append((name, chim))
    truth.append((name, "positive",
                  f"N-term {int(frac*100)}% of {fh} + C-term of {uh}",
                  fh, uh, str(len(chim)), str(cut_f)))
    made += 1

with open(a.out, "w") as fh:
    for n, s in recs:
        fh.write(f">{n}\n")
        for i in range(0, len(s), 60):
            fh.write(s[i:i + 60] + "\n")

with open(a.truth_out, "w") as fh:
    fh.write("name\texpected\tconstruction\tparent_family\tparent_unrelated\tlength\tjoin_at\n")
    for row in truth:
        fh.write("\t".join(row) + "\n")

npos = sum(1 for t in truth if t[1] == "positive")
nneg = sum(1 for t in truth if t[1] == "negative")
print(f"wrote {a.out}: {npos} known chimeras (must be flagged), "
      f"{nneg} intact proteins (must not be flagged)")
print(f"wrote {a.truth_out}")
