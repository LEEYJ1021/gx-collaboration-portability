import json, glob, os, numpy as np, pandas as pd
from statsmodels.stats.proportion import proportion_confint
OUT = "submit_out/"
d = pd.read_csv("data/papers_all.csv", encoding="utf-8-sig")
print("columns:", list(d.columns))
print(d["sample"].value_counts().to_string())
print("\nhas_new_partner value counts by sample:")
print(d.groupby("sample").has_new_partner.value_counts().unstack(fill_value=0).to_string())

# 1) analysis N by sample
res = {}
print("\n[Analysis samples]")
for s, g in d.groupby("sample"):
    res[s] = dict(papers=int(len(g)), entries=int(g.entry.sum()), groups=int(g.corp_norm.nunique()),
                  entry_rate=float(g.entry.mean()))
    print(s, res[s])

# 2) which holdout / comparison groups are absent from the analysis
p = glob.glob(os.path.expanduser("~/Research/**/PREREG_holdout_v1.json"), recursive=True)[0]
hold = json.load(open(p, encoding="utf-8"))["holdout_groups"]
inan = set(d[d["sample"] == "holdout"].corp_norm.astype(str))
print("\n[Holdout groups in stored list but absent from analysis file]:", [g for g in hold if g not in inan])
print("[Groups in analysis file but not in stored list]:", sorted(inan - set(hold)))
for s in ["holdout", "comparison"]:
    c = d[d["sample"] == s].groupby("corp_norm").agg(n=("entry", "size"), entries=("entry", "sum"))
    print(f"\n{s}: groups with zero entries:", int((c.entries == 0).sum()), "| smallest n:", c.n.nsmallest(3).to_dict())

# 3) entry rate by number of new partners
col = next((c for c in ["n_new_partners", "n_np", "np", "n_new"] if c in d.columns), None)
if col is None and d.has_new_partner.max() > 1:
    col = "has_new_partner"
print("\nnew-partner count column:", col)
if col is None:
    d["npc"] = (d.has_new_partner > 0).astype(int)
    print("No count column: using 0/1 only. Tell me the column names above.")
else:
    d["npc"] = d[col].clip(upper=3).astype(int)
rows = []
for s, g in d.groupby("sample"):
    for k, h in g.groupby("npc"):
        lo, hi = proportion_confint(int(h.entry.sum()), len(h), method="wilson")
        rows.append(dict(sample=s, np=int(k), n=len(h), entries=int(h.entry.sum()),
                         rate=100*h.entry.mean(), lo=100*lo, hi=100*hi))
r = pd.DataFrame(rows); print("\n[Entry rate by #new partners (%)]"); print(r.round(1).to_string(index=False))
print("Holdout should be about 7.6, 17.2, 22.6, 26.9 (Section 5.1).")
r.to_csv(OUT + "rate_by_np.csv", index=False)

# 4) like-for-like ORs from the stored holdout file
b = pd.read_csv("oa_out/final/B_holdout_results.csv", encoding="utf-8-sig")
print("\n[H3 rows in B_holdout_results.csv]"); print(b[b["가설"] == "H3"].to_string(index=False))
json.dump(res, open(OUT + "numbers.json", "w"), indent=1)


# 3) entry rate by number of new partners
col = next((c for c in ["n_new_partners", "n_np", "np", "n_new"] if c in d.columns), None)
print("\nnew-partner count column:", col)
if col is None:
    d["npc"] = (d.has_new_partner > 0).astype(int)
    print("No count column: using 0/1 only. Tell me the column names above.")
else:
    d["npc"] = d[col].clip(upper=3).astype(int)
rows = []
for s, g in d.groupby("sample"):
    for k, h in g.groupby("npc"):
        lo, hi = proportion_confint(int(h.entry.sum()), len(h), method="wilson")
        rows.append(dict(sample=s, np=int(k), n=len(h), entries=int(h.entry.sum()),
                         rate=100*h.entry.mean(), lo=100*lo, hi=100*hi))
r = pd.DataFrame(rows); print("\n[Entry rate by #new partners (%)]"); print(r.round(1).to_string(index=False))
print("Holdout should be about 7.6, 17.2, 22.6, 26.9 (Section 5.1).")
r.to_csv(OUT + "rate_by_np.csv", index=False)

# 4) like-for-like ORs from the stored holdout file
b = pd.read_csv("oa_out/final/B_holdout_results.csv", encoding="utf-8-sig")
print("\n[H3 rows in B_holdout_results.csv]"); print(b[b["가설"] == "H3"].to_string(index=False))
json.dump(res, open(OUT + "numbers.json", "w"), indent=1)
