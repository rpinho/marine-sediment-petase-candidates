#!/bin/bash
# Build the search profiles: two curated Pfam HMMs + one in-house supplementary profile.
set -euo pipefail
cd "$(dirname "$0")/.."
for p in PF12740 PF01083; do
  [ -f refs/$p.hmm ] || { curl -sS -L -o refs/$p.hmm.gz \
    "https://www.ebi.ac.uk/interpro/wwwapi/entry/pfam/$p/?annotation=hmm"; gunzip -f refs/$p.hmm.gz; }
done
mafft --maxiterate 1000 --localpair --thread 8 refs/controls_positive.faa > refs/controls_positive.aln
hmmbuild --amino --cpu 8 -n PAZy_PETfold refs/pazy_petfold.hmm refs/controls_positive.aln
cat refs/PF12740.hmm refs/PF01083.hmm refs/pazy_petfold.hmm > refs/petase_profiles.hmm
grep -E '^(NAME|LENG|NSEQ|EFFN)' refs/petase_profiles.hmm
