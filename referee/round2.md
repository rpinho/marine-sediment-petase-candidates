I've now read Amendment 5, the frozen Amendments 1(c)/2, and cross-checked the candidate tables. Here is my verdict.

REVISE

The central claim — *four metagenome sequences pass the frozen filter stack and are reported as candidates, with no activity claim* — survives, and the method is sound. Round 1's nine findings are genuinely fixed, not merely re-worded (controls.tsv regenerated; provenance filled in; UniRef90 claim withdrawn; ORF/chimera screen implemented; watchlist suffix bug fixed; the "99.3% is circular" and "safety cost zero candidates" admissions are now in the text; the sub-1e-5 hazard hit is named and quantified). The decoy bookkeeping error that round 1 missed (1,334 → two real PET enzymes passing → 0/1,332) is now surfaced honestly, and the decision not to rebuild the profile from 278 is the right call. The ORF/contig-edge decision in 5.6 is defensible (the gene is complete by the frozen text) and is correctly reported both ways (4 frozen / 3 strict).

But there are specific, fixable misstatements — one of them substantive — that a referee should not pass. They do not touch the controls, the funnel, or the four candidates' pass/fail status, so this is REVISE, not REJECT.

FINDINGS

**1. (substantive) RESULT.md §4 — "four different studies and different oceans" is false, and it props up the weakest part of the result.**
The closing independence argument for the four headline candidates reads: *"they come from four different phyla … in four different studies and different oceans. They are not four copies of one thing."* The table two paragraphs above contradicts it: **MGYG000529039_00345 and MGYG000529071_00998 are both from study ERP166174**, and both carry country/location *"not provided."* So it is three studies, not four, and "different oceans" is unsupported for at least two of them (unknown). This matters because three of the four are single-MAG, and cross-source independence is precisely the evidence offered that they are not assembly artefacts. Fix: state "three different studies (two share ERP166174)," drop or qualify "different oceans," and note that two of the four have no recorded location.

**2. (consistency) VALIDATION.md §1, decoy row — "The earlier figure of 1,274 appeared in no file and was wrong" is itself false.**
1,274 appears **twice** in CRITERIA_FROZEN.md Amendment 2 (line 276, "the 1,274-member decoy panel"; line 283, "0/1274 decoys"), and Amendment 5.2 itself calls "0 of 1,274" *"the reported decoy result."* So the number plainly appeared in a file — the frozen criteria document. Fix: correct the provenance statement to say 1,274 was reported in Amendment 2 and is superseded by 5.2.

**3. (consistency) CRITERIA_FROZEN.md Amendment 1(c) line 245 and Amendment 2 line 283 assert decoy-specificity figures now known to be false, left uncorrected in place.**
Amendment 1(c): "decoy false positives went from 2/1335 to **0/1334**." Amendment 2: "**0/1274 decoys**." Per Amendment 5.2 the panel held 1,334 and **two passed §4**, so the post-amendment state was 2/1334, and 0 is reached only after moving those two to positives (0/1332). "0/1334" was never a true state. The frozen document therefore asserts a false zero-false-positive rate on its face; the correction lives ~300 lines later in 5.2. Fix: add an inline "superseded by Amendment 5.2" marker at both figures so the document does not state a wrong specificity unqualified.

**4. (nit) RESULT.md §1 headline conflates the panel recovery with the spiked-catalogue test.**
"276 of 278 … (99.3%) … **including when the controls were spiked** into the real 6.5-million-sequence catalogue" attaches the 276/278 figure to the spiked run, but the spiked run measured **274/276** (it predates the two-enzyme fix, as §2b honestly notes). Both are 99.3% and the distinction is disclosed lower down, but the headline sentence states it wrong. Fix: give 274/276 for the spiked run in the headline, or split the clause.

**5. (nit) CRITERIA_FROZEN.md §1 claim wording "structurally confirmed PETase-like fold" overstates the evidence.**
The structures are ESMFold predictions, and §7.1/§7 (this file) concede the four headline folds exist *only* at bf16 with zero recycles. "Confirmed" is stronger than a single prediction warrants. The operative text in RESULT.md (§2 "fold to a PETase-like structure," §8 "Everything here is … predicted structure") is fine; it is only the frozen claim statement that reads too strongly. Fix: "predicted PETase-like fold."

Attack lines, briefly:
1. **Controls** — real, spiked blind under salted tags into the 6.5 M catalogue, recovery identical native/spiked; the 38 out-of-scope moves are genuine non-family folds, honestly listed. Sound (one phrasing nit, F4).
2. **Thresholds moved after results** — only Amendment 4 is post-hoc; it is demonstrated on a solved control structure (FsC/1CEX), does not touch the headline, and the frozen-exact count is preserved. Git order (freeze → amend → search) holds. Sound.
3. **Novelty** — reference is narrower than the frozen wording; this is now disclosed and the UniRef90 claim withdrawn, with the full-nr check named as outstanding. Coverage is handled correctly (≥70% of shorter sequence). Sound.
4. **Artefacts / single-MAG** — screen now implemented; single-MAG weakness is stated, except the independence overstatement in F1.
5. **Fold/triad** — pLDDT (cat. 89.7–94.5) adequate; TM 0.60 permissiveness is explicitly conceded. Sound.
6. **Specificity** — decoy-vs-metagenome distinction is made explicitly. Sound.
7. **Overclaiming** — "candidate" throughout, no activity claim; only F1 and the F5 "confirmed" wording stray.
8. **Safety** — screen real and applied; 28 dropped; suffix bug fixed; the one sub-1e-5 hit explained and shown to fail both Amendment 3 tests by a wide margin. Nothing reported that should not be. Sound.

Fix F1 (the false independence claim) and the F2/F3 stale-number corrections, and this is an ACCEPT.
