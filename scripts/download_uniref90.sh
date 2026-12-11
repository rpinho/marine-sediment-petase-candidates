#!/bin/bash
# Download UniRef90 and verify it against UniProt's own published MD5.
#
# Referee round 1, finding 3 / Amendment 5.5: §6.1 as frozen said "< 50% identity to
# any sequence in UniProt/UniRef90", but the search used a 592,743-sequence local
# reference, not UniRef90. That gap was reported as the top outstanding check and is
# closed by this script plus scripts/search_uniref90.sh.
#
# Ricardo approved the download on 2026-12-11. Nothing is uploaded: the candidates are
# searched against a local copy, so no candidate sequence leaves this machine.
set -uo pipefail
cd "$(dirname "$0")/.."
D=data/raw/uniref90
mkdir -p "$D"
URL=https://ftp.uniprot.org/pub/databases/uniprot/uniref/uniref90/uniref90.fasta.gz
OUT=$D/uniref90.fasta.gz

# size and md5 come from UniProt's RELEASE.metalink, fetched alongside the data
WANT_SIZE=$(grep -A2 'name="uniref90.fasta.gz"' "$D/RELEASE.metalink" \
            | grep -oE '<size>[0-9]+' | grep -oE '[0-9]+' | head -1)
WANT_MD5=$(grep -A4 'name="uniref90.fasta.gz"' "$D/RELEASE.metalink" \
           | grep -oE 'md5">[0-9a-f]+' | grep -oE '[0-9a-f]{32}' | head -1)
echo "target: $WANT_SIZE bytes, md5 $WANT_MD5"

for attempt in $(seq 1 200); do
  have=$(stat -f%z "$OUT" 2>/dev/null || echo 0)
  if [ "$have" -ge "$WANT_SIZE" ]; then break; fi
  echo "attempt $attempt: have $have / $WANT_SIZE"
  curl -sS -L --max-time 3600 --speed-time 120 --speed-limit 10240 \
       -C - -o "$OUT" "$URL" || true
done

have=$(stat -f%z "$OUT" 2>/dev/null || echo 0)
if [ "$have" -ne "$WANT_SIZE" ]; then
  echo "SIZE MISMATCH: have $have, want $WANT_SIZE" >&2
  exit 1
fi
echo "size ok; computing md5 (this reads 33 GB, give it a few minutes)"
GOT_MD5=$(md5 -q "$OUT")
echo "got md5 $GOT_MD5"
if [ "$GOT_MD5" != "$WANT_MD5" ]; then
  echo "MD5 MISMATCH" >&2
  exit 1
fi
echo "VERIFIED against UniProt's published MD5"
sha=$(shasum -a 256 "$OUT" | awk '{print $1}')
echo "sha256 $sha"
printf 'uniref90.fasta.gz\t%s\t%s\t%s\t%s\n' "$URL" "$have" "$GOT_MD5" "$sha" \
  > "$D/VERIFIED.tsv"
echo "wrote $D/VERIFIED.tsv"
