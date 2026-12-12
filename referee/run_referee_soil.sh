#!/bin/bash
# Blind clean-room referee pass.
#
# Runs `claude -p` with an empty identity (clean-room: no personal context, no memory
# of this session) over the frozen criteria, the validation record and the result, using
# referee/REFEREE_PROMPT.md. The referee sees only the repository's own files.
#
# Usage: referee/run_referee.sh [round]
set -euo pipefail
cd "$(dirname "$0")/.."
ROUND=${1:-1}
OUT="referee/soil_round${ROUND}.md"
BUNDLE=$(mktemp -d)

# Assemble exactly what the referee is allowed to see.
for f in CRITERIA_FROZEN.md results/VALIDATION.md results/RESULT_soil.md \
         results/RESULT.md \
         results/soil_candidates_all_FROZEN.tsv results/soil_candidates_top_FROZEN.tsv \
         results/soil_uniref90_novelty.tsv results/uniref90_novelty.tsv \
         refs/controls.tsv refs/fold_references.tsv \
         refs/pathogen_watchlist.tsv refs/PRIOR_WORK.md refs/named_controls_map.tsv \
         results/panel_counts.tsv results/catalogue_sizes.tsv \
         data/PROVENANCE.tsv NOTES.md \
         work/soil_v1.0/fold_triad_FROZEN.tsv work/soil_v1.0/fold_triad.tsv \
         work/soil_v1.0/orf_chimera.tsv work/soil_v1.0/taxonomy.tsv \
         work/soil_v1.0/novelty.tsv work/soil_v1.0/safety_artefact.tsv \
         work/soil_v1.0/plddt.tsv; do
  [ -f "$f" ] && { mkdir -p "$BUNDLE/$(dirname "$f")"; cp "$f" "$BUNDLE/$f"; }
done
mkdir -p "$BUNDLE/scripts"; cp scripts/*.py scripts/*.sh "$BUNDLE/scripts/" 2>/dev/null || true
mkdir -p "$BUNDLE/git"; git log --stat > "$BUNDLE/git/history.txt" 2>/dev/null || true

{
  cat referee/REFEREE_PROMPT_SOIL.md
  echo
  echo "---"
  echo "# THE SUBMISSION"
  echo
  echo "Below is every file you may consider, concatenated. The git history is included"
  echo "so you can check the claimed ordering of freezing, amending and searching."
  echo
  # subshell: this cd must not leak into the rest of the script, or every
  # later relative path (the verdict file, the saved submission) resolves
  # inside the temp bundle and the run writes nothing.
  (
  cd "$BUNDLE"
  find . -type f | sort | while read -r f; do
    echo; echo "=============== FILE: ${f#./} ==============="; echo
    # keep big tables readable but complete enough to audit
    if [ "$(wc -l < "$f")" -gt 400 ]; then head -400 "$f"; echo "[... truncated at 400 lines ...]";
    else cat "$f"; fi
  done
  )
} > "$BUNDLE/submission.txt"

echo "submission: $(wc -l < "$BUNDLE/submission.txt") lines"

if command -v clean-room > /dev/null 2>&1; then
  # stdin IS the submission; it is a regular file, so the process gets EOF and
  # can never block on a terminal (which is what the </dev/null rule is for).
  clean-room -- claude -p --model claude-opus-5-5 --effort high \
    < "$BUNDLE/submission.txt" > "$OUT" 2>"$OUT.err" || true
else
  echo "clean-room not found; running claude -p directly" >&2
  claude -p --model claude-opus-5-5 --effort high \
    < "$BUNDLE/submission.txt" > "$OUT" 2>"$OUT.err" || true
fi

cp "$BUNDLE/submission.txt" "referee/submission_soil_round${ROUND}.txt"
echo "=== verdict ==="
head -1 "$OUT"
echo "full referee report: $OUT"
