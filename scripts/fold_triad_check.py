#!/usr/bin/env python3
"""Apply the frozen §7 fold and catalytic-machinery criteria.

§7.1 fold: Foldseek TM-score >= 0.60 to at least one reference PETase/cutinase
           structure (refs/fold_references.tsv). "TM-score" is read conservatively
           as min(qtmscore, ttmscore), so neither a short query nor a short target
           can inflate it; all three of Foldseek's TM values are recorded.
§7.2 triad, all four conditions, measured after superposing the candidate onto
     IsPETase (PDB 6EQE chain A) using the structurally aligned CA pairs:
       - a SER aligned to and within 3 A of the S160 position, inside a G-x-S-x-G
         nucleophile elbow;
       - an ASP within 4 A of the D206 position;
       - a HIS within 4 A of the H237 position;
       - hydrogen-bonding arrangement: Ser OG - His NE2 <= 4.0 A and
         His ND1 - Asp OD1/OD2 <= 4.0 A.

Reports every measured number so a referee can check each pass or fail.
"""
import argparse, os, re, subprocess, sys, csv
import numpy as np

# Triad references, one per fold sub-family (Amendment 4). The candidate is tested
# against whichever reference it structurally resembles most, at THAT reference's own
# catalytic positions -- a fungal-type cutinase has its triad at different numbers from
# IsPETase, and testing it at IsPETase's positions fails even the solved FsC structure.
TRIAD_REFS = [
    # label                      pdb                       chain ser  asp  his
    ("IsPETase_6EQE",  "refs/struct/6EQE.pdb", "A", 160, 206, 237),
    ("FsC_cutinase_1CEX", "refs/struct/1CEX.pdb", "A", 120, 175, 188),
]
TM_MIN = 0.60
D_SER, D_ASP, D_HIS = 3.0, 4.0, 4.0
HB_MAX = 4.0
PLDDT_MIN = 70.0          # section 7: predicted structures need pLDDT >= 70 over the
                          # catalytic region, measured at the three triad residues and
                          # the +/-2 window around each

AA3 = {'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C','GLN':'Q','GLU':'E','GLY':'G',
       'HIS':'H','ILE':'I','LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P','SER':'S',
       'THR':'T','TRP':'W','TYR':'Y','VAL':'V','MSE':'M'}

def parse_pdb(path, chain=None):
    """-> {resnum: {'name':RES, 'atoms':{atomname: xyz}}} for the first model"""
    res = {}
    for l in open(path):
        if l.startswith("ENDMDL"): break
        if not l.startswith(("ATOM", "HETATM")): continue
        if l.startswith("HETATM") and l[17:20].strip() != "MSE": continue
        ch = l[21]
        if chain and ch != chain: continue
        if l[16] not in (" ", "A"): continue          # altloc
        n = int(l[22:26]); nm = l[17:20].strip()
        at = l[12:16].strip()
        xyz = np.array([float(l[30:38]), float(l[38:46]), float(l[46:54])])
        r = res.setdefault(n, {"name": nm, "atoms": {}})
        r["atoms"].setdefault(at, xyz)
    return res

def seq_of(res):
    nums = sorted(res)
    return nums, "".join(AA3.get(res[n]["name"], "X") for n in nums)

def kabsch(P, Q):
    """rotation+translation taking P onto Q"""
    cp, cq = P.mean(0), Q.mean(0)
    H = (P - cp).T @ (Q - cq)
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1, 1, d])
    R = Vt.T @ D @ U.T
    return R, cq - R @ cp

def foldseek_align(fs, qpdb, tpdb, tmpdir):
    """-> list of (tmscore, qstart, tstart, qaln, taln) rows"""
    out = os.path.join(tmpdir, "aln.tsv")
    cmd = [fs, "easy-search", qpdb, tpdb, out, os.path.join(tmpdir, "fstmp"),
           "--format-output",
           "query,target,alntmscore,qtmscore,ttmscore,qstart,qend,tstart,tend,qaln,taln,lddt,evalue",
           "-e", "1000", "--max-seqs", "1000", "--threads", "4", "-v", "1"]
    subprocess.run(cmd, capture_output=True, text=True)
    rows = []
    if os.path.exists(out):
        for line in open(out):
            f = line.rstrip("\n").split("\t")
            if len(f) < 13: continue
            rows.append(dict(query=f[0], target=f[1], tm=float(f[2]),
                             qtm=float(f[3]), ttm=float(f[4]),
                             qstart=int(f[5]), qend=int(f[6]),
                             tstart=int(f[7]), tend=int(f[8]),
                             qaln=f[9], taln=f[10], lddt=float(f[11]),
                             evalue=float(f[12])))
    return rows

def aligned_pairs(qnums, tnums, qstart, tstart, qaln, taln):
    """map target residue number -> query residue number from the gapped alignment.
    foldseek start coords are 1-based indices into the structure's residue list."""
    qi, ti = qstart - 1, tstart - 1
    m = {}
    for qc, tc in zip(qaln, taln):
        if qc != "-" and tc != "-":
            if qi < len(qnums) and ti < len(tnums):
                m[tnums[ti]] = qnums[qi]
        if qc != "-": qi += 1
        if tc != "-": ti += 1
    return m

ap = argparse.ArgumentParser()
ap.add_argument("pdbdir", help="directory of candidate .pdb files")
ap.add_argument("--foldseek", default="tools/foldseek/bin/foldseek")
ap.add_argument("--folddb", default="work/foldseek/pdb")
ap.add_argument("--foldrefs", default="refs/fold_references.tsv")
ap.add_argument("--tmp", default="work/triad_tmp")
ap.add_argument("--out", required=True)
a = ap.parse_args()
os.makedirs(a.tmp, exist_ok=True)

refset = set()
for i, line in enumerate(open(a.foldrefs)):
    if i == 0: continue
    refset.add(line.split("\t")[0].strip().lower())

REFS = {}
for label, path, chain, rs, rd, rh in TRIAD_REFS:
    rr = parse_pdb(path, chain)
    nums, _ = seq_of(rr)
    for n, want in ((rs, "SER"), (rd, "ASP"), (rh, "HIS")):
        assert rr[n]["name"] == want, f"{label} residue {n} is {rr[n]['name']}, expected {want}"
    REFS[label] = dict(res=rr, nums=nums, path=path,
                       ca={n: rr[n]["atoms"]["CA"] for n in nums if "CA" in rr[n]["atoms"]},
                       ser=rs, asp=rd, his=rh)

cands = sorted(f for f in os.listdir(a.pdbdir) if f.endswith(".pdb"))
rows = []
for fn in cands:
    qpdb = os.path.join(a.pdbdir, fn)
    name = fn[:-4]
    rec = dict(name=name, best_fold_ref="", best_fold_tm=0.0,
               fold_tm_aln="", fold_tm_query="", fold_tm_target="", fold_pass=False,
               mean_plddt="", catalytic_plddt="", plddt_pass="",
               triad_ref="", triad_ref_tm="",
               ser="", asp="", his="", d_ser="", d_asp="", d_his="",
               gxsxg="", motif="", hb_ser_his="", hb_his_asp="",
               triad_pass=False, s7_pass=False, note="")

    # --- §7.1 fold: search the whole PDB, then keep only reference entries
    hits = foldseek_align(a.foldseek, qpdb, a.folddb, a.tmp)
    best = None
    for h in hits:
        pid = h["target"].split("-")[0].split("_")[0].split(".")[0].lower()
        if pid not in refset: continue
        h["tm_cons"] = min(h["qtm"], h["ttm"])      # conservative reading of "TM-score"
        if best is None or h["tm_cons"] > best["tm_cons"]: best = h
    if best:
        rec["best_fold_ref"] = best["target"]
        rec["best_fold_tm"] = round(best["tm_cons"], 3)
        rec["fold_tm_aln"] = round(best["tm"], 3)
        rec["fold_tm_query"] = round(best["qtm"], 3)
        rec["fold_tm_target"] = round(best["ttm"], 3)
        rec["fold_pass"] = best["tm_cons"] >= TM_MIN

    # --- §7.2 triad: align to each family reference, test against the best match
    q = parse_pdb(qpdb)
    qnums, qseq = seq_of(q)
    chosen = None
    for label, R in REFS.items():
        arows = [r for r in foldseek_align(a.foldseek, qpdb, R["path"], a.tmp) if r["tm"] > 0]
        if not arows: continue
        al = max(arows, key=lambda r: r["tm"])
        if chosen is None or al["tm"] > chosen[1]["tm"]:
            chosen = (label, al, R)
    if chosen is None:
        rec["note"] = "no structural alignment to any triad reference"
        rows.append(rec); continue
    label, al, R = chosen
    rec["triad_ref"] = label
    rec["triad_ref_tm"] = round(al["tm"], 3)
    t2q = aligned_pairs(qnums, R["nums"], al["qstart"], al["tstart"], al["qaln"], al["taln"])

    pairs = [(q[qn]["atoms"]["CA"], R["ca"][tn]) for tn, qn in t2q.items()
             if tn in R["ca"] and qn in q and "CA" in q[qn]["atoms"]]
    if len(pairs) < 20:
        rec["note"] = f"only {len(pairs)} aligned CA pairs to {label}"
        rows.append(rec); continue
    P = np.array([p[0] for p in pairs]); Q = np.array([p[1] for p in pairs])
    Rot, t = kabsch(P, Q)
    xf = lambda v: Rot @ v + t

    def check(refnum):
        qn = t2q.get(refnum)
        if qn is None or qn not in q: return None, None, None
        nm = q[qn]["name"]
        if "CA" not in q[qn]["atoms"]: return qn, nm, None
        d = float(np.linalg.norm(xf(q[qn]["atoms"]["CA"]) - R["ca"][refnum]))
        return qn, nm, d

    sn, snm, sd = check(R["ser"])
    an, anm, ad = check(R["asp"])
    hn, hnm, hd = check(R["his"])
    rec["ser"] = f"{snm}{sn}" if sn else ""
    rec["asp"] = f"{anm}{an}" if an else ""
    rec["his"] = f"{hnm}{hn}" if hn else ""
    rec["d_ser"] = round(sd, 2) if sd is not None else ""
    rec["d_asp"] = round(ad, 2) if ad is not None else ""
    rec["d_his"] = round(hd, 2) if hd is not None else ""

    ident_ok = (snm == "SER" and anm == "ASP" and hnm == "HIS")
    dist_ok = (sd is not None and sd <= D_SER and ad is not None and ad <= D_ASP
               and hd is not None and hd <= D_HIS)

    motif_ok = False
    if sn and snm == "SER":
        idx = qnums.index(sn)
        if 2 <= idx < len(qseq) - 2:
            m = qseq[idx-2:idx+3]
            rec["motif"] = m
            motif_ok = bool(re.fullmatch(r"G.S.G", m))
    rec["gxsxg"] = motif_ok

    hb1 = hb2 = None
    if sn and hn and snm == "SER" and hnm == "HIS":
        og = q[sn]["atoms"].get("OG"); ne2 = q[hn]["atoms"].get("NE2")
        if og is not None and ne2 is not None:
            hb1 = float(np.linalg.norm(og - ne2))
    if hn and an and hnm == "HIS" and anm == "ASP":
        nd1 = q[hn]["atoms"].get("ND1")
        ods = [q[an]["atoms"][x] for x in ("OD1", "OD2") if x in q[an]["atoms"]]
        if nd1 is not None and ods:
            hb2 = min(float(np.linalg.norm(nd1 - o)) for o in ods)
    rec["hb_ser_his"] = round(hb1, 2) if hb1 is not None else ""
    rec["hb_his_asp"] = round(hb2, 2) if hb2 is not None else ""
    hb_ok = (hb1 is not None and hb1 <= HB_MAX and hb2 is not None and hb2 <= HB_MAX)

    plddt_ok = True
    pl_path = qpdb + ".plddt.npy"
    if os.path.exists(pl_path):
        pl = np.load(pl_path)
        if float(pl.max()) <= 1.0: pl = pl * 100.0
        rec["mean_plddt"] = round(float(pl.mean()), 1)
        idxs = []
        for rn in (sn, an, hn):
            if rn is None or rn not in q: continue
            i = qnums.index(rn)
            idxs += [j for j in range(i - 2, i + 3) if 0 <= j < len(pl)]
        if idxs:
            cat = float(np.mean([pl[j] for j in sorted(set(idxs))]))
            rec["catalytic_plddt"] = round(cat, 1)
            plddt_ok = cat >= PLDDT_MIN
        else:
            plddt_ok = False
        rec["plddt_pass"] = plddt_ok

    rec["triad_pass"] = bool(ident_ok and dist_ok and motif_ok and hb_ok)
    rec["s7_pass"] = bool(rec["fold_pass"] and rec["triad_pass"] and plddt_ok)
    rows.append(rec)
    print(f"  {name}: TM={rec['best_fold_tm']} ({rec['best_fold_ref']}) "
          f"ref={rec['triad_ref']} triad={rec['ser']}/{rec['asp']}/{rec['his']} "
          f"motif={rec['motif']} hb={rec['hb_ser_his']}/{rec['hb_his_asp']} "
          f"-> §7 {'PASS' if rec['s7_pass'] else 'fail'}", flush=True)

cols = ["name","best_fold_ref","best_fold_tm","fold_tm_aln","fold_tm_query",
        "fold_tm_target","fold_pass","mean_plddt","catalytic_plddt","plddt_pass",
        "triad_ref","triad_ref_tm","ser","asp","his",
        "d_ser","d_asp","d_his","gxsxg","motif","hb_ser_his","hb_his_asp",
        "triad_pass","s7_pass","note"]
with open(a.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
    w.writeheader()
    for r in rows: w.writerow(r)
print(f"wrote {a.out}: {sum(r['s7_pass'] for r in rows)}/{len(rows)} pass §7")
