import pandas as pd
from statsmodels.stats.proportion import proportion_confint
d = pd.read_csv("data/papers_all.csv", encoding="utf-8-sig")
print("columns:", list(d.columns))
rows = []
for s in ["comparison", "holdout"]:
    g = d[d["sample"] == s].copy()
    print(s, "agreement np_n>0 vs has_new_partner:", ((g.np_n > 0) == (g.has_new_partner > 0)).mean())
    g["np3"] = g.np_n.clip(upper=3).astype(int)
    for k, h in g.groupby("np3"):
        lo, hi = proportion_confint(int(h.entry.sum()), len(h), method="wilson")
        rows.append(dict(sample=s, np=int(k), n=len(h), entries=int(h.entry.sum()),
                         rate=100*h.entry.mean(), lo=100*lo, hi=100*hi))
r = pd.DataFrame(rows)
print(r.round(1).to_string(index=False))
r.to_csv("submit_out/rate_by_np_outside.csv", index=False)
