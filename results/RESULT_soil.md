# Soil v1.0 — result under the criteria frozen in Amendment 7

Second biome, criteria unchanged. Registered in `CRITERIA_FROZEN.md` Amendment 7 **before
the data was touched**, including four predictions, so this can be scored rather than
narrated.

**Nothing here is released.** Not refereed yet.

## Controls

Not re-run: the control panel is a property of the profiles and the panels, not of the
catalogue, and neither changed. Recovery is catalogue-independent by construction,
because Amendment 2 pins the search space with `-Z 1000000 --domZ 1000000`, so E-values
do not move with database size.
**But §2 as frozen predicates each run's validity on spiked-in recovery inside the real
search database, and that spike test was only ever run in the 6.5M marine catalogue, not
in soil's 16.9M one.** The "realistic search space" check therefore does not cover soil's
larger space. The fixed `-Z` is why this is acceptable rather than merely convenient, but
it is a deviation from §2's literal wording and is recorded as one. The panel stands as published — 276/278 (99.3%), 3/3
primaries, 0/1,332 decoys, 0/5 negatives (`results/panel_counts.tsv`). The profile was
**not** rebuilt for this run (Amendment 7.2).

## Funnel

| stage | soil v1.0 | marine sediment v1.0 (released) |
|---|---|---|
| genomes in catalogue | 19,472 | 6,158 |
| proteins searched | **16,987,725** | 6,544,069 |
| residues searched | 4,598,581,040 | 1,861,159,640 |
| §4 profile pass | **145** | 64 |
| §5 cluster representatives | 145 | 64 |
| §6 novelty pass | **23** | 11 |
| §8 safety drops | **42** | 28 |
| §6 ∩ §8 survivors | **23** | 11 |
| §7 frozen (fold + triad) | **9** | 4 |
| §7 amended | 14 | 8 |
| ORF/chimera pass | **9/9** (strict 9/9, see below) | 9/11 (strict 8/11) |
| **candidates, criteria as frozen** | **9 proteins / 7 distinct genomes** | 4 proteins / 4 genomes |

hmmsearch independently confirms the whole catalogue was read: `Target sequences:
16,987,725 (4,598,581,040 residues searched)` for each of the three profiles.

## The nine candidates

| rep_id | len | id vs UniProt | id vs UniRef90 | id vs PAZy | fold TM | triad | MAG compl. / contam. | phylum | genus | country |
|---|---|---|---|---|---|---|---|---|---|---|
| MGYG000504190_01457 | 285 | 0.424 | 0.422 | 0.353 | **0.777** | S149/D202/H231 | **64.42** / 1.61 | Actinomycetota | DATATO01 | US |
| MGYG000503029_01446 | 292 | 0.469 | 0.474 | 0.376 | 0.746 | S159/D205/H234 | 100.0 / 1.81 | Actinomycetota | *Pseudonocardia* | Australia |
| MGYG000504203_01191 | 293 | 0.493 | 0.492 | 0.282 | 0.730 | S139/D192/H226 | 95.60 / 3.02 | Verrucomicrobiota | Palsa-1400 | US |
| MGYG000503029_01448 | 299 | 0.471 | 0.475 | 0.340 | 0.721 | S166/D213/H242 | 100.0 / 1.81 | Actinomycetota | *Pseudonocardia* | Australia |
| MGYG000500980_03909 | 333 | 0.448 | 0.409 | 0.361 | 0.704 | S196/D241/H272 | 97.29 / 3.43 | Bdellovibrionota_B | *Oligoflexus* | China |
| MGYG000506820_05108 | 347 | 0.394 | 0.479 | 0.394 | 0.700 | S215/D262/H294 | 98.75 / 1.49 | Myxococcota | DASWDH01 | US |
| MGYG000500980_05441 | 330 | 0.423 | 0.423 | 0.339 | 0.693 | S194/D239/H270 | 97.29 / 3.43 | Bdellovibrionota_B | *Oligoflexus* | China |
| MGYG000506817_03119 | 374 | 0.385 | 0.403 | 0.387 | 0.635 | S241/D288/H320 | **76.97** / 4.67 | Myxococcota | DATDJP01 | US |
| MGYG000505026_02776 | 363 | 0.419 | 0.439 | 0.369 | 0.622 | S170/D221/H251 | 92.25 / 3.82 | Chloroflexota | CALDSL01 | China |

All nine start with Met, all nine pass the ORF/chimera screen in both readings, and the
eight with GFFs have a called stop codon and sit off the contig edge. All nine clear
§6.1 against full UniRef90 (125,724,408 clusters).

**The strict reading was initially vacuous, and the referee caught it, not me.** The
first run had no contig lengths: only the GFFs were fetched, not the `.fna.fai` index
files, so `contig_len` was 0 and `bp_to_contig_end` was −1 for every candidate. The
downstream contig-edge test — the one that demoted the marine lead candidate — could not
fire at all, and "strict 9/9" asserted a filter that had not run. The `−1` was visible in
my own screen output and I did not question it. The `.fna.fai` files were then fetched
and the screen re-run; the original table is kept as
`work/soil_v1.0/orf_chimera_NO_CONTIG_LENGTHS.tsv`.

With contig lengths loaded the test is real, and the verdict is unchanged:

| rep_id | contig length | bp to downstream end | at edge? |
|---|---|---|---|
| MGYG000504190_01457 | 7,204 | 1,619 | no |
| MGYG000503029_01446 | 44,154 | 15,538 | no |
| MGYG000503029_01448 | 44,154 | 13,358 | no |
| MGYG000500980_03909 | 35,173 | 11,465 | no |
| MGYG000506820_05108 | 39,823 | 34,444 | no |
| MGYG000500980_05441 | 19,817 | 7,178 | no |
| MGYG000506817_03119 | 3,339 | 435 | no |
| MGYG000505026_02776 | 14,812 | 557 | no |
| MGYG000504203_01191 | — | — | **not tested, no GFF** |

So strict is **9/9 with 8 of 9 actually tested**. Two of the eight sit on very short
contigs: `MGYG000506817_03119` is a 374-aa gene on a **3,339 bp** contig, and
`MGYG000504190_01457` on a 7,204 bp one. Neither is edge-flagged and both genes are
complete, but 3.3 kb is thin genomic context and is reported as such.

## How the registered predictions scored

| # | prediction | outcome |
|---|---|---|
| 1 | controls recover as before | **Not tested** — not re-run, by design (7.2). Neither honest to claim nor a failure. |
| 2 | more §4 hits than 64, roughly proportional to catalogue size | **Held in direction, below the proportional expectation.** 145 against ~166 from 2.596× scaling — more than baseline, but 87% of proportional. Scoring this a clean "held" would be generous. |
| 3 | soil candidates less novel than marine sediment's | **Held at the candidate level, contradicted at the hit level.** Candidates: UniRef90 identity 0.403–0.492, median 0.439, against marine sediment's 0.342–0.450, median 0.387 — soil's are closer to known sequence, as predicted, and the leader sits 0.008 under the ceiling. But across all §4 hits the median best-UniProt identity is **lower** in soil (0.644) than in marine sediment (0.788), the opposite of the reasoning behind the prediction. Different populations, different references; the prediction was right about candidates for arguably the wrong reason. *(This corrects an earlier statement of mine that called prediction 3 simply wrong, which was based on the hit-level median alone.)* |
| 4 | more watchlist drops, since soil is where those genera live | **Held.** 42 against 28; 33 *Mycobacterium*, 5 *Streptomyces*. Not a finding about soil — the screen working. |

## What is weaker here than in the released marine-sediment result

Reported because the count is larger and that invites the wrong conclusion.

1. **No cross-assembly replication at all.** Every one of the nine comes from a single
   MAG. The marine-sediment headline candidate recurred across **8 distinct MAGs**, which
   was its strongest evidence. Nothing here has that.
2. **Nine proteins are seven observations.** `MGYG000503029_01446`/`_01448` are adjacent
   genes in one genome, and `MGYG000500980_03909`/`_05441` are a second same-genome pair.
   Tandem paralogs are one finding each. Any count stated as "nine" must also state
   "seven genomes".
3. **Less novel.** Candidate UniRef90 identities run 0.403–0.492 against a 0.50 ceiling;
   `MGYG000504203_01191` at 0.492 clears it by 0.008. Marine sediment's ran 0.342–0.450.
   **The same candidate is also the one with no GFF**, so its stop codon is `unknown` and
   the screen passes it only because unknown is not treated as incomplete. Its ORF
   completeness is **unverified, not confirmed**, and it is untested for the contig edge.
   The weakest candidate on novelty is also the least verified structurally — two facts
   about one sequence that belong in the same sentence.
4. **Two weak MAGs.** `MGYG000504190_01457` — the best fold match at TM 0.777 — sits on a
   **64.42%** complete MAG, and `MGYG000506817_03119` on a **76.97%** one. Contamination
   is ≤4.67% throughout, which is fine, but a two-thirds-complete genome is thin evidence
   for a gene's genomic context.
   **§8 as frozen sets no MAG completeness floor** — it froze *ORF* completeness only. So
   no floor is being applied here: imposing one now, after seeing which candidates it
   would remove, is exactly the post-hoc instrument change refused in Amendment 5.2. The
   numbers are reported instead, and a pre-registered completeness floor is proposed for
   **future** runs. Reported both ways, as the §7 and ORF counts already are:
   **a ≥80% genome-completeness floor would drop 2 of the 9 and 2 of the 7 genomes,
   leaving 7 proteins from 5 genomes.** Both genes are themselves complete — Met start,
   called stop, triad 54 residues from either terminus — so genome fragmentation weakens
   the taxonomic context, not the gene call.
5. **One is already annotated as a PET hydrolase.** `MGYG000500980_03909` is labelled
   `Poly(ethylene terephthalate) hydrolase` in MGnify's own pipeline. The other seven with
   GFFs are "hypothetical protein"; `MGYG000504203_01191` has no GFF, so its annotation
   status is **unknown**, not absent.
   Separately, `MGYG000504190_01457`'s nearest UniRef90 relative is itself annotated
   "poly(ethylene terephthalate) hydrolase" (0.422), while MGnify calls that gene
   hypothetical.
6. **Still a known family.** 13 of the 23 survivors' best UniRef90 hits carry
   plastic-enzyme-like names. Novel sequences in a described family, as before.

## Incidental, and relevant to the lineage strand

Five of the nine candidates come from genomes whose **genus is a GTDB placeholder**
(DATATO01, Palsa-1400, DASWDH01, DATDJP01, CALDSL01). This is first-hand support for the
point made in `NOTES.md`: placeholder lineages are the ordinary state of MAG catalogues,
not a discovery. It is evidence against reading "unnamed lineage" as "undescribed
organism", not for it.

## Artefact screen catches

Three of the 23 were flagged — `MGYG000495023_00037` and `MGYG000492793_02360`
(half_unaligned) and `MGYG000504567_04236` (chimera_suspect). **All three are outside the
nine**, so as in the marine-sediment run the artefact screens cost zero candidates. That
is twice now; it is weak evidence that the screens are lenient rather than that the
candidates are clean, and should be said that way.

## Method notes

- Structures: ESMFold, CPU, bf16, zero recycles, `--chunk 8`. `--device mps` silently
  kills the process with exit code 0 and no traceback — see `NOTES.md`.
- UniRef90: DIAMOND `--ultra-sensitive` against the local MD5-verified copy. No candidate
  sequence left the machine.
- GFFs: 16 of 21 survivor genomes have one under `species_catalogue`; non-representative
  MAGs do not. Six of the seven candidate genomes do.

## Not done

Blind referee. Fold/triad re-run at uniform settings across all 23 (the released run did
this and no verdict flipped, but it has not been done here). Marine v3.0, now confirmed
real at 24,524 species clusters, is downloaded and unsearched.

## Referee

One round, **ACCEPT_WITH_EDITS** (`referee/soil_round1.md`). Under the three-round rule
ACCEPT_WITH_EDITS ships, so there is no round 2. Nothing was marked FATAL.

All five findings are applied above:
1. The vacuous strict reading — **fixed at the root** by fetching the missing `.fna.fai`
   files and re-running, not by caveating. Strict is now 9/9 with 8 of 9 genuinely tested.
2. `MGYG000504203_01191`'s two weaknesses now stated together.
3. Prediction 2 re-scored as "held in direction, below proportional expectation".
4. The un-repeated spike test now recorded as a deviation from §2's literal wording.
5. The ≥80% completeness counterfactual now stated: 7 proteins from 5 genomes.

The referee independently verified the paralog deflation (the two *Pseudonocardia* genes
are at 27,738–28,616 and 29,897–30,796 on the same contig — two adjacent genes, not one
called twice), the prediction-3 arithmetic, the §7 numbers, the funnel arithmetic, and
that the safety screen is active rather than inert. It also made the sharpest statement
of the result's ceiling: with every candidate single-assembly and no known-chimera
positive control for the artefact screen, the artefact-freeness of all nine rests on one
unvalidated screen with no replication backstop. That is the real evidentiary limit, and
"candidates" is the only framing it supports.
