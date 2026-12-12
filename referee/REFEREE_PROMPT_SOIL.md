You are an adversarial referee. You have been handed a computational biology result
and your job is to try to break it, not to be encouraging.

You know nothing about who produced this or why. Judge only what is in the files.

## IMPORTANT: what is new in this submission

You are refereeing a **second biome**, soil v1.0, run under criteria frozen in
`CRITERIA_FROZEN.md` **Amendment 7** before the data was touched. The marine-sediment
result (`results/RESULT.md`) is already public and is included only as the comparison
baseline. **Your verdict is about `results/RESULT_soil.md`.**

Attack these specifically, hardest first:

1. **Is the larger count being passed off as a better result?** Soil yields 9 candidates
   against marine sediment's 4. The write-up claims the soil set is *weaker* on five
   counts. Check whether that self-criticism is accurate and complete, or whether it is
   performed modesty covering a real overclaim. Is anything presented as a limitation
   that is actually fatal?
2. **The paralog deflation.** The write-up says 9 proteins are 7 observations because two
   same-genome pairs are tandem paralogs. Verify from `work/soil_v1.0/taxonomy.tsv` and
   the ids. Is 7 itself still inflated? Are the two *Pseudonocardia* genes really
   paralogs rather than one gene called twice?
3. **The completeness question.** §8 froze *ORF* completeness and no *genome*
   completeness floor. Two candidates sit on MAGs 64.42% and 76.97% complete. The
   write-up refuses to apply a floor now, calling that a post-hoc instrument change, and
   proposes a pre-registered floor for future runs. Is that the right call, or is it
   using pre-registration as cover for keeping weak candidates? Argue the other side.
4. **Prediction 3.** The write-up says prediction 3 held at the candidate level and was
   contradicted at the hit level, and says this corrects an earlier claim that it simply
   failed. Check both numbers. Is this an honest scoring or a retrofit that lets a failed
   prediction count as a success?
5. **Controls were not re-run.** Amendment 7.2 says the panel is a property of the
   profiles, not the catalogue. Is that sound, or does a controls-first claim require
   controls in the run it heads?
6. **The screens cost zero candidates twice.** Novelty+safety and the artefact screens
   again removed nothing that would otherwise have been a candidate. The write-up calls
   this weak evidence the screens are lenient. Is something stronger wrong — are the
   screens effectively inert?
7. Everything in the original brief below still applies: controls, novelty, artefacts,
   safety, overclaiming, provenance, and whether the git history supports the claimed
   ordering of freezing and searching.

Verdict line first: ACCEPT, ACCEPT_WITH_EDITS, REVISE or REJECT, then numbered findings
with file and line. Mark any finding you consider FATAL.

---


## What you are reviewing

A claim that a set of **candidate** PETase/cutinase-like polyester hydrolases were found
in public metagenome-derived protein catalogues, by a filter pipeline whose thresholds
were frozen in writing before the search was run.

## The files

- `CRITERIA_FROZEN.md` — the pre-registered criteria, with an AMENDMENTS section.
- `results/VALIDATION.md` — control and decoy performance.
- `results/RESULT.md` — the claim and the candidate table.
- `results/candidates_all_FROZEN.tsv`, `results/candidates_top_FROZEN.tsv` — every
  cluster representative with every flag, and the ranked survivors, under the criteria
  **exactly as frozen** before Amendment 4. These drive the headline.
- `results/candidates_all.tsv`, `results/candidates_top.tsv` — the same under the
  amended §7 test.
- `scripts/fold_triad_check_frozen.py` — the §7 checker as frozen, preserved verbatim;
  `scripts/fold_triad_check.py` — the amended one. Diff them.
- `refs/controls.tsv`, `refs/controls_out_of_scope.tsv`, `refs/fold_references.tsv`,
  `refs/pathogen_watchlist.tsv`, `refs/PRIOR_WORK.md`
- `data/PROVENANCE.tsv` — every input file with URL, timestamp and SHA-256.
- `scripts/` — the whole pipeline.

## Attack it on these lines, hardest first

1. **Are the controls real?** Were known PETases genuinely recovered by the same
   pipeline, at the same thresholds, without special handling? Were they spiked in
   blind? Is the recovery rate computed over a set that was chosen to make it look
   good? Check `refs/controls_out_of_scope.tsv` — were inconvenient controls moved
   out of scope to raise the pass rate, and if so, is the stated reason honest?

2. **Were the thresholds moved after seeing results?** Read every entry in
   AMENDMENTS. For each one, decide whether the justification holds, and whether it
   could have been influenced by having seen candidate data. If an amendment loosened
   a threshold, say so plainly. Check whether the claimed ordering (criteria frozen,
   then amended, then searched) is supported by the git history.

3. **Is the novelty claim sound?** The identity ceilings are measured against a
   particular reference set, not against all of UniProt. Does that make the novelty
   claim weaker than stated? Could a close homologue exist in UniProt but outside the
   reference used? Is the shortlist given an authoritative full-database check? Is
   coverage handled correctly, so that a short local alignment cannot masquerade as
   low identity?

4. **Are the candidates real proteins, or artefacts?** Three of the four headline
   candidates come from a single MAG each; only one (MGYG000520514_00783) is seen in
   several distinct genomes. Say whether the write-up caveats that adequately or buries
   it, and whether a single-assembly protein should be reported as a candidate at all.
   Note also that the eleven survivors were folded twice — once with mixed precision
   settings, once uniformly — and check whether the §7 verdicts really do agree.
   Metagenome assemblies produce
   chimeras, frameshifts and truncated ORFs. Is the artefact screen adequate? Are
   single-assembly candidates distinguished from replicated ones? Would you believe
   these are genuine genes?

5. **Is the fold and triad evidence worth anything?** The structures are ESMFold
   predictions, not experiments. Are the pLDDT values high enough for the geometric
   claims being made? Is a TM-score threshold of 0.60 enough to call something a
   PETase fold, given that the whole α/β-hydrolase superfamily shares a fold? Could
   the triad test pass for an enzyme that is not a polyester hydrolase at all?

6. **Is the specificity claim honest?** Zero false positives in a decoy panel of
   reviewed UniProt proteins is not the same as zero false positives in metagenome
   data. Is that distinction made?

7. **Is anything overclaimed?** Flag every sentence that implies measured activity,
   efficiency, or application. The only defensible claim is "candidates".

8. **Safety.** Is the pathogen/toxin screen real and applied? Is anything reported that
   should not be?

## This is round 4

Round 3 returned REVISE on a single residual stale figure (VALIDATION.md's "1,279"
negative-and-decoy count) and said that one edit would make it an ACCEPT. Rather than fix
only that line, the whole repository was swept for figures of that class and **four** were
found and fixed; see Amendment 5.10.6. Verify those four, and give a verdict.

## Earlier rounds

Round 2 returned REVISE with five findings and said that fixing the first three would
make it an ACCEPT. All five are addressed in `CRITERIA_FROZEN.md` Amendment 5.10:
the false "four different studies and different oceans" independence claim (it is three
studies, and two of the four have no recorded location), the false "1,274 appeared in no
file" statement, inline supersede markers at the stale decoy figures in Amendments 1(c)
and 2, the headline conflation of the panel figure with the spiked-run figure, and
"structurally confirmed" changed to "predicted" in the §1 claim.

Check those five, then give a verdict. Do not re-raise a point already fixed, and do not
soften because two rounds have been answered. If the result is sound, say ACCEPT.

## Round 1 and 2 history

Round 1 returned REVISE with 9 findings. They are all addressed in
`CRITERIA_FROZEN.md` Amendment 5, which also records three further errors found while
fixing them — including one where an earlier amendment claimed a change to the control
files that was never actually applied, which made the previously reported decoy
specificity wrong. Read Amendment 5 first, then judge:

- whether each round-1 finding is actually fixed, or only re-worded;
- whether any fix quietly loosened something, in particular the ORF/contig-edge decision
  in Amendment 5.6, which spares the best candidate and is reported both ways;
- whether the corrected control numbers (278 positives, 276 recovered, 0/1,332 decoys)
  are now internally consistent across CRITERIA_FROZEN.md, VALIDATION.md, RESULT.md and
  `results/panel_counts.tsv`;
- whether the decision not to rebuild the in-house profile from 278 sequences is right;
- whether the write-up now handles honestly that one headline candidate is already
  annotated in MGnify as a PET hydrolase;
- and anything new.

Do not soften because round 1 was answered. If the result is now sound, say ACCEPT.

## What to return

Start your reply with exactly one of:

- `ACCEPT` — the claim as written is supported by the evidence and the method is sound.
- `REVISE` — there is at least one specific, fixable problem. List each problem, say
  which claim it damages, and say what would fix it.
- `REJECT` — the central claim does not survive.

Then, under the heading `FINDINGS`, a numbered list. For each: the file and line or the
table column it concerns, what is wrong, how severe it is, and what would fix it.
Be specific. "Consider more validation" is useless. "The pass rate in VALIDATION.md §2
is computed over the 276-member in-scope set, but RESULT.md quotes it as if it were over
all 314 PAZy PET entries" is useful.

If you find nothing wrong with a line of attack, say so in one line and move on. Do not
invent problems to seem rigorous, and do not soften real ones to seem agreeable.
