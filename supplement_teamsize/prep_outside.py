"""
Build paper-level data for the comparison (ranks 1-40) and holdout (41-80) samples
from the OpenAlex caches, using the same definitions as '(10) 종합분석.txt':
  entry  = paper in the block where the firm-group first shows the topic (block > first block)
  nw_any = paper has a partner institution absent from all earlier blocks (block > first block)
  ln_n   = log(# papers of the firm-group in the block)
Adds n_authors (len of author list) and n_inst (= external institutions + 1).
Output: data/papers_all.csv (cohort + comparison + holdout, blocks >= 1)

Run from ~/Research/Japanese_GX :  python prep_outside.py
"""
import json, glob, os, sys
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

YMIN, BLK, YLAST, B0 = 2006, 5, 2024, 0
FIRMS = "oa_out/final/outside_firms_final.csv"
WORKS_V2 = "oa_out/final/outside_firm_works_v2.csv"   # saved comparison records (check)
CACHE = {"comparison": "oa_out/outside_works_cache_v2.jsonl",
         "holdout": "oa_out/outside_works_cache_holdout.jsonl"}
EXPECT = {"comparison": 9633, "holdout": 3678}          # records stated in Table 2


def find_prereg():
    hits = glob.glob(os.path.expanduser("~/Research/**/PREREG_holdout_v1.json"), recursive=True)
    if not hits:
        sys.exit("PREREG_holdout_v1.json not found. Find it with: find ~/Research -name 'PREREG*'")
    return hits[0]


def load_cache(path):
    seen = {}
    for line in open(path, encoding="utf-8"):
        try:
            r = json.loads(line)
            seen[r["id"]] = r
        except Exception:
            pass
    return seen


def build(seen, inst2g, ids):
    rows = []
    for w, r in seen.items():
        au, y, t = r.get("au"), r.get("year"), r.get("topic")
        if not au or t is None or y is None or y < YMIN or y > YLAST:
            continue
        for g in {inst2g[i] for a in au for i in a[1] if i in inst2g}:
            own = ids[g]
            others = {i for a in au for i in a[1] if i not in own}
            rows.append(dict(w=w, firm=g, year=int(y), blk=(int(y) - YMIN) // BLK, topic=str(t),
                             partners=others, n_authors=len(au), n_ext=len(others)))
    return pd.DataFrame(rows)


def add_entry_nw(df):
    df = df.sort_values(["firm", "year", "w"]).reset_index(drop=True).copy()
    nw = np.zeros(len(df), dtype=int); npn = np.zeros(len(df), dtype=int)
    for firm, g in df.groupby("firm"):
        hist = set()
        for b in sorted(g.blk.unique()):
            idx = g.index[g.blk == b]
            if b > B0:
                for i in idx:
                    npn[i] = len(df.partners.iat[i] - hist); nw[i] = int(npn[i] > 0)
            for i in idx:
                hist |= df.partners.iat[i]
    df["nw_any"] = nw; df["np_n"] = npn
    ft = df.groupby(["firm", "topic"]).blk.min().to_dict()
    df["entry"] = [int(ft[(f, t)] == b and b > B0) for f, t, b in zip(df.firm, df.topic, df.blk)]
    df["ln_n"] = np.log(df.groupby(["firm", "blk"]).w.transform("size"))
    return df


def quick_m0(d, label):
    q = d[d.blk > B0].copy()
    q["fc"] = pd.factorize(q.firm)[0]
    try:
        m = smf.logit("entry ~ nw_any + ln_n + C(blk)", q).fit(
            disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": q.fc})
        b, ci = m.params["nw_any"], m.conf_int().loc["nw_any"]
        print(f"  [{label}] M0 OR = {np.exp(b):.3f} [{np.exp(ci[0]):.3f}, {np.exp(ci[1]):.3f}] "
              f"| papers {len(q)}, entries {int(q.entry.sum())}")
    except Exception as e:
        print(f"  [{label}] M0 failed: {e}")


def main():
    firms = pd.read_csv(FIRMS, encoding="utf-8-sig")
    firms = firms[~firms["제외"].astype(str).str.lower().isin(["true", "1"])]
    ext_groups = set(pd.read_csv(WORKS_V2, encoding="utf-8-sig")["firm"].astype(str))
    pre = json.load(open(find_prereg(), encoding="utf-8"))
    hold_groups = set(map(str, pre["holdout_groups"]))
    all_groups = set(firms["기업군"].astype(str))
    print("comparison groups:", len(ext_groups), "| in firm table:", len(ext_groups & all_groups))
    print("holdout groups   :", len(hold_groups), "| in firm table:", len(hold_groups & all_groups))
    print("  not found (comparison):", sorted(ext_groups - all_groups)[:10])
    print("  not found (holdout)   :", sorted(hold_groups - all_groups)[:10])

    out = []
    for name, groups in [("comparison", ext_groups), ("holdout", hold_groups)]:
        f = firms[firms["기업군"].astype(str).isin(groups)]
        inst2g = dict(zip(f.inst, f["기업군"].astype(str)))
        if name == "holdout": inst2g["I4210112703"] = "Nissan Chemical Corporation"
        ids = {g: set(f[f["기업군"].astype(str) == g].inst) for g in groups}
        if name == "holdout": ids["Nissan Chemical Corporation"] = {"I4210112703"}
        seen = load_cache(CACHE[name])
        d = add_entry_nw(build(seen, inst2g, ids))
        print(f"\n{name}: cache papers {len(seen)} -> records {len(d)} (Table 2: {EXPECT[name]}), "
              f"groups {d.firm.nunique()}")
        quick_m0(d, name)
        d = d[d.blk > B0].copy()
        d["sample"] = name
        out.append(d.assign(n_inst=d.n_ext + 1)[
            ["firm", "w", "blk", "entry", "nw_any", "np_n", "n_authors", "n_inst", "sample"]])

    out = pd.concat(out, ignore_index=True).rename(
        columns={"firm": "corp_norm", "nw_any": "has_new_partner"})
    coh = pd.read_csv("data/papers_blk1plus.csv", encoding="utf-8-sig")
    coh = coh.rename(columns={"work_id": "w"})[
        ["corp_norm", "w", "blk", "entry", "has_new_partner", "n_authors", "n_inst"]].assign(sample="cohort")
    coh["has_new_partner"] = (coh.has_new_partner > 0).astype(int)
    allp = pd.concat([coh, out], ignore_index=True)
    os.makedirs("data", exist_ok=True)
    allp.to_csv("data/papers_all.csv", index=False, encoding="utf-8-sig")
    print("\nSaved data/papers_all.csv:", allp.groupby("sample").size().to_dict())


if __name__ == "__main__":
    main()
