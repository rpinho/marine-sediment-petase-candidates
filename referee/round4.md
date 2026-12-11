I have verified everything needed. The four round-4 fixes and all five round-2 fixes are genuinely present on disk, and the candidate pass/fail chain (`panel_counts.tsv` → VALIDATION → RESULT) is internally consistent at 278/276/1,332. But the round-4 sweep's own claim — "the whole repository was swept for figures of that class" — is falsified by the provenance file.

---

REVISE

The four stale figures named in Amendment 5.10.6 / commit `118c95e` are all correctly fixed (VALIDATION.md §3 now "1,337 (1,332 decoys + 5)"; §2b spiked-run qualified to "274/276, panel as it stood then"; Amendment 1 and 1(d) both carry inline supersede markers to 1,332 / 278). The five round-2 fixes are all present and correct. I did not re-raise any of those, and I confirmed the on-disk FASTAs really hold 278 positives and 1,332 decoys.

But the sweep was not repository-wide, as it claims to have been. It skipped the one file whose entire job is reproducibility, and that file still records the pre-Amendment-5.2 state — including the exact superseded "1,274" string the round was about. This is one more figure of precisely the class the sweep was supposed to eliminate, sitting in the audit anchor rather than in prose, which makes it worse than any of the four that were fixed.

Attack lines 1–8 are otherwise sound and were settled in earlier rounds (controls spiked blind and recovered at the same rate; amendment ordering supported by git; novelty caveated as narrower than the frozen wording with the UniRef90/nr check named as outstanding; single-MAG weakness and the mixed/uniform-fold non-independence stated plainly; TM 0.60 flagged as permissive; decoy-vs-metagenome specificity distinction made; "candidate" discipline held; one MGnify-annotated PETase disclosed; safety screen applied with the Mycobacterium/Streptomyces/Nocardia drops recorded). I found nothing new to raise on those. The single issue below is what blocks ACCEPT.

FINDINGS

1. **`data/PROVENANCE.tsv` lines 20 and 22 — recorded size, sequence count, SHA-256 and role for `refs/controls_positive.faa` and `refs/decoys.faa` describe the pre-Amendment-5.2 files, not the shipped ones.**
   - Line 20 (`controls_positive.faa`): records `bytes=108751`, `n_sequences=276`, role "§2 positive control set (276 in-scope)". The on-disk file is **109633 bytes / 278 sequences**.
   - Line 22 (`decoys.faa`): records `bytes=683063`, `n_sequences=1334`, role "§2 decoy panel (**1,274**)". The on-disk file is **682181 bytes / 1332 sequences**.
   Because the byte sizes differ, the recorded SHA-256 cannot match either shipped file. These are the two files Amendment 5.2 is entirely about (the P0DX29/Q9L2J6 move), so a reader verifying the panels against PROVENANCE — which §3 states is the mechanism ("Nothing enters the search that is not in that file") and which round-1 finding F2 was closed on ("all 23 reference files now recorded with URL, size, sequence count and SHA-256") — gets a checksum mismatch and cannot confirm the panel that the whole decoy-specificity claim rests on.
   **Severity:** moderate. It does not change any candidate's pass/fail or the 278/276/1,332 headline, which are consistent everywhere else. It does falsify the round-4 claim that the repository was swept for this class of figure, re-opens the round-1 F2 provenance guarantee for two files, and leaves the superseded "1,274" string live in the audit record.
   **Fix:** re-run `scripts/record_provenance.py` against the current files so `bytes`, `n_sequences` and `sha256` reflect the 278-sequence and 1,332-sequence files; and correct the two hardcoded role strings in `scripts/record_provenance.py` (lines 77 and 83: "§2 positive control set (276 in-scope)" → 278; "§2 decoy panel (1,274)" → 1,332) so a re-run does not regenerate the stale text. (The descriptive note in `scripts/regen_controls_tsv.py:20`, "the 276 in-scope positives actually searched," is the same slip and should say 278 for consistency, though it is a comment and lower priority.)

One line fixed in round 3 became five of the same class once the provenance file is counted; fixing this row set is the one edit between here and ACCEPT.
