# The chimera test, measured: it is weak, and two defects are now located

The blind referee's sharpest finding on the soil run was that the §8 artefact screen had
removed zero candidates across two biomes and had **no known-chimera positive control**,
so its sensitivity was unmeasured. It is now measured. **The result is bad, and worse than
"unmeasured" implied.**

Built by `scripts/build_chimera_controls.py`, screened with the frozen
`scripts/orf_chimera_screen.py`. Panels and outputs in `work/chimera_control/`.

## Design

Known chimeras were constructed by fusing the N-terminal fraction of a real target-family
enzyme to the C-terminal remainder of another protein, at three join points (30%, 50%,
70% — a lopsided join is the realistic case and the easiest to miss). Intact parent
proteins are the negatives: the screen must leave them alone.

Two panels, because the referee's own point was that real assembly chimeras usually join
*relatives*:

- **easy** — partners are the 5 non-family negative controls. The floor of difficulty.
- **hard** — partners are the decoy hydrolases, same superfamily as the target family.
  Closer to a real misassembly.

## Result

| panel | known chimeras flagged (sensitivity) | intact left alone (specificity) |
|---|---|---|
| easy | **7 / 12 = 58%** | 14 / 16 = 88% |
| hard | **8 / 12 = 67%** | **13 / 24 = 54%** |

These are for the panel built with the default seed (20261211). Rebuilt with seeds 101, 202 and 303 the same screen gives easy 75%, 67%, 83% and hard 75%, 75%, 92% sensitivity, with easy specificity 88% and hard 50–62% (self-audit, 2026-12-12). The published draw was the least favourable of the four; the conclusion below does not change.

So the screen misses roughly a third to two fifths of deliberately constructed chimeras,
and on same-superfamily intact proteins it **false-positives on 46% of them**. A screen
with 54% specificity on the realistic panel is close to uninformative there.

## Defect 1 — `halves_family_disagree` alone is enough to flag, and it should not be

**All 13 false positives across both panels** fire on exactly
`halves_family_disagree=yes, full_not_additive=no`. Family disagreement between a
protein's two halves is not evidence of a chimera: a perfectly intact multi-domain protein
routinely has one half whose best hit is a target-family member and another whose best hit
is not. Non-additivity is the discriminating signal; family disagreement on its own is
mostly noise, and because the test ORs them, the noisy one dominates.

This is the same class of error as the first version of this test, which used exact-target
equality and produced 5 false positives before being replaced. The replacement kept one
of the two bad ideas.

## Defect 2 — a half can be neither "good" nor "unaligned", and then nothing fires

`orf_chimera_screen.py` sets `half_unaligned` only when a half has **no hit at all**
(line 231: `"yes" if (n is None or c is None)`), while `halves_both_good` requires
coverage ≥ `HALF_COV` (0.60). A half that *has* a hit at, say, 40% coverage is therefore
neither `both_good` nor `half_unaligned`, so `chimera_suspect` cannot fire and no other
flag fires either.

**6 of the 9 missed chimeras are exactly this case** (`both_good=no`,
`half_unaligned=no`) — 3 in each panel. Several of them even have
`halves_family_disagree=yes`, the signal the test claims to use, and are still not
flagged.

The screen's own docstring says *"Nothing is dropped silently: every flag and every
measurement is written out."* The measurements are written, but no flag fires, so a
partially-aligned half — which is what a chimera often looks like — passes silently. The
docstring is wrong as written.

## What this does and does not change

**It changes no candidate.** Nothing is re-filtered here. The published candidates still
pass the family, novelty, fold, triad, pLDDT and ORF-completeness criteria, and the eight
with GFFs have a called stop codon and sit off the contig edge — which is independent
evidence against truncation, and is not produced by this test.

**It changes what may be claimed.** "Artefact-screened" now means screened by a test with
58–67% measured sensitivity and as little as 54% specificity. The published records say
the screen's sensitivity is *unmeasured*; that is now out of date in the direction that
understates the weakness, so the public README and the Zenodo record are being corrected.
Specifically: the screen having removed zero candidates is **no longer** merely "weak
evidence that it is lenient" — it is consistent with a test that would have missed a
third of real chimeras anyway.

**The screen is not being fixed and re-run now.** Both defects have obvious repairs —
require non-additivity rather than OR-ing family disagreement, and treat a low-coverage
half as `half_unaligned` instead of as nothing — but changing the instrument after seeing
which candidates it passed is the post-hoc change refused in Amendment 5.2 and again over
the completeness floor. The repair is pre-registered for the next FREEZE and the candidates
are re-screened there, prospectively.

## Honest limits of this control

- **Synthetic fusions are the easy case.** Real misassemblies join sequences that often
  share domains and so look additive. Both panels therefore measure an **upper bound** on
  sensitivity; the true figure on real chimeras is likely worse than 58–67%, not better.
- The partners are Swiss-Prot proteins, better represented in the reference than typical
  environmental sequences, which makes aligning the halves easier here than in a real
  catalogue.
- 12 positives per panel is a small sample: 58% is 7/12, so the confidence interval is
  wide. The conclusion that the test is unreliable does not rest on the exact percentage;
  it rests on the two located defects, which are deterministic.
