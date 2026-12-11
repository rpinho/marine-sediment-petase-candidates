#!/bin/bash
# Search all 11 survivors against a local UniRef90 and report the real
# nearest-neighbour identity, closing the §6.1 / Amendment 5.5 caveat.
#
# Nothing leaves this machine: UniRef90 is downloaded here and the candidates are
# searched locally.
#
# Tool note. §6 measured identity with MMseqs2 (`search -s 7.5`, then convertalis).
# A 125.7-million-cluster database is searched here with DIAMOND instead, because
# building and indexing an MMseqs2 database of that size on this machine is not
# practical. To make the two scales comparable rather than just asserting they are,
# the script also runs DIAMOND with identical settings against the ORIGINAL
# 592,743-sequence reference, so the DIAMOND-vs-MMseqs2 difference can be read
# directly off the same sequences. Both tables are written.
#
# Coverage is computed the way scripts/novelty_filter.py computes it:
#   cov_short = alnlen / min(qlen, slen)
# so the §6.1 rule (identity measured over >= 70% of the shorter sequence) applies
# unchanged.
set -euo pipefail
cd "$(dirname "$0")/.."
D=data/raw/uniref90
W=work/uniref90
mkdir -p "$W"
Q=work/marine-sediment_v1.0/survivors.faa
THREADS=${THREADS:-8}

if [ ! -s "$D/VERIFIED.tsv" ]; then
  echo "refusing to search: $D/VERIFIED.tsv missing, so the download is unverified" >&2
  exit 1
fi

FMT="qseqid sseqid pident length qlen slen evalue bitscore stitle"

if [ ! -s "$W/uniref90.dmnd" ]; then
  echo "building DIAMOND db (long)"
  diamond makedb --in "$D/uniref90.fasta.gz" -d "$W/uniref90" \
    --threads "$THREADS" 2>&1 | tail -3
fi

echo "searching 11 survivors against UniRef90"
diamond blastp -q "$Q" -d "$W/uniref90" -o "$W/uniref90.m8" \
  --ultra-sensitive --max-target-seqs 25 --evalue 1e-3 \
  --threads "$THREADS" --outfmt 6 $FMT 2>&1 | tail -3

echo "control: same tool and settings against the original 592,743-seq reference"
if [ ! -s "$W/uniprot_ref.dmnd" ]; then
  diamond makedb --in refs/novelty/uniprot_ref.faa -d "$W/uniprot_ref" \
    --threads "$THREADS" 2>&1 | tail -2
fi
diamond blastp -q "$Q" -d "$W/uniprot_ref" -o "$W/uniprot_ref_diamond.m8" \
  --ultra-sensitive --max-target-seqs 25 --evalue 1e-3 \
  --threads "$THREADS" --outfmt 6 $FMT 2>&1 | tail -2

echo "done: $W/uniref90.m8 and $W/uniprot_ref_diamond.m8"
