#!/bin/bash
# Download public MGnify biome protein catalogues (50%-identity representatives),
# resuming until the local size matches the server's Content-Length.
# Records URL, timestamp, size and SHA-256 in data/PROVENANCE.tsv.
set -u
B=https://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes
ROOT=/Volumes/Scratch/home/dev/open-science/bio_dark_matter_petase_1211
P=$ROOT/data/PROVENANCE.tsv
[ -f "$P" ] || printf 'biome\tcatalogue_version\tfile\turl\tretrieved_utc\tbytes\tsha256\n' > "$P"

fetch () {  # $1=url  $2=out
  local url=$1 out=$2 want got try=0
  want=$(curl -sS -I --max-time 60 --retry 5 --retry-all-errors "$url" \
         | awk 'tolower($1)=="content-length:"{print $2}' | tr -d '\r' | tail -1)
  [ -z "$want" ] && { echo "  no content-length for $url"; return 1; }
  echo "  target $want bytes"
  while :; do
    got=$( [ -f "$out" ] && stat -f%z "$out" || echo 0 )
    [ "$got" -ge "$want" ] && { echo "  complete ($got)"; return 0; }
    try=$((try+1)); [ "$try" -gt 60 ] && { echo "  giving up at $got/$want"; return 1; }
    echo "  [$(date -u +%H:%M:%S)] attempt $try from $got/$want"
    curl -sS -L --max-time 1800 --speed-time 120 --speed-limit 10240 \
         -C - -o "$out" "$url" || true
    sleep 5
  done
}

for spec in "marine:v3.0" "marine-sediment:v1.0" "soil:v1.0"; do
  biome=${spec%%:*}; ver=${spec##*:}; f=protein_catalogue-50.tar.gz
  out=$ROOT/data/raw/${biome}_${ver}_${f}; url=$B/$biome/$ver/protein_catalogue/$f
  echo "[$(date -u +%H:%M:%S)] === $biome $ver"
  if fetch "$url" "$out"; then
    grep -q "	${biome}_${ver}" "$P" 2>/dev/null && continue
    sz=$(stat -f%z "$out"); sha=$(shasum -a 256 "$out" | cut -d' ' -f1)
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$biome" "$ver" "${biome}_${ver}_$f" "$url" \
      "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$sz" "$sha" >> "$P"
    echo "[$(date -u +%H:%M:%S)] recorded $biome $sz bytes"
  fi
done
for spec in "marine:v3.0" "marine-sediment:v1.0" "soil:v1.0"; do
  biome=${spec%%:*}; ver=${spec##*:}
  curl -sS -L --retry 8 --retry-all-errors -o "$ROOT/refs/README_${biome}_${ver}.txt" \
    "$B/$biome/$ver/README_${ver}.txt"
  curl -sS -L --retry 8 --retry-all-errors \
    -o "$ROOT/data/raw/${biome}_${ver}_genomes-all_metadata.tsv" \
    "$B/$biome/$ver/genomes-all_metadata.tsv"
done
echo ALL_DONE
