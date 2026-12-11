#!/usr/bin/env python3
"""Scrape PAZy (https://pazy.eu) enzyme records: name, organism, substrates,
UniProt accession, amino-acid sequence and the site's own sequence MD5.
Source: Feuerriegel et al., Nucleic Acids Research 2026, doi:10.1093/nar/gkag1026.
Used here only to define POSITIVE CONTROLS and an exclusion set for negatives.
Records are parsed by brace-matching real JSON objects, not by regex windows."""
import json, re, subprocess, sys, time, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get(url):
    return subprocess.run(["curl","-sS","-L","--max-time","90","--retry","4",
        "--retry-all-errors","-A","pazy-control-fetch/1.0","--", url],
        capture_output=True, text=True, errors="replace").stdout

def payload(html):
    ch = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', html, re.S)
    if not ch: return html
    try: return json.loads('"' + "".join(ch) + '"')
    except Exception: return "".join(ch).replace('\\"','"')

def objects_with(txt, key):
    """Yield parsed JSON objects that directly contain `key`, by walking back to
    the object's opening brace and forward to its matching close brace."""
    out = []
    for m in re.finditer(re.escape('"%s":' % key), txt):
        # walk back to the opening brace of this object
        depth, i = 0, m.start()
        start = None
        while i >= 0:
            c = txt[i]
            if c == '}': depth += 1
            elif c == '{':
                if depth == 0: start = i; break
                depth -= 1
            i -= 1
        if start is None: continue
        # walk forward to matching close
        depth, j = 0, start
        end = None
        instr, esc = False, False
        while j < len(txt):
            c = txt[j]
            if instr:
                if esc: esc = False
                elif c == '\\': esc = True
                elif c == '"': instr = False
            else:
                if c == '"': instr = True
                elif c == '{': depth += 1
                elif c == '}':
                    depth -= 1
                    if depth == 0: end = j + 1; break
            j += 1
        if end is None: continue
        try: out.append(json.loads(txt[start:end]))
        except Exception: pass
    return out

def scrape(path, label):
    recs = {}
    off = 0
    while off <= 1200:
        txt = payload(get(f"https://pazy.eu/{path}?limit=50&offset={off}"))
        objs = objects_with(txt, "amino_acid_sequence")
        new = 0
        for o in objs:
            seq = (o.get("amino_acid_sequence") or "").strip().upper()
            key = o.get("uniprot_accession") or ("MD5:" + (o.get("sequence_md5") or
                   hashlib.md5(seq.encode()).hexdigest()))
            if not seq or key in recs: continue
            recs[key] = {
                "key": key,
                "uniprot": o.get("uniprot_accession") or "",
                "pazy_id": o.get("id"),
                "name": o.get("name") or "",
                "organism": (o.get("organism") or {}).get("scientific_name",""),
                "domain": (o.get("organism") or {}).get("domain",""),
                "substrates": sorted({s.get("abbreviation") or s.get("name","")
                                      for s in (o.get("substrates") or [])}),
                "verified": o.get("verified"),
                "sequence": seq,
                "seq_len": o.get("sequence_length") or len(seq),
                "pazy_md5": o.get("sequence_md5") or "",
                "md5_ok": (o.get("sequence_md5") or "") ==
                           hashlib.md5(seq.encode()).hexdigest(),
            }
            new += 1
        print(f"  [{label}] offset {off}: +{new} (unique {len(recs)})", file=sys.stderr)
        off += 50
        if new == 0 and off > 100: break
        time.sleep(0.8)
    return recs

pet = scrape("plastics/pet", "PET")
allp = scrape("proteins", "ALL")
os.makedirs(f"{ROOT}/refs", exist_ok=True)
json.dump(pet,  open(f"{ROOT}/refs/pazy_pet_raw.json","w"),  indent=1, sort_keys=True)
json.dump(allp, open(f"{ROOT}/refs/pazy_all_raw.json","w"), indent=1, sort_keys=True)

with open(f"{ROOT}/refs/pazy_pet_entries.tsv","w") as f:
    f.write("pazy_id\tuniprot\tname\torganism\tdomain\tsubstrates\tverified\tseq_len\tmd5_ok\n")
    for k,r in sorted(pet.items(), key=lambda x: (x[1]["pazy_id"] or 0)):
        f.write(f"{r['pazy_id']}\t{r['uniprot']}\t{r['name']}\t{r['organism']}\t"
                f"{r['domain']}\t{','.join(r['substrates'])}\t{r['verified']}\t"
                f"{r['seq_len']}\t{r['md5_ok']}\n")
with open(f"{ROOT}/refs/pazy_pet_controls.faa","w") as f:
    for k,r in sorted(pet.items(), key=lambda x: (x[1]["pazy_id"] or 0)):
        tag = r["uniprot"] or f"PAZy{r['pazy_id']}"
        f.write(f">{tag} pazy_id={r['pazy_id']} name={r['name'].replace(' ','_')} "
                f"org={r['organism'].replace(' ','_')} subs={','.join(r['substrates'])}\n"
                f"{r['sequence']}\n")
print(f"\nPET entries with sequence: {len(pet)}   (md5 verified: "
      f"{sum(1 for r in pet.values() if r['md5_ok'])})", file=sys.stderr)
print(f"ALL-plastic entries with sequence: {len(allp)}", file=sys.stderr)
