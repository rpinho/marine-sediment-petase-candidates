# VALIDATION.md — control and decoy performance of the frozen pipeline

**Written 2026-12-11, before the first metagenome sequence was searched.**
Criteria: `CRITERIA_FROZEN.md` §§2, 4 as amended by Amendment 1.
This file covers the **HMM stage (§4) only**. The novelty (§6), fold and
catalytic-triad (§7) and safety/artefact (§8) stages are validated separately once
candidates exist; the negative controls below are re-tested at every stage.

---

## 1. What the panels are

| Panel | n | What it is |
|---|---|---|
| **Positive controls, in scope** | **278** | PAZy PET-active enzymes that belong to Pfam PF12740 (PET hydrolase-like) or PF01083 (Cutinase) at the curated gathering threshold. Retrieved from pazy.eu; **all 314 PAZy PET entries verified against PAZy's own sequence MD5s (314/314 match)**. |
| Positive controls, out of scope | 38 | PAZy PET-active enzymes that are *not* PETase/cutinase-fold proteins — lipases (LipSh1–3, 755–766 aa), carboxylesterases (EstB, BsEstB), the archaeal feruloyl esterase PET46, and others. Listed in `refs/controls_out_of_scope.tsv`. A fold-based search cannot reach them and they are declared outside its scope, not dropped silently. |
| **Negative controls** | **5** | Ser–His–Asp triad hydrolases of other folds plus one non-hydrolase, each checked to be **absent from PAZy entirely** (all plastics, 482 entries): haloalkane dehalogenase P22643, human acetylcholinesterase P22303, chymotrypsinogen A P00766, pancreatic elastase P00772, dihydroneopterin triphosphate epimerase Q9HYG7. |
| **Decoys** | **1,332** | Reviewed UniProt proteins drawn as: 201 lipases (EC 3.1.1.3), 263 esterases/cholinesterases, 500 α/β-hydrolase-superfamily members, 500 random reviewed proteins of 150–600 aa with no EC 3.1.* — those are the **query targets** (1,464), before de-duplication across the four queries and before removing PAZy-listed sequences and the two enzymes of Amendment 1(d). The **file holds 1,332**, which is the number searched and reported. The earlier figure of 1,274 was reported in CRITERIA_FROZEN.md Amendment 2 (and quoted in Amendment 1(c) as part of "0/1334"); both are superseded by Amendment 5.2, which carries inline markers at those lines. |

**What the 99.3% figure is, and is not** (referee round 1, finding 5; Amendment 5.8).
The in-scope positive set is *defined* as the PAZy PET enzymes that are PF12740/PF01083
members at the curated gathering threshold — membership in the same two profiles used to
search. A family-based profile recovering 99.3% of its own family's known members is
therefore largely a **composition and recall check, and is close to circular**. It is not
independent evidence of sensitivity, and it is not evidence of specificity at all. The
specificity evidence is the decoy panel (0 / 1,332) and the negative controls (0 / 5);
the search-space realism evidence is the spiked-in test in §2b.

The profiles searched are PF12740, PF01083 (both curated, used at their own gathering
thresholds) and one supplementary in-house profile `PAZy_PETfold` (411 match states,
276 sequences, effective 5.97), built with MAFFT `--localpair --maxiterate 1000` and
`hmmbuild`. A hit to the in-house profile alone counts only at E ≤ 1e-25.

## 2. Result

| Panel | n | pass §4 | rate |
|---|---|---|---|
| Positive controls (in scope) | 278 | **276** | **99.3%** |
| Negative controls | 5 | **0** | **0.0%** |
| Decoys | 1,332 | **0** | **0.0%** |

**Frozen pass criteria met:** ≥ 90% of in-scope controls recovered (99.3%), and 100% of
the primary controls recovered.

### Named controls, individually

| Enzyme | UniProt | Pipeline tag | Length | Best profile | E-value | Target cov. | §4 |
|---|---|---|---|---|---|---|---|
| **IsPETase** | A0A0K8P6T7 | A0A0K8P6T7 | 290 | PETase (PF12740) | 3.3e-138 | 1.00 | **recovered** |
| **LCC** | G9BY57 | G9BY57 | 293 | PAZy_PETfold | 7.8e-123 | 0.98 | **recovered** |
| **PHL7 / PES-H1** | A0AA82WPD4 | PAZy37 | 259 | PAZy_PETfold | 3.1e-138 | 0.99 | **recovered** |
| TfCut2 | Q6A0I4 | Q6A0I4 | 301 | — | — | — | recovered |
| Cut190 | W0TJ64 | W0TJ64 | 304 | — | — | — | recovered |
| FsC | P00590 | P00590 | 230 | Cutinase (PF01083) | — | — | recovered |
| AmCut | P0DX29 | P0DX29 | 309 | PAZy_PETfold | 3.0e-142 | 0.90 | recovered |
| BHETase | Q9L2J6 | Q9L2J6 | 310 | PAZy_PETfold | 7.5e-145 | 0.91 | recovered |

PHL7 carries no UniProt accession in PAZy, so it is keyed by sequence MD5 as `PAZy37`;
its sequence is MD5-identical to UniProt A0AA82WPD4
(`553239996e512830a1db6b67fb4aa1c7`). The accession↔tag map is `refs/named_controls_map.tsv`.

### The 2 in-scope controls not recovered

| Tag | Name | Length | Why |
|---|---|---|---|
| A0A1F4JXW8 | BurPL | 426 | profile match covers 63% of the sequence, below the 70% target-coverage floor — a long multi-domain protein whose PETase-like domain is one part of it |
| A0A101UPP1 | 1876 | 423 | same: 63% target coverage |

Both are large multi-domain proteins. The target-coverage floor is there on purpose: it
keeps the search on proteins that *are* a polyester hydrolase rather than proteins that
merely contain a related domain. Losing these two is the stated cost of that choice.

## 2b. The spiked-control test (§2, inside the real search database)

§2 requires the controls to be spiked into the search database under scrambled
identifiers, so the pipeline cannot treat them specially. That test was run on the real
marine-sediment catalogue, not on the small panel above.

**Note on the panel size (Amendment 5.2).** The spiked-in test below was run with the
positive panel as it then stood, 276 sequences. Fixing the control bookkeeping afterwards
moved P0DX29 (AmCut) and Q9L2J6 (BHETase) into the positive panel, where Amendment 1(d)
had said they belonged since before the search, making it 278. **The spiked test has not
been re-run with 278.** Both added enzymes are recovered from the panel by the same
profile at 471.3 and 479.8 bits, so the figure would not change in substance, but it was
not re-measured in the catalogue and is reported here as 274/276, the number actually
measured.

All 276 in-scope positive controls as the panel then stood (see the note above; it is 278
after Amendment 5.2) and all 5 negative controls were given opaque tags
(`SPIKE<sha256-prefix>`, salted, key held aside in `work/spike_key.tsv` and never read by
the pipeline) and concatenated into the 6,544,069-sequence catalogue. The search was then
re-run from scratch on all 6,544,350 sequences.

| | result |
|---|---|
| positive controls recovered | **274 / 276 = 99.3%** (panel as it stood then; see note) |
| negative controls recovered | **0 / 5** |
| primary controls (IsPETase, LCC, PHL7) | **3 / 3 recovered** |
| native catalogue hits, spiked run | **64** |
| native catalogue hits, unspiked run | **64** |

The two missed positives are the same two long multi-domain proteins as in the panel test
(A0A1F4JXW8 BurPL, A0A101UPP1 "1876"), for the same reason — target coverage below 70%.

Two things worth stating about this table. The native hit count is **identical** with and
without the spike, so adding the controls did not perturb the search. And the recovery rate
is identical to the 1,557-sequence panel's, which is the point of Amendment 2: with the
search space fixed at `-Z 1000000`, a threshold means the same thing against 1.5 thousand
sequences and against 6.5 million.

## 3. Separation between true and false positives

The true positives sit at E-values around 1e-120 to 1e-145. The strongest thing in the
negative and decoy panels that reached the E-value cut at all, before the amendment,
was *Moesziomyces antarcticus* lipase B at 1e-22 — and that enzyme turned out to be a
genuine PAZy entry, not a false positive (see Amendment 1(c)). After the amendment
nothing in the **1,337** negative and decoy sequences passes (1,332 decoys + 5 negative
controls). *The figure here read 1,279 — that is 1,274 + 5, carried over from the
superseded decoy count; corrected per Amendment 5.2 / 5.10.* The margin between the weakest
true positive and the strongest non-hit is wide, so the E-value thresholds are not
sitting on a knife edge.

## 4. What this validation does *not* establish

- It does not show the pipeline finds **novel** enzymes; it shows it finds the family.
  Novelty is §6 and is measured against UniProt, PAZy and the PDB.
- It does not show any candidate is **active** on PET. No wet-lab work was done. Every
  output of this study is a candidate.
- It does not test the §7 fold and triad geometry stage, or the §8 safety and artefact
  screens. Those are reported with the candidates, and the negative controls are
  re-tested through them.
- The decoy panel is reviewed UniProt protein, which is cleaner than metagenome-derived
  sequence. False-positive rates on real metagenome data will be measured on the data
  itself, not inferred from this panel.

## 5. Reproducing this

```
python3 -I scripts/fetch_pazy.py                     # controls, MD5-verified
scripts/build_profiles.sh                            # profiles + alignment
hmmsearch --cpu 8 -Z 1000000 --domZ 1000000 -E 1000 --domE 1000 \
  --domtblout work/val2.domtbl refs/petase_profiles.hmm work/validation_set.faa
python3 -I scripts/hmm_filter.py work/val2.domtbl --tsv work/val2_pass.tsv
```

Credit: PAZy — Feuerriegel et al., *Nucleic Acids Research* 2026,
doi:10.1093/nar/gkag1026. Pfam/InterPro for PF12740 and PF01083. UniProt for sequences.
