import re, pandas as pd
a = pd.read_csv("oa_out/authorships.csv", encoding="utf-8-sig")
a["ids"] = a.inst_ids.fillna("").astype(str).map(lambda s: set(re.findall(r"I\d+", s)))
a["firm"] = a.is_firm.astype(str).str.lower().isin(["1", "1.0", "true"])
def agg(g):
    f = set().union(*g.loc[g.firm, "ids"]) if g.firm.any() else set()
    o = set().union(*g.loc[~g.firm, "ids"]) if (~g.firm).any() else set()
    return pd.Series({"n_ext": len(o - f), "n_firm_inst": len(f)})
r = a.groupby(["work_id", "corp_norm"]).apply(agg).reset_index()
c = pd.read_csv("oa_out/collab_work_features_v3.csv", encoding="utf-8-sig")
m = c.merge(r, on=["work_id", "corp_norm"], how="left")
print("기관 정보 없는 레코드:", int(m.n_ext.isna().sum()), "/", len(m))
m["n_ext"] = m.n_ext.fillna(0)
m["n_inst"] = m.n_ext + 1
print("새 파트너=1인데 외부 기관 0:", int(((m.has_new_partner > 0) & (m.n_ext == 0)).sum()))
print("entry 평균:", m.entry.mean().round(3), "| 새 파트너 평균:", (m.has_new_partner > 0).mean().round(3))
m.to_csv("data/papers.csv", index=False, encoding="utf-8-sig")
