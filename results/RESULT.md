# Four candidate polyester hydrolases from a marine-sediment metagenome protein catalogue

Pre-registered search of public metagenome protein catalogues for PETase/cutinase-like
hydrolases. Criteria were frozen in `CRITERIA_FROZEN.md` and committed (`c89c5f9`)
**before any data was downloaded**. All amendments are in §10 of that file, each with
its justification and whether it was made before or after candidate data was seen.

---

## 1. Controls first

**All three primary positive controls were recovered, and 276 of 278 in-scope known
plastic-active enzymes (99.3%), with zero hits among 5 negative controls and 1,332
decoys. The controls were also spiked into the real 6.5-million-sequence catalogue under
salted opaque identifiers and recovered at the same rate — 274 of 276 (99.3%) in that
run, which was made before two enzymes were moved into the positive panel and so used a
276-sequence panel.**

| Panel | n | Recovered by the §4 profile stage |
|---|---|---|
| In-scope positives (PAZy PET enzymes in PF12740/PF01083) | 278 | **276 (99.3%)** |
| of which the three primaries: IsPETase, LCC, PHL7 | 3 | **3/3** |
| Negative controls (triad hydrolases verified absent from PAZy) | 5 | 0 |
| Decoys | 1,332 | **0** |

**What the 99.3% is and is not.** The in-scope positive set is *defined* as the PAZy PET
enzymes that belong to PF12740/PF01083 at the curated gathering threshold — the same two
profiles used to search. So 99.3% is **recall of known family members by a family-based
profile, and is close to circular**. It is not independent evidence of sensitivity and
it is no evidence of specificity. The specificity evidence is **0 of 1,332 decoys** and
**0 of 5 negative controls**; the evidence that this survives a realistic search space is
the spiked-in test below.

Two earlier figures in this file were wrong and are corrected here (Amendment 5.2): the
positive panel is 278, not 276, and the decoy panel is 1,332, not 1,274. The cause was
that Amendment 1(d) — written before the search — said P0DX29 (AmCut) and Q9L2J6
(BHETase) had been moved from the decoys to the positives, and the files were never
changed. Two real PET-active enzymes were therefore still sitting in the decoy set, where
they passed §4 and made the true decoy figure 2 of 1,334 rather than the 0 reported. With
the amendment actually applied, the decoy count is 0 of 1,332. The profile itself was
**not** rebuilt from 278 sequences: rebuilding the search instrument after seeing results
would be worse than the bookkeeping error, so the profile remains the one that was run.

Named primaries: IsPETase (A0A0K8P6T7) E = 3.3e-138, target coverage 1.00;
LCC (G9BY57) E = 7.8e-123; PHL7 (A0AA82WPD4, keyed in PAZy by MD5
`553239996e512830a1db6b67fb4aa1c7`) recovered.

The two misses are A0A1F4JXW8 (BurPL, 426 aa) and A0A101UPP1 ("1876", 423 aa),
both long multi-domain proteins reaching only 63% target coverage.

### The spiked-in test (the one that matters)

A control panel scoring well on its own is weak evidence: the real catalogue is five
orders of magnitude larger and the E-values would shift. So the 276 positives and 5
negatives were given salted opaque identifiers (`SPIKE<sha256-prefix>`; key in
`work/spike_key.tsv`, never read by the pipeline), concatenated into the real
marine-sediment catalogue (6,544,350 sequences), and the entire search was re-run.

- Positives recovered: **274/276 (99.3%)** — identical to the panel.
- Negatives recovered: **0/5**.
- Primaries: **3/3**.
- Native (non-spiked) hits: **64, identical with and without the spike.**

Recovery is identical because every `hmmsearch` run is pinned to a fixed search space
(`-Z 1000000 --domZ 1000000`) and the in-house profile uses a bit-score floor rather
than an E-value (Amendment 2, made before any metagenome search).

**This test was run with the positive panel as it then stood, 276 sequences, and has not
been re-run with 278.** The two enzymes added afterwards when the control bookkeeping was
fixed (Amendment 5.2) are recovered from the panel by the same profile at 471.3 and 479.8
bits, so the figure would not change in substance — but it was not re-measured inside the
catalogue, so the number reported here is 274/276, which is the number actually measured,
not 276/278.

**Negative result policy, pre-registered in §1:** zero candidates would have been
reported as zero. It was not zero.

---

## 2. The claim

In the MGnify **marine-sediment v1.0** protein catalogue (50%-identity
representatives; 6,544,069 sequences, 1,861,159,640 residues — every one searched by
each of three profiles), **four sequences pass every criterion exactly as frozen**:
they are assigned to the PETase/cutinase family, are below the frozen identity
ceilings against UniProt, PAZy and the PDB, survive the safety and assembly-artefact
screens, fold to a PETase-like structure, and carry a complete, correctly spaced
Ser–Asp–His catalytic triad at a verified reference enzyme's own positions.

They are **candidates**. Nothing here is an activity measurement. No protein was
expressed, purified or assayed; no plastic was degraded. Sequence and fold similarity
to a PETase is a hypothesis about function, not a demonstration of it.

---

## 3. The funnel

| Stage | Criterion (frozen) | Remaining |
|---|---|---|
| Catalogue | MGnify marine-sediment v1.0, protein_catalogue-50 | 6,544,069 |
| §4 profile | PF12740 / PF01083 at Pfam curated GA, or in-house profile ≥125.0 bits; full E ≤1e-10, domain E ≤1e-8, target coverage ≥70%, length 150–600 | **64** |
| §5 cluster | MMseqs2 90% id / 80% cov, representatives | 64 |
| §6 novelty | <50% id to UniProt, <40% id to every known plastic-active enzyme, no ≥95% PDB hit, each over ≥70% coverage of the shorter sequence | **11** |
| §8 safety + artefacts | pathogen-genus watchlist, hazard-similarity, viral origin, low complexity, internal stops, ambiguity, lab contaminants, host-genome quality | 36 safety-pass / 64 artefact-pass |
| §6 ∩ §8 | | **11** |
| §7 fold + triad | TM ≥0.60 to a reference PETase/cutinase; complete triad within 3/4/4 Å of a verified reference's own positions; G-x-S-x-G elbow; Ser-OG–His-NE2 ≤4.0 Å; His-ND1–Asp-OD ≤4.0 Å; catalytic-region pLDDT ≥70 | **4** (frozen) / **8** (amended, §6 below) |
| §8 ORF + chimera | ORF complete at both ends (initiator Met, stop codon called); no triad residue within 10 residues of a terminus; no chimeric join by split-half family consistency and score additivity | 9 of the 11; both failures already fail §7, so **no candidate gained or lost** |

§6 failure breakdown of the 53 dropped: 50 failed `novel_vs_uniprot`, 37 failed
`novel_vs_pazy` (overlapping), 0 failed `not_in_pdb`.

**28 representatives were dropped on safety and are not reported**: 18 from
*Mycobacterium*, 7 from *Streptomyces*, 3 from *Nocardia* source MAGs, all on the
pathogen-genus watchlist (§8.1). **Zero** were dropped on hazard sequence similarity.
Their identifiers stay in `results/candidates_all*.tsv` with their drop reasons; their
sequences are not released.

An earlier version of this section said that dropping them "does weaken" the headline
because several were strong family hits. **That was wrong, and it flattered the screen.**
All 28 also fail §6 novelty (best-UniProt identity 0.527–0.980), so **the safety screen
cost zero candidates here.** The drop is still mandatory and would cost candidates in a
biome where a genuinely novel family member sits in a watchlisted genus; in this biome it
did not. (Referee round 1, finding 8.)

The watchlist match itself was also weaker than stated: it was an exact string test, and
GTDB splits genera into `Genus`, `Genus_A`, `Genus_B`, so a watchlisted genus could pass
under a suffixed name. This catalogue contains `Pseudomonas_E`, which was not flagged.
No reported candidate is in a suffixed pathogen genus, so nothing was mis-released; the
suffix is now stripped before matching (Amendment 5.7).

---

## 4. The four candidates (criteria exactly as frozen)

| rep_id | len | profile (bits) | id vs UniProt | id vs PAZy (closest) | TM | triad | elbow | H-bonds (Å) | pLDDT mean/cat | distinct MAGs | phylum | provenance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MGYG000520514_00783 | 333 | PAZy_PETfold (144.2) | 0.336 | 0.326 (GuaPA) | 0.691 | S175/D225/H257 | GLSMG | 3.14 / 2.93 | 93.6 / 94.5 | **8** | Thermoplasmatota (**archaea**) | US, PRJNA270657 |
| MGYG000529071_00998 | 357 | PAZy_PETfold (138.8) | 0.381 | 0.347 (GuaPA) | 0.631 | S168/D225/H256 | GYSMG | 3.05 / 2.81 | 87.3 / 92.1 | 1 | Chloroflexota | ERP166174 |
| MGYG000529039_00345 | 337 | PAZy_PETfold (181.4) | 0.407 | 0.325 (APET-32) | 0.704 | S193/D241/H272 | GHSMG | 2.88 / 2.64 | 83.1 / 93.3 | 1 | Spirochaetota | ERP166174 |
| MGYG000527508_02123 | 324 | PAZy_PETfold (157.1) | 0.454 | 0.306 (GuaPA) | 0.711 | S170/D217/H248 | GHSMG | 2.93 / 2.85 | 85.8 / 89.7 | 1 | Pseudomonadota (*Ketobacter*) | China, PRJNA1129210 |

All four match the **IsPETase 6EQE chain A** reference (S160/D206/H237, GWSMG), carry
a GxSMG-type nucleophile elbow, and fold best onto PETase structures in the PDB
(7dzt, 7dzu, 7dzv). Their closest known plastic-active relatives are genuine
PET-active enzymes: **GuaPA** (uncultured Bathyarchaeia), **APET-32** (*Oleibacter*
sp. HI0075).

### ORF integrity and independent annotation

| rep_id | initiator Met | stop codon called | triad margin (res) | bp to nearer contig end | MGnify's own annotation |
|---|---|---|---|---|---|
| MGYG000520514_00783 | yes | yes | 76 | **37** | hypothetical protein; pfam=PF12740 |
| MGYG000529071_00998 | yes | yes | 101 | 8,483 | hypothetical protein; pfam=PF12740 |
| MGYG000529039_00345 | yes | yes | 65 | 19,099 | hypothetical protein; pfam=PF12740 |
| MGYG000527508_02123 | yes | yes | 76 | 3,281 | **Poly(ethylene terephthalate) hydrolase, EC 3.1.1.101**, similar to UniProtKB A0A0K8P6T7 (IsPETase); pfam=PF12740 |

**These proteins were not hidden, and one of them is already called a PETase.**
MGYG000527508_02123 is annotated in MGnify's own public pipeline as a poly(ethylene
terephthalate) hydrolase, EC 3.1.1.101, flagged as similar to IsPETase. It is not an
undescribed enzyme. The other three headline candidates carry PF12740 but are labelled
only "hypothetical protein", which is a genuinely better novelty story for them.

Read the other way, this is also the strongest independent corroboration in the study:
MGnify's annotation pipeline, which we did not run and did not tune, assigns PF12740 or
PF01083 to **10 of the 11** survivors, agreeing with our §4 family assignment.

Any suggestion that this work found enzymes nobody knew existed is withdrawn. These
sequences sit in a public catalogue that anyone can download. What this study adds is a
family-confirmed, novelty-quantified, fold- and triad-verified, safety-screened shortlist
with the evidence attached — not the sequences' existence. (Amendment 5.9.)

**The contig-edge question, and the count both ways.** MGYG000520514_00783 — the best
candidate on every other axis — has its stop codon called **37 bp** before the end of its
contig. A first version of the ORF screen flagged that and dropped it. On inspection the
gene is **complete**: it begins 16,219 bp inside the contig, has an initiator Met, and its
CDS spans 3×(aa+1) bases, so a stop codon is called within the contig. §8 froze
"the ORF is **incomplete** at either end in a way that truncates the triad", not proximity
to a contig end, and its triad sits 76 residues from the nearest terminus. So the frozen
criterion passes it.

That decision spares the best candidate, so it is not left to trust. The stricter reading
— drop any complete gene lying within 100 bp of a contig end — is implemented as
`all_filters_pass_strict` and the count is reported both ways:

| | §7 as frozen | §7 amended |
|---|---|---|
| §8 ORF/chimera as frozen (completeness) | **4** | **8** |
| stricter contig-edge reading | **3** | **7** |

Under the stricter reading the candidate lost is MGYG000520514_00783, and the remaining
three headline candidates are the single-MAG ones.

Source MAG quality: completeness 78.98–96.12%, contamination 1.04–3.15%, all MAGs
(not isolate genomes).

### Replication, stated plainly

`distinct_genomes` counts the MGnify 50%-identity cluster members of each
representative that come from **different MAGs** — real cross-assembly replication.

- **MGYG000520514_00783 is in 8 distinct MAGs.** It is the one candidate here with
  genuine independent assembly support, and it is also the most novel against UniProt
  (33.6%). It is an archaeal protein, and its closest known plastic-active relative,
  GuaPA, is also archaeal.
- **The other three are each from a single MAG.** A protein seen in one assembly can
  be a chimera or a frameshift artefact that the artefact screens did not catch. They
  pass every frozen criterion, and they are weaker evidence than the archaeal one. We
  say so here rather than let a reader assume otherwise.

What the four *do* have independently: they come from **four different phyla**, one of
them archaeal, and from **three different studies** — PRJNA270657 (US), PRJNA1129210
(China), and ERP166174, which contributes **two** of the four
(MGYG000529039_00345 and MGYG000529071_00998). They are not four copies of one thing.

An earlier version of this paragraph claimed "four different studies and different
oceans". **That was false**, and it was false in the one place where it did the most work
— propping up the independence of three single-MAG candidates. Two of the four share a
study, and **two have no recorded sampling location at all** ("not provided" in MGnify's
metadata), so "different oceans" was unsupported for half of them. Corrected here.
(Referee round 2, finding 1.)

---

## 5. Four more that pass only under an amendment made after seeing candidate structures

Four further sequences pass §7 only under **Amendment 4**, which was made *after*
candidate structures had been looked at. This is stated up front because it is the
weakest-provenance part of the result.

What Amendment 4 changed: §7.1 accepts cutinase structures as fold references, but
§7.2 as frozen tested the triad **only** at IsPETase positions S160/D206/H237.
Fungal-type cutinases (PF01083) carry their triad at S120/D175/H188 with a GYSQG
elbow. The frozen test therefore could not see a cutinase triad at all. This was
demonstrated **on a control, not on candidates**: FsC (P00590) with its own
experimental crystal structure 1CEX passes §7.1 at TM = 1.0 and **fails** the frozen
§7.2 (`triad=SER120//`). The amendment tests the triad against whichever of two
verified references the candidate most resembles — IsPETase 6EQE chain A or FsC 1CEX
chain A — at that reference's own positions. Tolerances, elbow rule, H-bond distances
and the pLDDT gate are unchanged.

| rep_id | len | profile (bits) | id vs UniProt | id vs PAZy (closest) | TM | triad | elbow | H-bonds (Å) | pLDDT mean/cat | distinct MAGs | phylum |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MGYG000518884_01500 | 218 | Cutinase (83.7) | 0.294 | 0.236 (Sub1) | 0.601 | S118/D184/H197 | GYSQG | 3.13 / 2.91 | 89.5 / 91.5 | 3 | Actinomycetota |
| MGYG000519256_01827 | 234 | Cutinase (84.4) | 0.306 | 0.230 (MRCUT1) | 0.610 | S119/D191/H204 | GYSQG | 2.98 / 2.66 | 87.9 / 91.5 | 1 | Actinomycetota |
| MGYG000521002_00745 | 241 | Cutinase (71.6) | 0.315 | 0.240 (Sub1) | 0.629 | S127/D198/H211 | GYSQG | 3.00 / 2.97 | 91.2 / 94.4 | 2 | Actinomycetota |
| MGYG000524380_00682 | 235 | Cutinase (83.7) | 0.366 | 0.282 (MhCulp3) | 0.647 | S120/D192/H205 | GYSQG | 3.19 / 2.87 | 88.9 / 92.1 | 4 | Actinomycetota |

These are more novel against PAZy (23.0–28.2%) than the frozen four, and better
replicated in two cases, but their fold scores sit just above the TM ≥0.60 line.

**Both counts are reported. The headline is four, under the criteria exactly as
frozen.** Amendment 4 does not change the headline — it only adds the cutinase-type
candidates. The pre-amendment checker is preserved verbatim as
`scripts/fold_triad_check_frozen.py` and its output as
`work/marine-sediment_v1.0/fold_triad_FROZEN.tsv`, so anyone can re-derive either
number.

---

## 6. The three that failed §7, and why

Named so the funnel is complete and the §7 test is visibly not a formality.

| rep_id | TM | what failed |
|---|---|---|
| MGYG000519233_01862 | 0.532 | THR254 where the His should be — no triad |
| MGYG000528915_01875 | 0.528 | ALA231 / TYR252 — no triad |
| MGYG000528677_02443 | 0.549 | complete S172/D243/H256 with good H-bonds (3.01/2.87), but TM 0.549 < 0.60 |

The last one is a near miss on the fold threshold alone, with 7 distinct MAGs behind
it. It is not reported as a candidate because 0.60 was frozen in advance, and moving
a threshold to admit a sequence after looking at it is the thing this protocol exists
to prevent.

---

## 7. Structure prediction and its consistency

All eleven surviving sequences were folded locally with ESMFold (`facebook/esmfold_v1`
via `transformers`), on this machine. **No candidate sequence left this machine.**
The ESM Atlas API was used only for already-published control enzymes (IsPETase, LCC,
FsC and others) to validate the §7 checker; that is disclosed in
`scripts/fold_via_esmatlas.py`.

The first seven structures were folded in fp32 with one recycle; the four longest
needed a bfloat16 ESM2 trunk (`--half-esm --chunk 8 --recycles 0`) to fit in memory.
Because that makes the §7 verdicts potentially settings-dependent, all eleven were
re-folded under identical settings and both §7 checkers re-run; see §7.1 below.

Mean pLDDT across the eleven: 82.8–93.6; catalytic-region pLDDT 83.8–94.5. The
frozen §7 pLDDT gate (≥70 over the catalytic region) is passed by all eleven, so no
candidate here rests on a low-confidence prediction of its active site.

### 7.1 Uniform-settings re-fold

All eleven were re-folded under identical settings (`--half-esm --chunk 8 --recycles 0`)
into `work/marine-sediment_v1.0/pdb_uniform`, and both §7 checkers re-run. **Both
verdicts are unchanged and the candidate sets are identical:**

*Caption, so the table is not misread: for the four headline candidates the two runs are
the same computation, not two independent predictions. Only the seven shorter,
cutinase-type sequences were genuinely re-folded at different settings.*

| | mixed settings | uniform settings |
|---|---|---|
| §7 pass, criteria exactly as frozen | **4/11** | **4/11** (same four) |
| §7 pass, amended | **8/11** | **8/11** (same eight) |

For the four headline candidates the two runs are not merely concordant but
**numerically identical** — same TM (0.631, 0.691, 0.704, 0.711), same triad residues,
same H-bond distances, same mean pLDDT (87.3, 93.6, 83.1, 85.8). That is not a
coincidence and it is not extra evidence: those four are the longest sequences, and
they had already been folded with `--half-esm` in the first pass because fp32 would not
fit in memory. The "uniform" settings are their original settings.

What did move is the seven shorter, cutinase-type sequences, which went from fp32 with
one recycle to bf16 with none: mean pLDDT fell 0.6–4.6 points, and their best fold
reference and TM shifted (e.g. MGYG000518884_01500 0.601 → 0.665,
MGYG000524380_00682 0.647 → 0.634, MGYG000528915_01875 0.528 → 0.548). No verdict
flipped, but MGYG000524380_00682 moved toward the TM ≥0.60 line and
MGYG000528915_01875 moved toward it from below. **The amendment-dependent four are
therefore the precision-sensitive ones; the frozen four are not.**

**The limitation this exposes, stated plainly:** the four headline candidates have
*only ever* been folded at bf16 with zero recycles, because this machine could not fold
a 324–357-residue sequence in fp32. Their catalytic-region pLDDT is 89.7–94.5, which is
the model's own confidence and not an independent check. A higher-quality prediction, or
an experimental structure, could move their TM scores in either direction. Anyone with
more memory or a GPU should re-fold `results/candidates_frozen.faa` at full precision
with several recycles; the §7 checkers will run on the output unchanged.

---

## 8. What this is not

- **Not an activity measurement.** No expression, no purification, no assay, no
  plastic. Everything here is sequence, profile and predicted structure.
- **Not a new PETase.** A cutinase/PETase-family fold with an intact triad is shared
  by a large part of the α/β-hydrolase superfamily. Family membership plus triad plus
  TM ≥0.60 is a *screening* criterion, not proof of polyester activity, and TM 0.60 is
  a permissive bar for this superfamily. The frozen four sit at 0.63–0.71.
- **§6.1's wording was wrong in the first pass, and has since been made true.** §6.1 as
  frozen said "< 50% identity to any sequence in **UniProt/UniRef90**". The first search
  did not do that: it used Swiss-Prot in full (576,073 sequences) plus every UniProtKB
  member, reviewed and unreviewed, of PF12740 (4,281) and PF01083 (12,471) — 592,743
  sequences, hashed in `data/PROVENANCE.tsv`. That was reported as the single most
  valuable outstanding check (Amendment 5.5; referee round 1, finding 3).
  **It has now been run.** UniRef90 release 2026_04, **125,724,408 clusters**, downloaded
  and MD5-verified against UniProt's published `RELEASE.metalink`, searched locally so no
  candidate sequence left the machine. **All 11 survivors pass §6.1 against real
  UniRef90**; the highest identity to any of 125.7 million clusters is **0.450**, against
  a 0.50 ceiling. The candidate count is unchanged. The reference expansion — 212-fold —
  moved every survivor's nearest-neighbour identity by at most **0.014**, because the
  original reference already contained each candidate's nearest known relative.
  (Amendment 6; `results/uniref90_novelty.tsv`.)
- **Still not a new family, and this is the part the UniRef90 search sharpened.** None of
  the 11 best hits is a PAZy-listed plastic enzyme (0/11), but **9 of 11 carry cutinase
  or PET-hydrolase-like names** — on unreviewed entries whose names come from automatic
  domain annotation, not measured activity. So these are sequence-novel members of an
  **already-annotated family**, and their nearest relatives in all of UniRef90 are
  themselves uncharacterised predictions. "Closest known relative" here means closest
  *sequence*, not closest *tested enzyme*. (Amendment 6.5.)
- **Still not proven novel to the world.** A closer relative could sit in an unindexed
  assembly, in NCBI nr outside UniRef90, or in a catalogue released this week. NCBI nr
  has not been searched.
- **Not independently annotated as novel.** One of the four headline candidates,
  MGYG000527508_02123, is **already annotated in MGnify as a poly(ethylene terephthalate)
  hydrolase, EC 3.1.1.101**. See §4.
- **Not a genome-scale survey.** One biome catalogue was searched to completion.
  Marine v3.0 and soil v1.0 were still downloading when this was written and are not
  included. MGnify publishes no landfill or compost genome catalogue, so the
  landfill/compost tier of the original plan is empty; compost is represented only
  indirectly, through LCC and PHL7 being compost-metagenome enzymes in the control set.
- **Not independent of the decoy panel's limits.** The 1,332-decoy false-positive rate
  of zero was measured on a curated panel, not on metagenome data. The real
  specificity evidence is the funnel: 64 family hits in 6.5 M sequences, 11 of them
  novel, 4 passing fold and triad.
- **Not peer-reviewed.** A blind adversarial referee was run (see
  `referee/`); that is not peer review.

---

## 9. Safety

Scope was restricted in advance (§0) to benign environmental polyester hydrolases.
The §8 screens are a hard stop: a candidate that trips one is dropped and never
published, even where that weakens the result. 28 were dropped, and those sequences
are not in the release — though, as §3 now records, **all 28 also fail novelty, so the
safety screen cost zero candidates in this biome.** No candidate matched a toxin, virulence-factor or
antimicrobial-resistance sequence more closely than it matched its own benign enzyme
family, and none reached 40% identity to a hazard sequence over 70% coverage.

The hazard screen itself was corrected before use (Amendment 3) because, as first
written, it flagged 70 of our own 276 controls: cutinases of plant-pathogenic fungi
*are* virulence factors, and control FsC (P00590) is in UniProt's virulence set, so
the screen matched it to itself. The corrected screen flags 0/276 controls while
remaining absolute for everything outside the target family.

The sub-1e-5 hazard hit left on MGYG000529039_00345 is **A0A6A5RVT7, an α/β-hydrolase
of *Didymella exigua*** carrying UniProt's Virulence keyword — a plant-pathogenic fungus,
which is the Amendment 3 case exactly: fungal cutinases of plant pathogens are virulence
factors, so the hazard reference contains the candidate's own benign relatives. The
candidate matches its own family at **171.0 bits versus 55.0** to that sequence, at 28.6%
identity, so both Amendment 3 tests fail by a wide margin and nothing was cleared by a
narrow call. (Referee round 1, finding 9.)

No wet-lab work. No sequence here is of use for anything but polyester hydrolysis,
and no candidate derives from a pathogen-genus MAG.

---

## 10. Credit

- **Ryan Xu (@small_LM)** — the 2026-12-08 release of ~232k candidate bacterial
  species reconstructed by agents from 61,896 public metagenomes
  (github.com/ry-xu/mag-research), advised by Jonathan Eisen. His work is what showed
  that agents could mine public metagenomes at this scale, and it is the reason this
  study exists. There is no overlap: his release is genome FASTAs and metadata, with
  no protein catalogue; this study searched MGnify's existing protein catalogues and
  assembled nothing. His catalogue was still unreleased on 2026-12-11. **If any
  candidate here turns out to be in it, the credit is his.**
- **PAZy** — Feuerriegel et al., *Nucleic Acids Research* 2026,
  doi:10.1093/nar/gkag1026. The entire novelty claim rests on PAZy as the reference
  for what is already known to act on plastic, and PAZy also supplied the positive
  control set.
- **MGnify** — Richardson et al., *Nucleic Acids Research* 2023. All sequence data
  here is MGnify's; checksums in `data/PROVENANCE.tsv`.
- **Pfam / InterPro** for PF12740 and PF01083 and their curated gathering thresholds.
  The curated thresholds, not ours, are what make the §4 stage defensible.
- **UniProt** (and UniSave, which recovered 25 PAZy entries deleted from UniProtKB).
- **The PETase literature the controls come from** — Yoshida et al. 2016 (IsPETase);
  Sulaiman et al. 2012 and Tournier et al. 2020 (LCC); Sonnendecker et al. 2022
  (PHL7); and the authors of GuaPA, APET-32, Sub1, MRCUT1 and MhCulp3, which are the
  nearest known relatives of the candidates reported here.
- **HMMER** (Eddy), **MMseqs2** (Steinegger & Söding), **Foldseek** (van Kempen et
  al.), **ESMFold / ESM-2** (Lin et al.).

---

## 11. Reproducing this

```
scripts/build_profiles.sh        # control sets and profiles
scripts/download_data.sh         # MGnify catalogues, SHA-256 recorded
scripts/run_search.sh <tag>      # §4 -> §5 -> §6
scripts/safety_artefact_screen.py
scripts/predict_structures.py    # local ESMFold
scripts/fold_triad_check.py            # §7, amended
scripts/fold_triad_check_frozen.py     # §7, exactly as frozen
scripts/rank_candidates.py --fold work/<tag>/fold_triad_FROZEN.tsv
```

Git history is the timestamp record: criteria frozen at `c89c5f9` before any download;
each amendment is its own commit, before or after the data it concerns, and `git log`
shows which.
