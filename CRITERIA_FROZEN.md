# CRITERIA_FROZEN.md — PETase/cutinase-like hydrolase search in public metagenome protein data

**Frozen: 2026-12-11, before any search was run and before any candidate sequence was seen.**
Everything in sections 1–9 is fixed. If a threshold has to change, the change is appended to
section 10 (AMENDMENTS) with the reason and the date, and the whole search is re-run from
scratch. Results are never selected after the fact to make a threshold look better.

This is a **candidate-generation** study on public sequence data. It makes no claim that any
candidate is an active enzyme. Activity is a wet-lab question.

---

## 0. Scope and safety (hard constraints, not thresholds)

- **Target:** benign environmental polyester hydrolases only — PETase / cutinase-like
  α/β-hydrolases that act on PET and related polyesters.
- **Excluded by design, never reported:** anything pathogen-adjacent or toxin-adjacent. No
  toxins, no virulence factors, no viral proteins, no antibiotic-resistance determinants, no
  enzymes whose plausible use is harm. See §8.
- A candidate that trips any §8 rule is **dropped and not published**, even if it passes
  every other filter, and even if dropping it weakens the headline number.
- No wet-lab work, no ordering of synthetic genes, nothing that leaves this machine from
  this session.

## 1. The claim we are trying to support or refute

> In public metagenome-derived protein data, there exist N protein sequences that
> (a) match a PETase/cutinase hydrolase profile, (b) are below the novelty identity
> ceiling against UniProt and against all known plastic-active enzymes, (c) have a
> **predicted** PETase-like fold *(Amendment 5.10: "structurally confirmed" as originally written overstated the evidence — every candidate structure here is an ESMFold prediction, and the four headline ones exist only at bf16 with zero recycles. Corrected to "predicted".)*, and (d) retain the complete Ser–Asp–His
> catalytic triad with the nucleophile elbow motif.

N is whatever the frozen pipeline returns, including zero. **Zero is a publishable result**
and will be reported as such.

## 2. Positive controls (the pipeline must recover these or the run is void)

Known PET-active enzymes, taken from the literature and from the PAZy database of
plastic-active enzymes. The exact accession list is written to
`refs/controls.tsv` **before** the search and is not edited afterwards. It must include
at minimum:

| Enzyme | Organism / source | Role in this study |
|---|---|---|
| IsPETase | *Ideonella sakaiensis* 201-F6 | primary control |
| LCC | leaf-branch compost metagenome | primary control (metagenome-derived, like our targets) |
| PHL7 / PES-H1 | Lake Chiemsee / compost metagenome | primary control (metagenome-derived) |
| TfCut2 | *Thermobifida fusca* | control |
| Cut190 | *Saccharomonospora viridis* AHK190 | control |
| FsC | *Fusarium solani* cutinase | control (fungal, distant) |
| all remaining PAZy PET/polyester entries with a retrievable sequence | various | control set |

**Control criterion (pass/fail for the whole run):**
Controls are spiked into the search database under scrambled identifiers, so the pipeline
cannot treat them specially. The run is valid only if **≥ 90% of control sequences are
recovered** by the §4 HMM step at the frozen threshold, and **100% of the primary controls
(IsPETase, LCC, PHL7)** are recovered. Below that, the run is void: report the control
failure and stop (this is a declared stop condition).

**Negative controls:** a set of α/β-hydrolases that are *not* polyester-active — at minimum
a lipase (e.g. *Candida antarctica* CalB), an acetylcholinesterase, and a
haloalkane dehalogenase — must **not** pass the combined §4+§6+§7 filter stack. If they
do, the filter stack is not specific and the run is void.

## 3. Data (public only, recorded with checksums)

- Metagenome-derived protein sequences from public catalogues only: MGnify biome protein
  catalogues and/or the ESM Metagenomic Atlas. Biomes, in priority order: **marine**,
  then **landfill / compost / wastewater**, then soil.
- Every file downloaded is recorded in `data/PROVENANCE.tsv` with URL, retrieval
  timestamp, byte size and SHA-256. Nothing enters the search that is not in that file.
- No private, embargoed or human-subject data. No human-derived metagenomes
  (human gut, skin, oral) — excluded to keep the study away from host-associated
  organisms and clinical material.
- **Prior work is checked before searching, not after:** Ryan Xu's (@small_LM, 2026-12-08)
  released species/protein data is retrieved and recorded in `refs/PRIOR_WORK.md`. Any
  candidate already present in his release, or in any other prior release we find, is
  marked as such and **credited, not claimed**.

## 4. Step 1 — profile search (HMMER)

- Profile: an HMM built with `hmmbuild` from a curated seed alignment of the §2 control
  enzymes (MAFFT, `--maxiterate 1000 --localpair`), **plus** the relevant published Pfam
  cutinase/α-β-hydrolase profiles used alongside it. The seed alignment is saved to
  `refs/` before the search.
- `hmmsearch` thresholds, frozen:
  - full-sequence **E-value ≤ 1e-10**
  - best single-domain **E-value ≤ 1e-8**
  - profile coverage: aligned region ≥ **70%** of profile length
  - sequence length between **200 and 600 aa** (IsPETase mature ≈ 263 aa; outside this
    range is an assembly or ORF-calling artefact more often than an enzyme)
- Hits that fail any of these are discarded. No manual rescue.

## 5. Step 2 — clustering (MMseqs2)

- `mmseqs easy-cluster` at **90% sequence identity, 80% coverage** to collapse near-duplicates;
  one representative per cluster (longest complete sequence) goes forward.
- Cluster size is recorded. A candidate found in only one assembly is flagged
  `single_assembly` and treated as weaker evidence, because it cannot be distinguished
  from an assembly artefact by replication.

## 6. Step 3 — novelty filter (frozen thresholds)

A sequence is **novel** only if all three hold, each measured over an alignment covering
≥ 70% of the shorter sequence:

1. **< 50%** amino-acid identity to any sequence in UniProt/UniRef90;
   *(Amendment 5.5: at the time of the search "UniProt/UniRef90" was not what was
   searched. The reference actually used is `refs/novelty/uniprot_ref.faa` — all of
   Swiss-Prot plus every UniProtKB member of PF12740 and PF01083, 592,743 sequences,
   hashed in PROVENANCE.tsv.* ***Closed by Amendment 6:*** *the real UniRef90 search
   has now been run, and all 11 survivors pass this criterion against it. §6.1 is
   satisfied as literally written.)*
2. **< 40%** amino-acid identity to every known plastic-active enzyme (PAZy + §2 controls);
3. no **≥ 95%** identity hit to any sequence in the PDB (i.e. not an already-solved protein).

Identity is computed by MMseqs2 search (`-s 7.5`, `--max-seqs 1000`) against the stated
databases; the exact database versions go in `data/PROVENANCE.tsv`.

## 7. Step 4 — fold and catalytic machinery

1. **Fold:** Foldseek against the PDB. The candidate must reach **TM-score ≥ 0.6** to at
   least one experimentally determined PETase/cutinase structure. The list of reference
   PDB entries is written to `refs/fold_references.tsv` before the search. Structures for
   candidates come from the ESM Atlas where available, otherwise are predicted locally;
   the source of every structure is recorded, and predicted structures must have
   **pLDDT ≥ 70** over the catalytic region or the candidate is dropped.
2. **Catalytic triad:** in a structural superposition onto IsPETase, the candidate must
   have
   - a **Ser** within 3 Å of the IsPETase S160 position, inside a **G-x-S-x-G** nucleophile
     elbow motif,
   - an **Asp** within 4 Å of the D206 position,
   - a **His** within 4 Å of the H237 position,
   - and the three side chains in a hydrogen-bonding arrangement
     (Ser-OG–His-NE2 ≤ 4.0 Å, His-ND1–Asp-OD ≤ 4.0 Å).
   All four conditions. A missing or substituted triad residue drops the candidate.

## 8. Step 5 — safety screen and artefact screen (either one drops a candidate)

**Safety (hard stop, as in §0).** A candidate is dropped, and never appears in any public
output, if any of:
- its source contig, MAG or assembly is assigned to a genus on a human/animal/plant
  pathogen watchlist, or to any select agent;
- it has a significant match (E ≤ 1e-5) to a toxin, virulence-factor or
  antibiotic-resistance family;
- it is encoded on a contig carrying a recognisable virulence or toxin cassette;
- it is of viral origin;
- in the judgement of this session it is pathogen- or toxin-adjacent for any reason not
  on this list. Doubt resolves to dropping it.

**Artefact screen.** A candidate is dropped if any of:
- the ORF is incomplete at either end in a way that truncates the triad;
- low-complexity or repeat content > 30% of the sequence;
- evidence of a frameshift or of a chimeric join inside the aligned region;
- ≥ 99% identity to a common laboratory-strain or reagent-contaminant protein
  (*E. coli* K-12, *Homo sapiens*, Phi-X, common vector products);
- the host assembly fails basic quality metadata checks where metadata exists.

## 9. Reporting rules (frozen)

- The **controls statement comes first** in every public output:
  "Controls first: all N known PETases recovered ...". If controls failed, that is the
  headline instead.
- Every candidate is reported with: sequence, source accession and biome, best UniProt
  identity, best PAZy identity, Foldseek TM-score and reference, triad residue positions,
  structure source and pLDDT, cluster size, and every flag it carries.
- The word is **candidate**, always. No claim of measured activity, efficiency or
  application. No claim that any candidate degrades PET.
- Prior work — Ryan Xu's release, PAZy, the IsPETase/LCC/PHL7 literature, MGnify and
  ESM Atlas — is credited by name in the output.
- Blind referee: a clean-room `claude -p` instance with no knowledge of this session
  reviews the result. REVISE twice on the same core claim is a declared stop condition.
- Nothing is published from this session. The orchestrator handles release.

## 10. AMENDMENTS

### Amendment 1 — 2026-12-11, before any metagenome data was searched

**Status when amended:** the control and decoy panels had been assembled and the profiles
validated against them. **No metagenome sequence had been searched, and no candidate had
been seen.** The MGnify downloads were still in progress. So nothing here could have been
tuned to favour a result; the dry run on controls and decoys is what exposed the faults.

Four faults were found in §2/§4 as frozen. Each is recorded with what it was, how it showed
up, and what replaced it.

**(a) The coverage denominator in §4 was impossible to satisfy.**
§4 required the aligned region to cover ≥ 70% of the *profile* length. The custom profile
built from the control alignment is 384 match states long, because a MAFFT alignment of
divergent PET-active enzymes carries long insertions. Real PETases are 250–300 aa. A
genuine 262-aa PET hydrolase can therefore cover at most ~68% of that profile — the
threshold was unreachable by construction, not by biology. It rejected well-known true
positives: PET2, HG-2/HG-4, GlacPETase, Est11_32, HaloPETase6, SM0281.
**Replaced by:** coverage measured against the **target sequence** — the profile match must
cover ≥ 70% of the candidate's own length. This is the standard domain-annotation criterion
and it is what the study actually cares about (the protein is a PETase-fold hydrolase, not
a fragment of something else).

**(b) The 200 aa lower length bound excluded real enzymes.**
It rejected HiC (194 aa) and PHL-5 (186 aa), both bona fide PAZy entries; mature
polyester-hydrolase domains can fall below 200 aa after signal-peptide removal.
**Replaced by:** length between **150 and 600 aa**. The upper bound is unchanged.

**(c) The custom profile was too loose, and one negative control was wrong.**
The profile built from all control sequences hit *Moesziomyces antarcticus* lipase B
(CalB, P41365) at E = 5.3e-22 — about a hundred orders of magnitude weaker than the true
positives (~1e-120), but still inside the frozen E-value cut. Separately, and worse,
**P41365 was in the positive control set and the negative control set at the same time**:
PAZy lists CalB as active on PET, PC and PUR (entry 42, `verified: true`), so choosing it
as a "not polyester-active" negative control was a factual error on our part. An earlier
version of this record mis-labelled P41365 as "PET46"; that was a bug in the first PAZy
scraper (a regex window picked up the neighbouring record's name) and is fixed — PET46 is
A0A497NK85, the archaeal feruloyl esterase of Perez-Garcia et al. 2023.
**Replaced by:** the primary search uses the two **curated Pfam profiles, PF12740
(PET hydrolase-like) and PF01083 (Cutinase)**, each at its own curated gathering threshold.
The in-house profile is kept only as a supplementary sensitivity profile, and a hit to it
alone counts only at **E ≤ 1e-25**, which excludes the CalB-level noise. Negative controls
are now triad hydrolases of other folds, each checked to be **absent from PAZy entirely**
(any plastic): haloalkane dehalogenase P22643, human acetylcholinesterase P22303,
chymotrypsinogen A P00766, pancreatic elastase P00772, and a non-hydrolase, Q9HYG7.
The 1,334-sequence decoy panel also had every PAZy-listed sequence and accession removed.
***Superseded by Amendment 5.2: that removal was incomplete. Two PAZy-listed PET-active
enzymes, P0DX29 and Q9L2J6, were still in the decoy file and passed §4. The panel is
1,332 after they were moved to the positive panel, where Amendment 1(d) placed them.***

**(d) The control set was not the right set, and §2's 90% bar was measuring the wrong thing.**
§2 asked for "all PAZy PET/polyester entries with a retrievable sequence". Retrieved in
full, that is **314 enzymes** (all 314 sequence-MD5-verified against PAZy's own checksums).
But **38 of the 314 are not PETase/cutinase-fold proteins at all** — they are lipases
(LipSh1–3, 755–766 aa), carboxylesterases (EstB, BsEstB), archaeal feruloyl esterases
(PET46), and others. They have reported PET activity, but a *fold-based* search for the
PETase fold cannot and should not recover them. Requiring 90% recovery over a set that is
12% other-fold enzymes measures the control set's composition, not the pipeline.
**Replaced by:** the study's target family is stated explicitly as the **PETase/cutinase
fold, Pfam PF12740 and PF01083**. The positive control set is the **276** PAZy PET-active
enzymes that belong to those families at the curated gathering threshold
***(superseded by Amendment 5.2: 278, once Amendment 1(d)'s move of P0DX29 and Q9L2J6 was
actually applied to the files)***. The **38
out-of-scope enzymes are listed by name, accession and reason** in
`refs/controls_out_of_scope.tsv` and published with the result — they are declared outside
the search's reach, not quietly dropped. The ≥ 90% recovery bar and the 100%-of-primary-
controls bar now apply to the 276-member in-scope set.

Two sequences first put in the decoy panel, **P0DX29 (AmCut, *Amycolatopsis mediterranei*
cutinase)** and **Q9L2J6 (BHETase, *Streptomyces coelicolor*)**, turned out to be genuine
PET-pathway enzymes that PAZy's PET list does not carry an accession for. They were moved
to the positives. They were never counted as false positives.

**Nothing else in §§0–9 changes.** In particular the novelty ceilings (§6), the fold and
catalytic-triad requirements (§7), the safety and artefact screens (§8) and the reporting
rules (§9) are as first frozen. The amended stack is **stricter** on specificity than the
original: decoy false positives went from 2/1335 to 0/1334 while true-positive recovery
rose. ***Superseded by Amendment 5.2: "0/1334" was never a true state. Two real PET-active enzymes (P0DX29, Q9L2J6) were still in the decoy file, so the actual post-amendment figure was 2/1334. Zero is reached only after moving those two to the positive panel, where Amendment 1(d) said they belonged: 0/1,332.***

Re-validation figures for the amended stack are in `results/VALIDATION.md`, written before
the first metagenome search.

### Amendment 2 — 2026-12-11, also before any metagenome data was searched

**Fault: the E-value thresholds were not database-size independent, so the validated
thresholds would not have meant the same thing on the real search.**
A HMMER E-value scales with the size of the search space. The thresholds in §4 were
validated against a 1,557-sequence panel; run unchanged against a ~20-million-sequence
protein catalogue, the same alignment gets an E-value about four orders of magnitude
larger. Published thresholds that silently depend on how big the database happened to be
are not reproducible, and a borderline candidate could pass or fail on database size alone.

**Replaced by, in two parts:**

1. **Every `hmmsearch` run in this study — validation and real search alike — is run with
   `-Z 1000000 --domZ 1000000`**, fixing the reported search space at 10⁶ sequences. The
   E-value guards (full ≤ 1e-10, domain ≤ 1e-8) are kept, and now mean the same thing in
   every run and for anyone reproducing it.
2. **The supplementary in-house profile's threshold becomes a bit score, not an E-value:
   `PAZy_PETfold` bit score ≥ 125.0**, replacing the "E ≤ 1e-25" of Amendment 1(c). Bit
   scores do not depend on database size at all. The two Pfam profiles keep their curated
   gathering thresholds, which were already bit scores.

**How 125 was chosen — on controls and decoys only, with no metagenome data in hand.**
Scanning the floor from 25 to 200 bits, control recovery and false positives are flat at
**99.3% and zero** from 25 through 125 bits, then recovery starts to fall (98.6% at 150,
98.2% at 175). 125 is the top of that plateau: the strictest value that costs nothing in
control recovery. For margin, the best-scoring sequence in the decoy panel (described here as 1,274-member; it held 1,334, and is 1,332 after Amendment 5.2)
reaches **33 bits**, so the floor sits roughly four times above it, and the weakest
genuine control retained by the overall stack is caught by a curated Pfam profile rather
than by this one. The choice is insensitive over a 5-fold range of the threshold, which is
the point: no result of this study turns on where in that plateau the line is drawn.

Control and decoy figures are unchanged by this amendment: **274/276 in-scope controls
(99.3%), 3/3 primary controls, 0/5 negative controls, 0/1274 decoys.**
***Superseded by Amendment 5.2: the decoy figure here is wrong in both parts. The panel held 1,334 sequences, not 1,274, and two of them passed §4. The corrected figures are 276/278 in-scope controls (99.3%), 0/5 negative controls and 0/1,332 decoys; see `results/panel_counts.tsv`.***

### Amendment 3 — 2026-12-11, also before any metagenome data was searched

**Fault: the §8 hazard-similarity test, taken literally, would have condemned the target
family itself.**
§8 drops a candidate on "a significant match (E ≤ 1e-5) to a toxin, virulence-factor or
antibiotic-resistance family". Implemented against UniProt's own annotations (keywords
KW-0800 Toxin, KW-0843 Virulence, KW-0046 Antibiotic resistance, 391,134 sequences), that
rule flagged **70 of our own 276 known PET-active control enzymes**, 57 of them on the
toxin keyword alone.

The reason is biology, not a bug: **cutinases of plant-pathogenic fungi are themselves
classed as virulence factors.** *Fusarium solani* cutinase, our own control P00590, is in
UniProt's virulence set — the screen matched it to itself. The hazard reference contained
904 members of the target family. More generally, at E ≤ 1e-5 against 391k sequences, any
widespread enzyme family will show remote homology to something in some pathogen, so an
absolute similarity cut of that kind carries almost no information about hazard.

Had this gone unnoticed, the pipeline would have dropped most true positives as
"toxin-adjacent" and the run would have looked like a control failure for entirely the
wrong reason.

**Replaced by, in three parts:**

1. **The hazard reference excludes the target family.** Any sequence in it that is itself
   a PF12740/PF01083 member above the curated gathering threshold is removed (904
   sequences), as is any PAZy-listed sequence. Reference used:
   `refs/safety/hazard_ref_filtered.faa`, 390,230 sequences. A candidate is never flagged
   merely for being a cutinase.
2. **The test becomes relative as well as absolute.** A candidate is dropped if *either*
   - its best hazard-reference bit score **exceeds** its best bit score against the benign
     target-family reference (`refs/safety/family_ref.faa`, 17,233 sequences: all UniProt
     PF12740 and PF01083 members plus all 482 PAZy entries) — i.e. it looks more like a
     hazard protein than like a polyester hydrolase; *or*
   - it reaches **≥ 40% identity over ≥ 70% coverage of the shorter sequence** to a
     hazard-reference protein — i.e. it is a close relative of a known toxin, virulence
     factor or resistance determinant, whatever else it resembles.
3. **Everything else in §8 is unchanged and still absolute.** The 97-genus pathogen
   watchlist on the source MAG's taxonomy, viral origin, the artefact screen, and the
   catch-all — "in the judgement of this session it is pathogen- or toxin-adjacent for any
   reason not on this list; doubt resolves to dropping it" — all stand as frozen. The
   watchlist test is independent of sequence similarity and is untouched by this amendment.

**Validation of the replacement, on controls only:** each of the two new tests flags
**0 of 276** in-scope control enzymes, and they are applied together (either one drops a
candidate), so the screen is strictly more conservative than a single test while no longer
rejecting the family it is supposed to let through.

This amendment makes one part of the safety screen *less* likely to fire on a
benign polyester hydrolase. That is its whole point, and it is the one amendment here
that could be argued to weaken a filter, so it is stated plainly rather than buried: the
parts of §8 that protect against actual hazard — taxonomy, viral origin, close homology to
real toxins, and the judgement catch-all — are all still in force, and the relative test
adds a check the original rule did not have.

### Amendment 4 — 2026-12-11, **after candidate structures had been seen**

**This is the only amendment made after looking at candidate data, and it increases the
number of candidates that can pass. Both facts are stated up front because they are
exactly what should make a reader suspicious. The evidence for it does not depend on the
candidates, and the frozen-exact result is reported alongside the amended one so nothing
rests on accepting this change.**

**Fault: §7.1 and §7.2 as frozen contradict each other.**
§7.1 accepts a structural match to "at least one reference PETase/**cutinase** structure",
and `refs/fold_references.tsv` duly includes the *Fusarium solani* cutinase entries
(1AGY, 1CEX, 1CUA…). But §7.2 tests the triad *only* by superposition onto IsPETase
(6EQE chain A) at **S160 / D206 / H237**. Fungal-type cutinases (Pfam PF01083) are ~200 aa
and carry their triad at different positions — in 1CEX, **S120 / D175 / H188**, with the
nucleophile elbow G-Y-S-Q-G. Aligned to IsPETase, the Asp and His positions do not
correspond, so the test finds a serine and then nothing.

**The fault is demonstrated on a control, not on candidates.** Run the frozen §7 on
**FsC (P00590), one of our own named control enzymes, using its experimentally determined
crystal structure 1CEX** — no prediction involved:

> `FsC_1CEX: TM=1.0 (1agy) triad=SER120//  motif=GYSQG  -> §7 fail`

A known PET-active enzyme with a solved structure, matching its own family at TM = 1.0,
fails the frozen triad test. That is a defect in the criterion.

**Replaced by:** §7.2 is tested against **the reference the candidate structurally
resembles most**, at that reference's own catalytic positions. Two references, one per
fold sub-family, both verified against their deposited coordinates:

| reference | family | Ser | Asp | His | elbow |
|---|---|---|---|---|---|
| IsPETase, 6EQE chain A | PF12740, PET hydrolase-like | 160 | 206 | 237 | GWSMG |
| *F. solani* cutinase, 1CEX chain A | PF01083, Cutinase | 120 | 175 | 188 | GYSQG |

All four triad conditions, the G-x-S-x-G elbow requirement, the distance tolerances
(3 Å / 4 Å / 4 Å), the hydrogen-bond geometry (≤ 4.0 Å) and the pLDDT floor are
**unchanged** — only the reference frame they are measured in is now matched to the
candidate's family. The chosen reference and its TM-score are recorded for every candidate.

**Validation, on controls only:**

| control | reference chosen | triad found | elbow | H-bonds (Å) | §7 |
|---|---|---|---|---|---|
| IsPETase (predicted) | IsPETase_6EQE | SER160/ASP206/HIS237 | GWSMG | 2.98 / 2.44 | pass |
| LCC (predicted) | IsPETase_6EQE | SER165/ASP210/HIS242 | GHSMG | 2.97 / 2.45 | pass |
| **FsC (experimental 1CEX)** | FsC_cutinase_1CEX | **SER120/ASP175/HIS188** | GYSQG | 2.71 / 2.84 | **pass (was fail)** |
| chymotrypsinogen A (negative) | — | — | — | — | **still fails** |

Every recovered triad matches the published catalytic residues for that enzyme. No
negative control is let through.

**What was seen before this amendment, stated plainly.** Four candidate structures had
been folded and run through the frozen §7. All four passed §7.1 (TM 0.60–0.65 to
*Fusarium* cutinase structures) and all four failed §7.2, each showing a serine in a
G-Y-S-Q-G elbow with no Asp or His assigned. That pattern is what prompted the check on
FsC that exposed the defect. So the amendment was **not** derived from the candidates'
numbers, but it was **prompted by having looked at them**, and it was already clear that
it would move those four from fail to pass. A reader who thinks that disqualifies it
should read the frozen-exact result, which is reported in full.

**Both results are reported.** `results/RESULT.md` gives
(a) the count under the criteria **exactly as frozen before Amendment 4**, which is the
headline, and (b) the count under the family-matched test, clearly labelled as resting on
an amendment made after candidate structures were seen. The blind referee is given this
section and is asked specifically to judge it.

---

### Amendment 5 — corrections and completions after blind referee round 1

Made **after** the candidates were known, in response to `referee/round1.md`
(verdict REVISE). Every item below either corrects a bookkeeping error, completes
something §2/§3/§6/§8 promised and did not do, or restates a criterion to name what
was actually run. **None of them loosens a threshold**, and the one that could have
tightened one is reported both ways. The referee's own numbering is given so the two
documents can be read side by side.

**5.1 `refs/controls.tsv` was stale and mislabelled (referee finding 1).**
The file was written from the first PAZy scraper, the one that used regex windows and
mis-assigned names across entry boundaries — the same bug Amendment 1(c) documents. It
was never regenerated after the brace-matching parser replaced that scraper, so it still
listed `P41365 = PET46` (P41365 is CalB; PET46 is A0A497NK85) and 11 accessions appeared
in both the in-scope and out-of-scope sets. It also held only 124 rows, from the old
123-accession scrape, not the 314-entry verified parse.
*What depended on it: nothing in the pipeline.* No script reads `controls.tsv`; the
search used `refs/controls_positive.faa`, and none of the 38 out-of-scope accessions is
in that file. But §2 presents `controls.tsv` as the authoritative pre-search control
record, and it went to the referee as such, which is indefensible.
*Fix:* `scripts/regen_controls_tsv.py` rebuilds it from the verified parse with a correct
name↔accession↔organism join: 276 in-scope + 38 out-of-scope, **0 accessions in both, 0
duplicate accessions, 0 duplicate sequences, 0 PAZy accession collisions**. The original
is kept as `refs/controls_STALE_regex_scrape.tsv`.

**5.2 Amendment 1(d) was never applied to the panel files, and the decoy specificity
figure was wrong (found while fixing 5.1; the referee did not catch this one).**
Amendment 1(d), written before the metagenome search, states that P0DX29 (AmCut) and
Q9L2J6 (BHETase) were "moved from decoys to positives as genuine PET-pathway enzymes".
The files were never changed. Both were still in `refs/decoys.faa` and neither was in
`refs/controls_positive.faa`.
Consequence: the reported decoy result, "0 of 1,274", was wrong three ways. The file held
**1,334** sequences, not 1,274; **two** of them passed §4; and those two were the two real
PET-active enzymes the amendment says are not decoys. Both are PF12740 members at the
curated gathering threshold (405.0 and 400.3 bits), so they are in scope by §2's own
definition.
*Fix:* `scripts/fix_control_panels.py` does what the amendment said and re-derives the
counts rather than copying them forward. Corrected panel, written to
`results/panel_counts.tsv`:

| panel | n | pass §4 |
|---|---|---|
| in-scope positives | **278** | **276 (99.3%)** |
| negative controls | 5 | 0 |
| decoys | **1,332** | **0** |

*What was deliberately not done:* `refs/pazy_petfold.hmm` was built from the 276-sequence
positive file before the search. It has **not** been rebuilt from 278. Rebuilding the
search instrument after seeing the results would be a far worse change than the
bookkeeping error it would tidy. The profile is therefore the one that was actually run,
built from 276, while the positive panel is 278; the two added enzymes are recovered by
it anyway, at 471.3 and 479.8 bits. The spiked-in control test was run with the panel as
it then stood (276 + 5) and has not been re-run with 278; that is stated in VALIDATION.md
rather than papered over.

**5.3 Amendment 1(a) cited the wrong examples and overstated its own effect
(referee finding 1, second half).**
Amendment 1(a) justified measuring coverage against the target sequence rather than the
profile by naming eight enzymes the original rule rejected. **Four of them — HG-2, HG-4,
Est11_32, SM0281 — are out-of-scope non-members of PF12740/PF01083**, excluded for a
different and correct reason, so they never supported the change. It also called the
original rule "unreachable by construction", which is false: coverage was reachable
through the 173-state Cutinase profile.
*Measured effect on the in-scope set:* the original profile-length denominator rejects
**5 of 276** positives; the target-length denominator rejects **2**. The change rescues
**three enzymes**, not a family. The denominator change is still the right measure for
multi-domain proteins and is kept, but its justification as written was inflated and is
corrected here.

**5.4 `data/PROVENANCE.tsv` held only the catalogue (referee finding 2).**
§6 says the exact database versions go in that file and §3 says nothing enters the search
that is not in it. The novelty references, the hazard references and the Pfam HMMs all
entered the search and none was recorded.
*Fix:* `scripts/record_provenance.py` records all 23 reference files with source URL,
size, sequence count and SHA-256. Retrieval time was not logged at download for these, so
the `retrieved_utc` column carries the file mtime and a `time_source` column says `mtime`
rather than `logged`. That is weaker evidence and is labelled as such.

**5.5 §6.1 said "UniProt/UniRef90" and that is not what was searched
(referee finding 3).**
§6.1 as frozen reads "< 50% amino-acid identity to any sequence in UniProt/UniRef90".
The search used `refs/novelty/uniprot_ref.faa`: UniProtKB/Swiss-Prot in full (576,073
sequences) plus every UniProtKB member, reviewed and unreviewed, of PF12740 (4,281) and
PF01083 (12,471) — **592,743 sequences**, now recorded in PROVENANCE.tsv with its hash.
That is not UniRef90 and not all of UniProtKB.
*Restated:* §6.1 is measured against that named reference set. The claim it supports is
"below 50% identity to every reviewed UniProt protein and to every UniProtKB member of
the two target families", which is narrower than the frozen wording promised. The
UniRef90 language is withdrawn rather than claimed.
*Not done at the time, and then named the single most valuable outstanding check:* a
search against full UniRef90 or NCBI nr. It was not done in the first pass because the
local route needs a ~33 GB download that would not finish in that window, and the remote
route would mean sending candidate sequences to an external service, which this session
is not permitted to do. ***Now done — see Amendment 6.*** The download was approved and
run locally; no candidate sequence left the machine.

**5.6 Two §8 artefact criteria were frozen and never implemented
(referee finding 4).**
§8 lists "the ORF is incomplete at either end in a way that truncates the triad" and
"evidence of a frameshift or of a chimeric join inside the aligned region".
`safety_artefact_screen.py` implemented neither, and RESULT.md conceded the gap in prose
instead of screening for it.
*Fix:* `scripts/orf_chimera_screen.py` implements all three tests, using MGnify's own
per-genome Prodigal/Prokka GFF and the genome's `.fna.fai`:
  - **ORF completeness** — initiator Met present, and the CDS spans 3×(aa+1) bases so a
    stop codon is called. All 11 survivors start with Met; the stop codon is confirmed
    for the 8 whose source MAG is a species representative, including **all four**
    headline candidates. For 3 (MGYG000518884_01500, MGYG000521002_00745,
    MGYG000528677_02443) MGnify publishes no per-genome GFF at that path, so the stop
    could not be confirmed and is recorded `unknown`, not `pass`.
  - **Triad truncation** — no triad residue within 10 residues of either terminus.
    Margins are 18–76 residues; none is truncated.
  - **Chimera / frameshift** — the protein is split at its midpoint and each half searched
    against both the UniProt reference and the benign target-family reference. A first
    version of this test asked whether the halves' single best UniProt hits were the same
    accession and flagged 5 of 11. **That test was wrong** and its own output showed why:
    for all 11 the full-length bit score was about the sum of the halves' scores and all
    three identities sat near 30%, which is one contiguous domain matching many
    near-equivalent remote homologues, not a chimeric join. The implemented test is
    family consistency plus score additivity, which is what a chimera would actually
    break. It flags **none** of the 11.
*Result:* 9 of 11 pass; the 2 that fail (`half_unaligned`) already fail §7, so **no
candidate is gained or lost**.
*One judgement call, declared:* the first version also flagged any CDS within 100 bp of a
contig end, which flagged MGYG000520514_00783 — the best candidate — and
MGYG000528915_01875. Both turned out to be **complete genes** that merely sit near a
contig end: MGYG000520514_00783 begins 16,219 bp inside its contig and its stop codon is
called 37 bp before the end. Proximity of a finished gene to a contig end does not mean
that gene is truncated, and §8 froze incompleteness, not proximity. So contig-edge
proximity is measured and written out for every candidate but does not drop anything.
Because this decision spares the best candidate, it is not left to the reader's trust:
`all_filters_pass_strict` applies the stricter reading, and RESULT.md reports the count
both ways — **4 candidates as frozen, 3 under the stricter contig-edge reading** (8 and 7
respectively under the Amendment 4 §7 test).

**5.7 The pathogen watchlist was matched by exact string (referee finding 6).**
GTDB splits a non-monophyletic genus into `Genus`, `Genus_A`, `Genus_B`, so a watchlisted
pathogen genus passed under its suffixed name. This catalogue contains `Pseudomonas_E`,
which the original test did not flag. No reported candidate is in a suffixed pathogen
genus, so nothing was mis-released, but the "97-genus watchlist" was weaker than stated.
*Fix:* the GTDB suffix (`_` plus one or two capitals) is stripped before matching, and
the drop reason records both names.

**5.8 Reporting corrections (referee findings 5, 7, 8, 9).**
  - The 99.3% recovery figure is **recall of known family members by a family-based
    profile**, which is close to circular, since the in-scope set is defined by
    membership in the same two profiles. It is relabelled as such, and the decoy
    (0/1,332) and negative-control (0/5) results carry the specificity claim.
  - RESULT.md said dropping the 28 safety-flagged representatives "does weaken" the
    headline. That was wrong and flattered the screen: **all 28 also fail §6 novelty**
    (best-UniProt identity 0.527–0.980), so **safety cost zero candidates here**. The
    drop remains mandatory and would cost candidates in a biome where a family member
    sits in a watchlisted genus.
  - The uniform-settings re-fold is **not** independent confirmation for the four
    headline candidates: they are the longest sequences and were folded with the same
    bf16/0-recycle settings in both runs, so the two runs are the same computation. Said
    plainly in §7.1 and in the table caption.
  - The sub-1e-5 hazard hit on MGYG000529039_00345 is **A0A6A5RVT7, an α/β-hydrolase of
    *Didymella exigua*** carrying UniProt's Virulence keyword — a plant-pathogenic
    fungus, which is exactly the Amendment 3 case: fungal cutinases of plant pathogens
    are virulence factors. The candidate matches its own benign family at 171.0 bits
    versus 55.0 to this sequence, at 28.6% identity, so both Amendment 3 tests fail by a
    wide margin. Recorded in the candidate's row.

**5.9 Independent annotation, and a framing correction nobody asked for.**
The MGnify GFFs fetched for 5.6 carry MGnify's own independent annotation of these
proteins, which cuts two ways and both are reported:
  - *Corroboration:* MGnify's pipeline independently assigns PF12740 or PF01083 to 10 of
    the 11 survivors, agreeing with our §4 family assignment.
  - *Against the novelty framing:* **MGYG000527508_02123 is already annotated in MGnify
    as "Poly(ethylene terephthalate) hydrolase", EC 3.1.1.101, similar to UniProtKB
    A0A0K8P6T7 (IsPETase).** One of the four headline candidates is therefore not
    undescribed at all; it is a protein a public database already calls a PETase. The
    other three headline candidates are annotated only "hypothetical protein" despite
    carrying PF12740. Any wording suggesting these enzymes were unknown or hidden is
    withdrawn: these sequences sit in a public catalogue, and what this study adds is a
    family-confirmed, novelty-quantified, fold- and triad-verified, safety-screened
    shortlist — not their existence.

---

### Amendment 5.10 — corrections after blind referee round 2

Round 2 returned REVISE with five findings and stated that fixing the first three makes
it an ACCEPT. It confirmed that all nine round-1 findings are genuinely fixed rather than
re-worded, that the method is sound, and that the decision not to rebuild the in-house
profile from 278 sequences is right. The five:

**5.10.1 "Four different studies and different oceans" was false (round 2, finding 1).**
RESULT.md §4 argued the independence of the four headline candidates — three of which are
single-MAG — by saying they came from four different studies and different oceans. The
table two paragraphs above it says otherwise: **MGYG000529039_00345 and
MGYG000529071_00998 are both from study ERP166174**, and both have country "not
provided". So it is **three studies, not four**, and "different oceans" is unsupported for
two of the four. This was the claim doing the most work to argue these are not assembly
artefacts, which makes it the worst place to have overstated. Corrected in RESULT.md §4.

**5.10.2 "1,274 appeared in no file" was itself false (round 2, finding 2).**
VALIDATION.md said the superseded decoy figure appeared in no file. It appears twice in
this document: in Amendment 2's closing figures ("0/1274 decoys") and in Amendment 2's
bit-score margin paragraph ("the 1,274-member decoy panel"). Corrected to say where it was
reported and that 5.2 supersedes it.

**5.10.3 Stale decoy figures left asserted in place (round 2, finding 3).**
Amendment 1(c) states "decoy false positives went from 2/1335 to **0/1334**" and
Amendment 2 states "**0/1274** decoys". Per 5.2 the panel held 1,334 and two of them
passed §4, so **0/1334 was never a true state**: the post-amendment figure was 2/1334, and
zero is reached only after moving those two enzymes to the positive panel (0/1,332). The
frozen document was therefore asserting a false zero-false-positive rate on its face, with
the correction 300 lines away. Both figures now carry an inline ***Superseded by Amendment
5.2*** marker at the point of claim.

**5.10.4 The controls-first headline conflated two different measurements
(round 2, finding 4).**
RESULT.md §1 attached the corrected panel figure (276/278) to the spiked-catalogue run,
which actually measured **274/276** — it predates the two-enzyme fix, as §2b already said.
Both round to 99.3%, but the sentence stated it wrong. The headline now gives each figure
to the run that produced it.

**5.10.5 §1's claim said "structurally confirmed" (round 2, finding 5).**
Every candidate structure here is an ESMFold prediction, and the four headline ones exist
only at bf16 with zero recycles. "Confirmed" is stronger than one prediction warrants.
§1 now reads "predicted PETase-like fold". The operative text in RESULT.md was already
correct; this was the frozen claim statement alone.

No threshold, filter, control panel or candidate pass/fail status changes in 5.10. The
counts remain 4 as frozen and 3 under the stricter contig-edge reading (8 and 7 under the
Amendment 4 §7 test).

**5.10.6 Residual stale figures after round 3.**
Round 3 confirmed all five of 5.10's fixes present and correct, and the headline numbers
consistent across `panel_counts.tsv`, VALIDATION.md, RESULT.md and Amendment 5.2. It then
swept for leftover figures of the same class and found one; sweeping the whole repository
for that class found **four**, all now fixed:
  - VALIDATION.md §3 said "nothing in **1,279** negative and decoy sequences passes".
    1,279 is 1,274 + 5, carried over from the superseded decoy count. The post-amendment
    panel is **1,337** (1,332 decoys + 5 negatives). Corrected. *(Round 3, finding 1.)*
  - Amendment 1 said "The 1,334-sequence decoy panel also had every PAZy-listed sequence
    and accession removed". That removal was **incomplete** — P0DX29 and Q9L2J6 are
    PAZy-listed and were still there. Inline supersede marker added.
  - Amendment 1(d) said "the positive control set is the **276** PAZy PET-active
    enzymes". Inline supersede marker added (278).
  - VALIDATION.md §2b said "All 276 in-scope positive controls" of the spiked run without
    restating that this is the panel as it then stood. Qualified in place.

**5.10.7 PROVENANCE.tsv recorded the pre-5.2 panel files (round 4, finding 1). Final round.**
`data/PROVENANCE.tsv` was generated *before* `scripts/fix_control_panels.py` rewrote the
two panel files, so its `bytes`, `n_sequences`, `sha256` and role text for
`refs/controls_positive.faa` (276) and `refs/decoys.faa` (1,334, role "1,274") described
files that are no longer the shipped ones. Anyone verifying the panels — the mechanism §3
names, and the one round-1 finding 2 was closed on — would have got a checksum mismatch on
exactly the two files Amendment 5.2 is about. It also falsified 5.10.6's claim of a
repository-wide sweep, which had skipped the audit anchor itself.
*Fixed:* the two hardcoded role strings in `record_provenance.py` corrected to 278 and
1,332 so a re-run cannot regenerate the stale text, the comment in
`regen_controls_tsv.py` likewise, and the file regenerated. **All 23 reference rows now
verify byte-for-byte and SHA-256 against the shipped files.** A separate bug found while
doing it: re-running the script was not idempotent — it re-ingested its own reference rows
as catalogue rows, giving 47 rows and "24 catalogues". Fixed; the script is now idempotent
(24 rows, 1 catalogue, 23 references, stable across runs).

### Referee process: stopping at four rounds

Four blind clean-room rounds were run. Round 1 returned REVISE with 9 findings, round 2
with 5, round 3 with 1, round 4 with 1 — each round's findings new and narrower than the
last, and **the central claim was affirmed as sound in every round**. Per the lane rule
that blind referee rounds converge and at most three are warranted, round 4 is the last:
its finding was cheap and is fixed above, and no further round is run. Nothing outstanding
is a FATAL point — the core claim is not wrong, not already known in the form claimed, not
an artefact, and reproduces from the scripts here. What remains is carried as stated
limitations in RESULT.md §8, chief among them that **no search against full UniRef90 or
NCBI nr has been done** (Amendment 5.5).

---

## Amendment 6 — the real UniRef90 search (2026-12-11, after the referee rounds)

Ricardo approved the download. This closes §6.1 as literally written and closes
Amendment 5.5. **It changes no criterion**: §6.1's threshold, coverage rule and
identity definition are applied exactly as frozen. Only the reference set is now the
one §6.1 named in the first place.

**6.1 What was searched.** UniRef90 release **2026_04** (04-Nov-2026),
**125,724,408 clusters**, 46,791,580,351 residues. Downloaded from
`ftp.uniprot.org`, size **32,692,271,968 bytes**, MD5 **9410e1bb6269000a1b1c332854c75322**
matching UniProt's own published `RELEASE.metalink`, sha256
`6051bf0f821f1680fe6a1173b5f0cb92cd9bc83b5246f5285d3f95e10ba7f8b8`
(`data/raw/uniref90/VERIFIED.tsv`). `scripts/search_uniref90.sh` refuses to run without
that verification file. Searched locally; **no candidate sequence left the machine.**

**6.2 Tool change, stated rather than hidden.** §6 measured identity with MMseqs2
(`-s 7.5`). An MMseqs2 database of 125.7M clusters is not practical on this machine, so
this search used DIAMOND `--ultra-sensitive`. To make the two scales comparable instead
of asserting they are, DIAMOND was **also** run with identical settings against the
original 592,743-sequence reference. On the same sequences, DIAMOND's identities differ
from MMseqs2's by **−0.030 to +0.078** and are mostly *higher*, i.e. the tool swap is
conservative for a novelty claim rather than flattering. Both tables ship
(`results/uniref90_novelty.tsv`, `results/uniprot_ref_diamond_novelty.tsv`).

**6.3 Result: all 11 survivors pass §6.1 against real UniRef90.** Highest identity to
any of 125.7 million clusters is **0.450** (MGYG000527508_02123), against a 0.50
ceiling. The four headline candidates: 0.342, 0.396, 0.377, 0.450.
**The candidate count does not change: 4 as frozen, 3 strict.**

**6.4 The more interesting result: the small reference was already adequate.** Going
from 592,743 sequences to 125,724,408 clusters — a 212-fold expansion — moved the
nearest-neighbour identity of every survivor by **at most 0.014** (DIAMOND vs DIAMOND,
so no tool term in the comparison). The original reference already contained each
candidate's nearest known relative, because it included every UniProtKB member of both
target families. The risk Amendment 5.5 flagged — a closer homologue hiding outside the
reference — was real to worry about and turns out not to be the case.

**6.5 What the best hits are, which matters more than the numbers.** None of the 11
best-counting hits is a PAZy-listed plastic-active enzyme (0/11), so the orchestrator's
drop rule — ≥50% identity to a *characterised* PET hydrolase — is not triggered by any
candidate. But **9 of the 11 best hits carry cutinase or PET-hydrolase-like names**
("PET hydrolase/cutinase-like domain-containing protein", "Cutinase", "cutinase family
protein"), all on unreviewed UniParc/TrEMBL entries whose names come from automatic
domain annotation, not from measured activity. Two consequences, both of which must
reach the write-up:
- These candidates are **sequence-novel members of an already-annotated family**, not a
  new family. Any "new class of enzyme" framing is false and is forbidden.
- Their closest relatives in all of UniRef90 are themselves uncharacterised predictions.
  Nobody has measured activity for those either, so "closest known relative" means
  closest *sequence*, not closest *tested enzyme*.

**6.6 One observation worth recording.** The nearest UniRef90 relative of the archaeal
headline candidate MGYG000520514_00783 (Thermoplasmatota) is `UniRef90_A0A2K9LLD8` from
*Ketobacter alkanivorans*, a bacterium — and a different candidate,
MGYG000527508_02123, comes from a *Ketobacter* MAG itself, whose own nearest relative is
*Ketobacter nezhaii* at 0.450. This is **not** evidence of bacterial contamination in the
archaeal MAG: contamination presents as near-identity, and 0.342 over 97.7% coverage is
remote homology. It is left as an observation, untested, and no evolutionary claim is
made from it.

**6.7 No new referee round.** Per the orchestrator's instruction, a further round was to
be run only if this changed the headline count. It does not. The round-4 stop stands.

---

## Amendment 7 — FREEZE addendum for the soil v1.0 run (2026-12-11, before the data was touched)

This is **not a change to any criterion.** It records, before the run, that the criteria
in §0–§8 are being applied unchanged to a second catalogue, so that the soil result
cannot later be presented as if its thresholds had been chosen with its numbers in view.

**7.1 What changes:** the input catalogue only. MGnify **Soil v1.0**, 19,472 genomes
(3.2× the genome count of marine sediment). Already downloaded; hashed in PROVENANCE.tsv
on ingest, same as before.

**7.2 What does not change:** every threshold, every control panel, every screen, and the
referee procedure. §4 profile cutoffs, §6 identity ceilings (including UniRef90 now that
it is local), §7 fold/triad tests in both the frozen and the amended form, and §8 safety
and artefact screens are used exactly as they stand. The search instrument
(`refs/pazy_petfold.hmm`, built from 276 sequences) is **not** rebuilt, for the same
reason given in Amendment 5.2: changing the instrument after seeing results is worse than
a known bookkeeping asymmetry.

**7.3 Predictions registered before the run.** Stated now so they can be wrong:
1. The control panel must recover as before (276/278, 0/1,332 decoys). If it does not,
   something is broken in the run, not in soil.
2. Soil should yield **more** §4 profile hits than marine sediment (64), roughly in
   proportion to catalogue size, because PF12740/PF01083 are widespread.
3. Soil candidates should be **less** novel on average than the marine-sediment ones:
   soil is far better sampled, and the cutinase literature is dominated by soil
   actinomycetes and fungi. A plausible outcome is **zero** candidates clearing §6's
   identity ceilings. Zero remains a publishable result (§1).
4. The §8 watchlist should drop **more** representatives than in marine sediment, since
   *Mycobacterium*, *Nocardia* and *Streptomyces* are soil genera. Those drops are not
   findings about soil; they are the screen working.

**7.4 Stop conditions** are the frozen ones, unchanged: controls fail; the referee
returns a FATAL point; or a candidate looks pathogen- or toxin-adjacent, in which case it
is dropped and never published.
