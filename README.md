# Candidate polyester hydrolases in marine sediment and soil metagenomes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25108261.svg)](https://doi.org/10.5281/zenodo.25108261)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Candidate PETase/cutinase-family hydrolases found in MGnify protein catalogues by a
filter stack frozen and committed before any data was downloaded. **Two biomes:** marine
sediment (v1, 4 candidates) and soil (v2, 9 candidates from 7 genomes).

*(The repository name says marine sediment because that is where it started. The soil run
was added in v2 under the same frozen criteria.)*

**These are candidates. No protein here was expressed, purified or assayed, and no
plastic was degraded.** The claim is that these sequences have the family assignment, a
predicted PETase-like fold, a complete Ser–Asp–His catalytic triad at a solved enzyme's
own positions, and no known relative above the frozen identity ceilings. Whether any of
them hydrolyses PET is untested.

Not peer-reviewed. A blind clean-room referee ran four rounds against the marine-sediment
result and one against soil; that is not peer review. Reports are in
[`referee/`](referee/), with the findings raised and what changed in response.

## Read this before the candidate tables: what this evidence cannot do

Stated here rather than at the bottom, because the counts invite more than they support.

- **Every soil candidate is single-assembly.** All nine come from one MAG each. The
  marine-sediment lead candidate recurred across **8 distinct MAGs**, and that was its
  strongest evidence. Nothing in the soil set has any cross-assembly replication.
- **The artefact screen has now been measured against known chimeras, and it is weak.**
  It removed **zero** candidates across both biomes. A positive-control panel of
  deliberately constructed chimeras (`results/CHIMERA_CONTROL.md`) puts its sensitivity at
  **58% on unrelated-partner fusions and 67% on same-superfamily fusions** for the
  published panel draw (58–83% and 67–92% over four random panel draws), with
  specificity as low as **54%** on the latter — it false-positives on 46% of *intact*
  same-superfamily proteins. Two deterministic defects are located in that write-up: family
  disagreement between halves is enough to flag on its own when it should not be, and a
  half aligned below the coverage threshold falls through both flags so nothing fires at
  all. So "artefact-screened" here means screened by an unreliable test, and the screen
  passing everything is consistent with a test that would have missed roughly one real
  chimera in four (8–42% across panel draws) anyway. Both panels measure an *upper bound*: synthetic fusions are the easy
  case. **The screen is deliberately not repaired retroactively** — changing the
  instrument after seeing which candidates it passed is the post-hoc change refused
  elsewhere in this project; the repair is pre-registered for the next run.
  What does *not* depend on this test: the eight soil candidates with GFFs have a called
  stop codon and sit off the contig edge, which is independent evidence against truncation.
- **Nine soil proteins are seven observations.** Two same-genome paralog pairs are in
  there (`MGYG000503029_01446`/`_01448` are adjacent genes; `MGYG000500980_03909`/`_05441`
  are on two contigs of one MAG). Any count stated as nine must also state seven genomes.

Together those three mean the artefact-freeness of the soil set rests on one unvalidated
screen with no replication backstop. "Candidates" is the only framing this supports, and
the comparison below is not a ranking of biomes by productivity.

## Controls first

| panel | n | recovered | source |
|---|---|---|---|
| known plastic-active enzymes | 278 | **276 (99.3%)** | [`results/panel_counts.tsv`](results/panel_counts.tsv) |
| primary controls (IsPETase, LCC, PHL7) | 3 | **3** | same |
| decoys (related hydrolases, non-plastic) | 1,332 | **0** | same |
| negative controls | 5 | **0** | same |

Spiked blind into the real catalogue under salted opaque tags, recovery was **274/276**
with the panel as it then stood, and the native hit count was identical at 64
([`results/VALIDATION.md`](results/VALIDATION.md) §2b). The 99.3% figure is close to
circular — the profiles were built from these families — and that is spelled out in
VALIDATION.md rather than left for a reader to notice.

## The two runs side by side

| | marine sediment v1.0 | soil v1.0 |
|---|---|---|
| genomes in catalogue | 6,158 | 19,472 |
| proteins searched | 6,544,069 | **16,987,725** |
| residues | 1,861,159,640 | 4,598,581,040 |
| §4 profile pass | 64 | 145 |
| §6 novelty pass | 11 | 23 |
| §8 safety drops | 28 | 42 |
| §7 frozen (fold + triad) | 4 | **9** |
| §7 amended | 8 | 14 |
| **candidates as frozen** | **4 proteins / 4 genomes** | **9 proteins / 7 genomes** |
| cross-assembly replication | lead candidate in 8 MAGs | **none** |
| candidate novelty vs UniRef90 | 0.342–0.450 (median 0.387) | 0.403–0.492 (median 0.439) |

Soil returns more candidates and weaker ones. Full detail and the registered predictions
are in [`results/RESULT_soil.md`](results/RESULT_soil.md); the marine-sediment result is
in [`results/RESULT.md`](results/RESULT.md).

## The four marine-sediment candidates

Criteria exactly as frozen. Searched: **6,544,069** proteins / 1,861,159,640 residues.

| rep_id | lineage | id vs UniProt | id vs UniRef90 | id vs PAZy | fold TM | triad | distinct MAGs |
|---|---|---|---|---|---|---|---|
| MGYG000520514_00783 | Archaea, Thermoplasmatota | 0.336 | 0.342 | 0.326 | 0.691 | S175/D225/H257 | **8** |
| MGYG000529071_00998 | Chloroflexota | 0.381 | 0.396 | 0.347 | 0.631 | S168/D225/H256 | 1 |
| MGYG000529039_00345 | Spirochaetota | 0.407 | 0.377 | 0.325 | 0.704 | S193/D241/H272 | 1 |
| MGYG000527508_02123 | Pseudomonadota, *Ketobacter* | 0.454 | 0.450 | 0.306 | 0.711 | S170/D217/H248 | 1 |

Full funnel: 64 pass the profile stage → 11 survive novelty, safety and artefact screens
→ 4 pass the fold and triad test as frozen (**3** under a stricter contig-edge reading).
Under the amended, family-matched triad test the counts are 8 and 7. Both are reported;
[`results/RESULT.md`](results/RESULT.md) has the full table and every near miss.

## The nine soil candidates

Criteria exactly as frozen (Amendment 7, registered before the data was touched).
Searched: **16,987,725** proteins / 4,598,581,040 residues. **Nine proteins, seven
genomes.**

| rep_id | id vs UniProt | id vs UniRef90 | id vs PAZy | fold TM | triad | MAG compl./contam. | phylum | genus |
|---|---|---|---|---|---|---|---|---|
| MGYG000504190_01457 | 0.424 | 0.422 | 0.353 | **0.777** | S149/D202/H231 | **64.42** / 1.61 | Actinomycetota | DATATO01 |
| MGYG000503029_01446 | 0.469 | 0.474 | 0.376 | 0.746 | S159/D205/H234 | 100.0 / 1.81 | Actinomycetota | *Pseudonocardia* |
| MGYG000504203_01191 | 0.493 | 0.492 | 0.282 | 0.730 | S139/D192/H226 | 95.60 / 3.02 | Verrucomicrobiota | Palsa-1400 |
| MGYG000503029_01448 | 0.471 | 0.475 | 0.340 | 0.721 | S166/D213/H242 | 100.0 / 1.81 | Actinomycetota | *Pseudonocardia* |
| MGYG000500980_03909 | 0.448 | 0.409 | 0.361 | 0.704 | S196/D241/H272 | 97.29 / 3.43 | Bdellovibrionota_B | *Oligoflexus* |
| MGYG000506820_05108 | 0.394 | 0.479 | 0.394 | 0.700 | S215/D262/H294 | 98.75 / 1.49 | Myxococcota | DASWDH01 |
| MGYG000500980_05441 | 0.423 | 0.423 | 0.339 | 0.693 | S194/D239/H270 | 97.29 / 3.43 | Bdellovibrionota_B | *Oligoflexus* |
| MGYG000506817_03119 | 0.385 | 0.403 | 0.387 | 0.635 | S241/D288/H320 | **76.97** / 4.67 | Myxococcota | DATDJP01 |
| MGYG000505026_02776 | 0.419 | 0.439 | 0.369 | 0.622 | S170/D221/H251 | 92.25 / 3.82 | Chloroflexota | CALDSL01 |

Specific to the soil set, beyond the ceiling stated at the top:

- **`MGYG000504203_01191` is the weakest candidate twice over.** Its UniRef90 identity of
  0.492 clears the 0.50 ceiling by 0.008, and it is the one candidate with no GFF, so its
  stop codon is `unknown` and its ORF completeness is **unverified rather than
  confirmed**. It is also the one not tested for the contig edge.
- **Two candidates sit on incomplete MAGs** — 64.42% and 76.97%, the first being the best
  fold match in the whole study at TM 0.777. §8 as frozen sets no genome-completeness
  floor; it froze *ORF* completeness only. No floor is applied here, because choosing one
  after seeing which candidates it would remove is a post-hoc instrument change.
  **Reported both ways: a ≥80% floor would leave 7 proteins from 5 genomes.**
- **Two sit on very short contigs** — a 374-aa gene on a 3,339 bp contig, and another on
  7,204 bp. Both genes are complete and off the contig edge, but that is thin context.
- **`MGYG000500980_03909` is already annotated** by MGnify as
  `Poly(ethylene terephthalate) hydrolase`, as one marine candidate was. Separately,
  `MGYG000504190_01457`'s nearest UniRef90 relative is annotated a PET hydrolase while
  MGnify calls that gene hypothetical.
- **The strict ORF/chimera figure was wrong in the first pass and the referee caught it.**
  Only GFFs had been fetched, not the `.fna.fai` index files, so contig lengths were 0 and
  the downstream contig-edge test could not fire — "strict 9/9" asserted a filter that had
  not run. The index files were fetched and the screen re-run; the uncorrected table is
  kept as [`evidence/soil/orf_chimera_NO_CONTIG_LENGTHS.tsv`](evidence/soil/orf_chimera_NO_CONTIG_LENGTHS.tsv).
  The verdict did not change, but it was not evidence until it was re-run.
- **Five of the nine come from genomes with GTDB placeholder genera.** That is evidence
  that unnamed lineages are the ordinary state of MAG catalogues, not a discovery.

The soil controls were **not** re-run: the panel is a property of the profiles and panels,
and neither changed, with E-values pinned by `-Z 1000000`. But §2 as frozen ties each
run's validity to spiked-in recovery inside the real search database, and that spike test
was only ever run in the 6.5M marine catalogue — not in soil's 16.9M one. Recorded as a
deviation from §2's literal wording.

## What this is not

- **Not a new family.** All 11 survivors sit in PF12740/PF01083, and 9 of their 11
  nearest UniRef90 relatives are already annotated as cutinase-like. These are novel
  *sequences* in a known family.
- **Not undescribed, for one of the four.** MGYG000527508_02123 is already annotated in
  MGnify's own pipeline as `Poly(ethylene terephthalate) hydrolase`, EC 3.1.1.101,
  similar to IsPETase. The other three carry PF12740 but are labelled only "hypothetical
  protein".
- **Not hidden data.** Every sequence here is in a public catalogue anyone can download.
  What this adds is a family-confirmed, novelty-quantified, fold- and triad-verified,
  safety-screened shortlist with the evidence attached.
- **Not experimental structures.** ESMFold predictions, and the four headline ones were
  folded at bf16 with zero recycles because fp32 did not fit in the machine's 48 GB.
  Catalytic-region pLDDT is 89.7–94.5, which is the model's own confidence, not a check.
- **Not a permissive-bar escape.** TM ≥ 0.60 is permissive for the α/β-hydrolase
  superfamily, which shares this fold widely. The four sit at 0.63–0.71.
- **One biome.** Marine sediment only. MGnify publishes no landfill or compost genome
  catalogue.

## Novelty

Identity ceilings were frozen at <50% vs UniProt, <40% vs every known plastic-active
enzyme, and no ≥95% PDB hit. All four clear them, and all 11 survivors also clear the
50% ceiling against **UniRef90 release 2026_04 in full — 125,724,408 clusters**, MD5
verified against UniProt's published `RELEASE.metalink`
([`data/uniref90/VERIFIED.tsv`](data/uniref90/VERIFIED.tsv)). The highest identity any
candidate has to anything in UniRef90 is 0.450.

Expanding the reference 212-fold moved every candidate's nearest-neighbour identity by
**at most 0.014**: the original 592,743-sequence reference already contained each one's
nearest known relative, because it held every UniProtKB member of both target families.
NCBI nr has not been searched.

## Safety

The search was restricted to benign environmental polyester hydrolases by design.
Candidates from genera on a pathogen watchlist are dropped and not published, as are any
with meaningful similarity to a hazard reference set; 28 representatives were dropped on
the watchlist and 0 on hazard similarity. All 28 also failed the novelty ceiling, so the
safety screen cost no candidates — stated because the opposite was claimed in an earlier
draft and was wrong. Criteria in [`CRITERIA_FROZEN.md`](CRITERIA_FROZEN.md) §8.

## The screens, and how far to trust them

| screen | validated how | measured performance |
|---|---|---|
| profile / family assignment (§4) | 278-enzyme control panel + 1,332 decoys + blind spike into the real catalogue | 276/278 recovered, 0/1,332 decoys |
| novelty (§6) | full UniRef90, 125.7M clusters | nearest-neighbour identity for every candidate |
| fold + triad (§7) | experimental reference structures; both frozen and amended checkers ship | 4/11 and 9/23 pass |
| ORF completeness (§8) | per-gene GFF + contig index | stop codon called, off contig edge |
| **chimera (§8)** | **known-chimera positive control** | **58–92% sensitivity over four panel draws (58–67% published), 50–88% specificity — unreliable** |
| pathogen watchlist (§8) | fires on 28 and 42 representatives in the two biomes | active, not inert |

The chimera row is the weak one and is stated as such rather than buried.

## Seed sensitivity

A self-audit of our releases for random numbers reported as data ([agent-science-rng-self-audit](https://github.com/rpinho/agent-science-rng-self-audit)) found one random step in this repo: the shuffle that picks which real Swiss-Prot proteins `scripts/build_chimera_controls.py` fuses into the synthetic chimera panel. The candidates and the decoy panel (1,332 real Swiss-Prot entries) involve no random step. Rebuilding the panel with seeds 101, 202 and 303 gives sensitivity 75/75%, 67/75% and 83/92% (easy/hard) against the published 58/67%, which was the worst of the four draws, and hard-panel specificity 50–62%. The screen is still unreliable; the figures above now give the range (2026-12-12).

## Reproducing this

```bash
bash scripts/download_data.sh          # MGnify catalogue, hashes checked against data/PROVENANCE.tsv
bash scripts/build_controls.sh         # control panels from PAZy + UniProt
bash scripts/run_search.sh             # HMMER profile search, then MMseqs2 clustering
bash scripts/novelty_filter.py --help  # identity ceilings
bash scripts/fold_triad_check.py --help
```

`data/PROVENANCE.tsv` records all 23 reference files with URL, size, sequence count and
SHA-256; every row verifies against the shipped files. Retrieval timestamps are file
mtimes, not logged download times, and the table says so in a `time_source` column.

Absolute paths in logs and in the referee submissions were rewritten to `.` or
`<workdir>` before release, so paths in those files are not what the commands actually
printed.

Two files are deliberately not in this bundle: the project's internal planning notes,
and the soil referee's full submission text, which embeds those notes verbatim. The soil
referee's **report** is included ([`referee/soil_round1.md`](referee/soil_round1.md)), as
is the prompt it was given and the script that assembled the bundle, so what it was asked
and what it concluded are both public; the concatenated input is not.

The decoy panel ships as accession lists (`refs/decoys_accessions.txt`,
`refs/decoys_PRE_AMEND1D_accessions.txt`) rather than FASTA: UniProt bulk sequence is
fetched from UniProt rather than mirrored here. Each list carries the SHA-256 of the
exact FASTA used in the run, so a rebuild can be checked against it. The two lists hold
1,334 and 1,332 accessions, which is the before and after of the control-panel
correction in `CRITERIA_FROZEN.md` Amendment 5.2.

## How this was produced

AI agents did the work — the search, the screens, the structure prediction and the
analysis — under Ricardo Pinho's direction. Every number in this bundle is reproduced by
the bundled scripts and was re-derived by a blind clean-room referee with no access to
the reasoning that produced it. No human has independently verified every output, and
this README does not claim otherwise. The referee's four rounds found real errors,
including a control-panel bookkeeping error that made an earlier specificity figure
wrong three ways; the corrections are recorded as amendments in `CRITERIA_FROZEN.md`
rather than silently applied.

## Credit

- **Ryan Xu** ([@small_LM](https://x.com/small_LM)) — the December 2026 release of
  candidate bacterial species from public metagenomes
  ([ry-xu/mag-research](https://github.com/ry-xu/mag-research)), advised by Jonathan
  Eisen, is why this line of work exists. No overlap: that release is genome FASTAs with
  no protein catalogue, and this searched MGnify's existing protein catalogues and
  assembled nothing. If any candidate here turns out to be in that catalogue, the credit
  is his.
- **PAZy** — Feuerriegel et al., *Nucleic Acids Research* 2026,
  [doi:10.1093/nar/gkag1026](https://doi.org/10.1093/nar/gkag1026). The entire novelty
  claim is measured against PAZy.
- **MGnify** — Richardson et al., *NAR* 2023. All sequence data is theirs, and so is the
  independent annotation that corroborates 10 of 11 family assignments.
- **Pfam/InterPro** PF12740 and PF01083, used at their curated gathering thresholds.
- IsPETase (Yoshida et al. 2016), LCC (Sulaiman et al. 2012; Tournier et al. 2020),
  PHL7 (Sonnendecker et al. 2022), and the authors of GuaPA, APET-32, Sub1, MRCUT1 and
  MhCulp3 — the candidates' nearest known relatives.
- HMMER (Eddy), MMseqs2 (Steinegger & Söding), Foldseek (van Kempen et al.),
  ESMFold/ESM-2 (Lin et al.), DIAMOND (Buchfink et al.).

## If you can test one

The useful next step is expression and a PET or BHET activity assay. The most
interesting single target is **MGYG000520514_00783**: the most novel against UniProt,
archaeal, and the only one of the four that recurs across 8 distinct MAGs rather than
sitting in a single assembly. Sequences are in
[`results/candidates_frozen.faa`](results/candidates_frozen.faa).

## Citing this

Pinho, R. (2026). *Candidate polyester hydrolases in marine sediment and soil
metagenomes.* Zenodo. https://doi.org/10.5281/zenodo.25108261

Cite the **all-versions DOI** [10.5281/zenodo.25108261](https://doi.org/10.5281/zenodo.25108261)
unless you need a specific version. v1 (marine sediment only) is
[10.5281/zenodo.25108262](https://doi.org/10.5281/zenodo.25108262); the v2 DOI, adding
soil, is on the Zenodo record.
Machine-readable metadata in [CITATION.cff](CITATION.cff). Please also cite PAZy and
MGnify, which the novelty claim and the data depend on.

## Licence

CC-BY-4.0, see [LICENSE](LICENSE). Third-party data retains its own terms: MGnify
sequences, PAZy records, UniProt and the PDB are each under their own licences and are
referenced rather than redistributed, except for small control panels and the six
experimental reference structures in `refs/struct/`.
