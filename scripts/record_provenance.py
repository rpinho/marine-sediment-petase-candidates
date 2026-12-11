#!/usr/bin/env python3
"""Record every reference database that entered the search in data/PROVENANCE.tsv.

Referee round 1, finding 2. §6 of CRITERIA_FROZEN.md says "the exact database
versions go in data/PROVENANCE.tsv" and §3 says "Nothing enters the search that
is not in that file", but only the metagenome catalogue was recorded. The
novelty reference sets, the hazard reference sets and the two Pfam HMMs all
entered the search and none was recorded, so the novelty claim could not be
audited: a reader could not tell what "UniProt" meant here.

The catalogue rows carry the retrieval time that was logged when they were
downloaded. For the reference files, that time was not logged at download, so
the `retrieved_utc` column carries the file's mtime and `time_source` says
`mtime` rather than `logged`. This is weaker and is labelled as such instead of
being presented as a download timestamp.
"""
import csv, datetime, hashlib, os, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
P = os.path.join(ROOT, "data", "PROVENANCE.tsv")

# Reference files, with the source each was retrieved from and what it is for.
REFS = [
    ("refs/novelty/sprot.faa",
     "https://ftp.uniprot.org/pub/databases/uniprot/current_release/knowledgebase/complete/uniprot_sprot.fasta.gz",
     "novelty reference: UniProtKB/Swiss-Prot (reviewed), whole release"),
    ("refs/novelty/PF12740.faa",
     "https://rest.uniprot.org/uniprotkb/stream?query=xref:pfam-PF12740&format=fasta",
     "novelty reference: all UniProtKB members of PF12740 (PET hydrolase-like), reviewed and unreviewed"),
    ("refs/novelty/PF01083.faa",
     "https://rest.uniprot.org/uniprotkb/stream?query=xref:pfam-PF01083&format=fasta",
     "novelty reference: all UniProtKB members of PF01083 (Cutinase), reviewed and unreviewed"),
    ("refs/novelty/uniprot_ref.faa",
     "local concatenation of sprot.faa + PF12740.faa + PF01083.faa",
     "novelty reference ACTUALLY SEARCHED for the §6.1 UniProt identity ceiling"),
    ("refs/novelty/pazy_all.faa",
     "https://pazy.eu (Next.js RSC payload, parsed by scripts/fetch_pazy.py)",
     "novelty reference: all PAZy plastics-active enzymes, for the §6.2 ceiling"),
    ("refs/novelty/pdb_seqres.txt",
     "https://files.wwpdb.org/pub/pdb/derived_data/pdb_seqres.txt.gz",
     "source for the PDB novelty reference (all chains)"),
    ("refs/novelty/pdb_prot.faa",
     "protein chains extracted from pdb_seqres.txt",
     "novelty reference: PDB protein chains, for the §6.3 ceiling"),
    ("refs/safety/toxin.faa",
     "https://rest.uniprot.org/uniprotkb/stream?query=keyword:KW-0800&format=fasta",
     "hazard reference: UniProt keyword Toxin"),
    ("refs/safety/virulence.faa",
     "https://rest.uniprot.org/uniprotkb/stream?query=keyword:KW-0843&format=fasta",
     "hazard reference: UniProt keyword Virulence"),
    ("refs/safety/amr.faa",
     "https://rest.uniprot.org/uniprotkb/stream?query=keyword:KW-0046&format=fasta",
     "hazard reference: UniProt keyword Antibiotic resistance"),
    ("refs/safety/hazard_ref.faa",
     "local concatenation of toxin.faa + virulence.faa + amr.faa",
     "hazard reference before Amendment 3 filtering"),
    ("refs/safety/hazard_ref_filtered.faa",
     "hazard_ref.faa minus all PF12740/PF01083 members and all PAZy sequences",
     "hazard reference ACTUALLY SEARCHED (Amendment 3)"),
    ("refs/safety/family_ref.faa",
     "local concatenation of PF12740.faa + PF01083.faa + pazy_all.faa",
     "benign target-family reference, for Amendment 3's relative test"),
    ("refs/PF12740.hmm",
     "https://www.ebi.ac.uk/interpro/wwwapi//entry/pfam/PF12740?annotation=hmm",
     "§4 primary profile, used at its curated gathering threshold"),
    ("refs/PF01083.hmm",
     "https://www.ebi.ac.uk/interpro/wwwapi//entry/pfam/PF01083?annotation=hmm",
     "§4 primary profile, used at its curated gathering threshold"),
    ("refs/pazy_petfold.hmm",
     "built here by scripts/build_profiles.sh (MAFFT + hmmbuild) from refs/controls_positive.faa",
     "§4 supplementary in-house profile, used at a bit-score floor of 125.0"),
    ("refs/petase_profiles.hmm",
     "local concatenation of PF12740.hmm + PF01083.hmm + pazy_petfold.hmm",
     "the three profiles as actually passed to hmmsearch"),
    ("refs/controls_positive.faa",
     "derived from PAZy, all sequences MD5-verified against PAZy's own hashes",
     "§2 positive control set (278 in-scope, after Amendment 5.2)"),
    ("refs/negative_controls.faa",
     "UniProt, triad hydrolases verified absent from PAZy",
     "§2 negative control set (5)"),
    ("refs/decoys.faa",
     "UniProt",
     "§2 decoy panel (1,332, after Amendment 5.2)"),
    ("refs/pathogen_watchlist.tsv",
     "US HHS/USDA select agents; WHO bacterial and fungal priority pathogen lists; plant and animal pathogen genera",
     "§8.1 pathogen-genus watchlist (97 genera)"),
    ("refs/struct/6EQE.pdb", "https://files.rcsb.org/download/6EQE.pdb",
     "§7 triad reference: IsPETase, chain A, S160/D206/H237"),
    ("refs/struct/1CEX.pdb", "https://files.rcsb.org/download/1CEX.pdb",
     "§7 triad reference: Fusarium solani cutinase, chain A, S120/D175/H188"),
]

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def seqs(p):
    if not p.endswith((".faa", ".fasta", ".txt")): return ""
    n = 0
    with open(p, errors="replace") as fh:
        for line in fh:
            if line.startswith(">"): n += 1
    return str(n) if n else ""

# keep the existing catalogue rows exactly as they were logged
existing, cols_old = [], []
if os.path.exists(P):
    with open(P) as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        cols_old = rd.fieldnames or []
        existing = list(rd)

cols = ["kind", "name", "file", "url", "retrieved_utc", "time_source",
        "bytes", "n_sequences", "sha256", "role"]
rows = []
for r in existing:
    # Only carry forward real catalogue rows. Re-running this script used to
    # re-ingest its own reference rows as catalogues, because every existing
    # row was mapped to kind=metagenome_catalogue regardless of what it was.
    if r.get("kind") and r["kind"] != "metagenome_catalogue":
        continue
    rows.append(dict(
        kind="metagenome_catalogue",
        name=f"{r.get('biome','')} {r.get('catalogue_version','')}".strip(),
        file=r.get("file", ""), url=r.get("url", ""),
        retrieved_utc=r.get("retrieved_utc", ""), time_source="logged",
        bytes=r.get("bytes", ""), n_sequences="",
        sha256=r.get("sha256", ""),
        role="searched for candidates (§4)",
    ))

missing = []
for rel, url, role in REFS:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        missing.append(rel); continue
    st = os.stat(p)
    rows.append(dict(
        kind="reference",
        name=os.path.basename(rel), file=rel, url=url,
        retrieved_utc=datetime.datetime.fromtimestamp(
            st.st_mtime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        time_source="mtime",
        bytes=str(st.st_size), n_sequences=seqs(p),
        sha256=sha256(p), role=role,
    ))

with open(P, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
    w.writeheader()
    for r in rows: w.writerow(r)

print(f"wrote {P}: {len(rows)} rows "
      f"({sum(1 for r in rows if r['kind']=='metagenome_catalogue')} catalogues, "
      f"{sum(1 for r in rows if r['kind']=='reference')} references)")
if missing:
    print("NOT FOUND (not recorded):")
    for m in missing: print("   ", m)
