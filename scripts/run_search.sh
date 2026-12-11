#!/bin/bash
# Stages 1-3 of the frozen pipeline for one MGnify biome protein catalogue:
#   §4 HMM profile search  ->  §5 MMseqs2 clustering  ->  §6 novelty filter
# Usage: scripts/run_search.sh <biome_tag>      e.g. marine-sediment_v1.0
# Thresholds live in CRITERIA_FROZEN.md and scripts/hmm_filter.py. Nothing here
# selects or ranks on anything but those thresholds.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$PWD
TAG=${1:?usage: run_search.sh <biome_tag>}
THREADS=${THREADS:-16}
W=work/$TAG
mkdir -p "$W" "results"

ARCH=data/raw/${TAG}_protein_catalogue-50.tar.gz
[ -f "$ARCH" ] || { echo "missing $ARCH"; exit 1; }

echo "[$(date -u +%H:%M:%S)] === $TAG"

# ---- unpack (untrusted archive: its own empty directory, nothing executed from it)
if [ ! -s "$W/catalogue.faa" ]; then
  rm -rf "$W/unpack"; mkdir -p "$W/unpack"
  echo "[$(date -u +%H:%M:%S)] unpacking"
  tar xzf "$ARCH" -C "$W/unpack"
  find "$W/unpack" -type f \( -name '*.faa' -o -name '*.fa' -o -name '*.fasta' \) \
    -print0 | xargs -0 cat > "$W/catalogue.faa"
  [ -s "$W/catalogue.faa" ] || { echo "no protein FASTA inside $ARCH"; \
    find "$W/unpack" -maxdepth 3 | head -30; exit 1; }
fi
NSEQ=$(grep -c '^>' "$W/catalogue.faa")
echo "[$(date -u +%H:%M:%S)] catalogue: $NSEQ sequences"
echo -e "${TAG}\t${NSEQ}" >> results/catalogue_sizes.tsv

# ---- §4 profile search (fixed -Z so E-values are database-size independent)
if [ ! -s "$W/hits.domtbl" ]; then
  echo "[$(date -u +%H:%M:%S)] hmmsearch (3 profiles, $THREADS threads)"
  hmmsearch --cpu "$THREADS" -Z 1000000 --domZ 1000000 -E 1000 --domE 1000 \
    --domtblout "$W/hits.domtbl" refs/petase_profiles.hmm "$W/catalogue.faa" \
    > "$W/hmmsearch.log"
fi
python3 -I scripts/hmm_filter.py "$W/hits.domtbl" --tsv "$W/hmm_pass.tsv" > "$W/hmm_pass.ids"
NHMM=$(wc -l < "$W/hmm_pass.ids" | tr -d ' ')
echo "[$(date -u +%H:%M:%S)] §4 passing: $NHMM"
[ "$NHMM" -eq 0 ] && { echo "no §4 hits in $TAG"; exit 0; }

seqkit grep -f "$W/hmm_pass.ids" "$W/catalogue.faa" | seqkit seq -w 0 > "$W/hmm_pass.faa"

# ---- §5 clustering at 90% identity / 80% coverage, one representative per cluster
if [ ! -s "$W/clu_rep_seq.fasta" ]; then
  echo "[$(date -u +%H:%M:%S)] mmseqs easy-cluster"
  mmseqs easy-cluster "$W/hmm_pass.faa" "$W/clu" "$W/mmtmp" \
    --min-seq-id 0.9 -c 0.8 --cov-mode 0 --threads "$THREADS" > "$W/cluster.log" 2>&1
fi
NREP=$(grep -c '^>' "$W/clu_rep_seq.fasta")
echo "[$(date -u +%H:%M:%S)] §5 cluster representatives: $NREP"

# ---- §6 novelty: identity to UniProt-side reference, to PAZy, and to the PDB
mmseqs createdb "$W/clu_rep_seq.fasta" "$W/repdb" > /dev/null 2>&1
for REF in uniprot_ref pazy_all pdb_prot; do
  if [ ! -s "$W/nov_${REF}.m8" ]; then
    echo "[$(date -u +%H:%M:%S)] novelty search vs $REF"
    mmseqs search "$W/repdb" "work/mmdb/$REF" "$W/res_$REF" "$W/nvtmp_$REF" \
      -s 7.5 --max-seqs 1000 -e 1e-3 --threads "$THREADS" > "$W/nov_$REF.log" 2>&1
    mmseqs convertalis "$W/repdb" "work/mmdb/$REF" "$W/res_$REF" "$W/nov_${REF}.m8" \
      --format-output "query,target,fident,alnlen,qlen,tlen,qcov,tcov,evalue,bits" \
      --threads "$THREADS" > /dev/null 2>&1
  fi
  echo "    $REF: $(wc -l < "$W/nov_${REF}.m8" | tr -d ' ') alignments"
done

echo "[$(date -u +%H:%M:%S)] === $TAG stages 4-6 searches done"
