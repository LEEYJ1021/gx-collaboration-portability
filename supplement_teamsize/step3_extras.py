"""Step 3: (1) leave-one-firm-out, (2) cross-sample homogeneity Wald test,
(3) institution-matching audit sheet / summary.
Usage: python step3_extras.py lofo | homog | audit_make | audit_sum"""
import sys, re, numpy as np, pandas as pd, statsmodels.formula.api as smf
OUT = "step3_out/"

def load():
    d = pd.read_csv("data/papers_all.csv", encoding="utf-8-sig")
    d = d.rename(columns={"corp_norm": "firm", "has_new_partner": "nw"})
    d["nw"] = (d.nw > 0).astype(int)
    d["ln_n"] = np.log(d.groupby(["sample", "firm", "blk"])["entry"].transform("size"))
    d["ln_auth"] = np.log(d.n_authors.clip(lower=1))
    d["ln_inst"] = np.log(d.n_inst.clip(lower=1))
    return d

def fit(d, extra=""):
    d = d.copy(); d["g"] = pd.factorize(d["sample"] + "|" + d.firm.astype(str))[0]
    f = "entry ~ nw + ln_n + C(blk)" + extra
    m = smf.logit(f, d).fit(disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": d.g})
    ci = m.conf_int().loc["nw"]
    return np.exp(m.params["nw"]), np.exp(ci[0]), np.exp(ci[1]), m

def lofo():
    d = load(); rows = []
    for s in ["holdout", "comparison", "cohort"]:
        x = d[d["sample"] == s]
        for lab, ex, y in [("M0", "", x), ("M1 +ln(authors)", " + ln_auth", x),
                           ("M5 external-inst papers +both", " + ln_auth + ln_inst", x[x.n_inst >= 2])]:
            o, l, h, _ = fit(y, ex)
            rows.append(dict(sample=s, model=lab, dropped="(none)", n=len(y), OR=o, lo=l, hi=h))
            for f in sorted(y.firm.unique()):
                z = y[y.firm != f]
                try:
                    o, l, h, _ = fit(z, ex)
                    rows.append(dict(sample=s, model=lab, dropped=f, n=len(z), OR=o, lo=l, hi=h))
                except Exception as e:
                    rows.append(dict(sample=s, model=lab, dropped=f, n=len(z), OR=np.nan, lo=np.nan, hi=np.nan))
    r = pd.DataFrame(rows); r.to_csv(OUT + "lofo_all.csv", index=False, encoding="utf-8-sig")
    print("\n[Leave-one-firm-out summary]")
    for (s, lab), g in r.groupby(["sample", "model"], sort=False):
        full = g[g.dropped == "(none)"].iloc[0]; k = g[g.dropped != "(none)"].dropna(subset=["OR"])
        lo_i, hi_i = k.OR.idxmin(), k.OR.idxmax()
        print(f"{s:10s} {lab:32s} full {full.OR:.2f} [{full.lo:.2f},{full.hi:.2f}] | "
              f"OR range {k.OR.min():.2f}({k.loc[lo_i,'dropped']}) - {k.OR.max():.2f}({k.loc[hi_i,'dropped']}) | "
              f"lowest CI lower bound {k.lo.min():.2f} | drops with lower bound<=1: {(k.lo<=1).sum()}/{len(k)}")

def homog():
    d = load(); d["hold"] = (d["sample"] == "holdout").astype(int); d["comp"] = (d["sample"] == "comparison").astype(int)
    d["nw_c"] = d.nw * d.comp; d["nw_h"] = d.nw * d.hold
    d["g"] = pd.factorize(d["sample"] + "|" + d.firm.astype(str))[0]
    print("\n[Cross-sample homogeneity of new-partner OR] (cohort entry = v1 definition in this file)")
    for lab, ex, sub in [("M0", "", d), ("M1 +ln(authors)", " + ln_auth", d),
                         ("M5 external-inst papers +both", " + ln_auth + ln_inst", d[d.n_inst >= 2])]:
        m = smf.logit("entry ~ nw + nw_c + nw_h + hold + comp + ln_n + C(blk)" + ex, sub).fit(
            disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": sub.g})
        w3 = m.wald_test("nw_c = 0, nw_h = 0", scalar=True)
        s2 = sub[sub["sample"] != "cohort"].copy(); s2["g"] = pd.factorize(s2["sample"] + "|" + s2.firm)[0]
        m2 = smf.logit("entry ~ nw + nw_h + hold + ln_n + C(blk)" + ex, s2).fit(
            disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": s2.g})
        print(f"{lab:32s} 3-sample Wald p = {float(w3.pvalue):.3f} | comparison vs holdout interaction p = {m2.pvalues['nw_h']:.3f} "
              f"(log-OR diff {m2.params['nw_h']:+.2f})")
    print("p > 0.05 means 'no evidence of difference', not equivalence.")

def audit_make():
    a = pd.read_csv("oa_out/authorships.csv", encoding="utf-8-sig")
    a = a[a.is_firm.astype(str).str.lower().isin(["1", "1.0", "true"])]
    u = a.drop_duplicates(["corp_norm", "inst_ids"]).copy()
    c = u.sample(min(100, len(u)), random_state=1)[["corp_norm", "inst_ids", "inst_names", "work_id"]]
    c.insert(0, "frame", "cohort"); c["verdict(O/X)"] = ""; c["note"] = ""
    f = pd.read_csv("oa_out/final/outside_firms_final.csv", encoding="utf-8-sig")
    o = f.sample(min(60, len(f)), random_state=1).copy()
    o.insert(0, "frame", "outside"); o["verdict(O/X)"] = ""; o["note"] = ""
    c.to_csv(OUT + "audit_cohort.csv", index=False, encoding="utf-8-sig")
    o.to_csv(OUT + "audit_outside.csv", index=False, encoding="utf-8-sig")
    print("made", OUT + "audit_cohort.csv", len(c), "|", OUT + "audit_outside.csv", len(o))
    print("outside columns:", list(f.columns))

def audit_sum():
    from statsmodels.stats.proportion import proportion_confint
    for fn in ["audit_cohort.csv", "audit_outside.csv"]:
        t = pd.read_csv(OUT + fn, encoding="utf-8-sig"); v = t["verdict(O/X)"].astype(str).str.upper().str.strip()
        v = v[v.isin(["O", "X"])]
        if len(v) == 0: print(fn, "no verdicts filled"); continue
        k = int((v == "X").sum()); lo, hi = proportion_confint(k, len(v), method="wilson")
        print(f"{fn}: checked {len(v)}, mismatches {k} ({k/len(v):.1%}; Wilson 95% CI {lo:.1%}-{hi:.1%})")

if __name__ == "__main__":
    {"lofo": lofo, "homog": homog, "audit_make": audit_make, "audit_sum": audit_sum}[sys.argv[1]]()
