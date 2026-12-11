I've verified all five round-2 fixes are present and correct, and that the headline numbers (278 positives / 276 recovered / 0 of 1,332 decoys / 0 of 5 negatives) are consistent across `panel_counts.tsv`, `VALIDATION.md §1–2`, `RESULT.md §1`, and `CRITERIA_FROZEN.md` Amendment 5.2. But sweeping for residual stale figures of exactly the class round 2 was about turned up one that was missed.

REVISE

The five round-2 findings in Amendment 5.10 are all genuinely addressed, not merely re-worded:
- **5.10.1** RESULT.md §4 now says "three different studies," names ERP166174 as contributing two of the four, and states two have no recorded location — the false "four studies / different oceans" claim is gone.
- **5.10.2** VALIDATION.md §1 now says where 1,274 was reported (CRITERIA Amendment 2 and inside 1(c)'s "0/1334"), retracting "appeared in no file."
- **5.10.3** Inline `***Superseded by Amendment 5.2***` markers are present at both the Amendment 1(c) "0/1334" and Amendment 2 "0/1274" points of claim (CRITERIA lines 284, 276/283).
- **5.10.4** RESULT.md §1 now attaches 276/278 to the panel and 274/276 to the spiked run, with the reason the latter predates the two-enzyme fix.
- **5.10.5** §1 of the frozen claim reads "**predicted** PETase-like fold."

The ORF/contig-edge decision (5.6) is honestly reported both ways and does not quietly loosen anything; the no-rebuild-of-profile decision is right; the already-annotated-as-PETase candidate (MGYG000527508_02123) is handled squarely in RESULT.md §4 and Amendment 5.9. The novelty-reference, safety-screen, spiked-control and overclaim lines of attack are each sound as previously resolved, and I found nothing new on them.

But one residual stale figure of the very class round 2 flagged survives, which is why this is not yet ACCEPT.

FINDINGS

1. **`results/VALIDATION.md`, §3, line 116 — stale decoy count "1,279" survives the round-2 purge.** The sentence reads: "After the amendment nothing in **1,279** negative and decoy sequences passes." 1,279 = 1,274 (the superseded decoy count) + 5 negatives. The post-amendment panel is 1,332 decoys + 5 negatives = **1,337**, as every other file now states (`panel_counts.tsv`, VALIDATION §1–2, RESULT §1, CRITERIA Amendment 5.2). So this sentence asserts a false post-amendment panel size, derived from exactly the 1,274 figure that round-2 findings 2 and 3 were supposed to eliminate — and it sits in the "separation between true and false positives" section, i.e. part of the specificity argument. **Severity:** low — it changes no pass/fail, and the specificity conclusion (zero false positives) is unaffected; but it is a demonstrable internal contradiction of the headline decoy count, and the submission's own (and round 2's) standard treats stale 1,274-derived numbers as REVISE-worthy, so reporting ACCEPT over it would be softening. **Fix:** change "1,279" to "1,337" (= 1,332 decoys + 5 negatives), or restate as "0 of 1,332 decoys and 0 of 5 negatives." After that single edit the result is, by my reading, an ACCEPT.
