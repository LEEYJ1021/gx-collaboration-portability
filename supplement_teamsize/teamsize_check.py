"""
Team-size control check for the new-partner -> new-topic-entry association (P3 / RQ1).

Usage:
    python teamsize_check.py inspect     # list columns of the data file
    python teamsize_check.py analyze     # run all models, write teamsize_out/results.csv

Edit CFG below after running `inspect`. The unit is one paper x firm record.
"""
import sys, os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

# ------------------------------------------------------------------ CONFIG
CFG = dict(
    data="data/papers_all.csv",      # paper x firm records (CSV, UTF-8)
    firm="corp_norm",                 # firm / firm-group id
    block="blk",               # 5-year block (ordered; first block = earliest)
    entry="entry",               # 1 if paper enters a topic new to the firm
    newp="has_new_partner",          # 1 if >=1 institution new to the firm
    n_auth="n_authors",          # number of authors on the paper
    n_inst="n_inst",     # number of distinct institutions on the paper
    sample="sample",                 # column naming the sample (cohort/comparison/holdout) or None
    min_inst_external=2,         # n_inst value from which a paper has >=1 external institution
                                 # (2 if n_inst counts the focal firm; 1 if it counts only partners)
    n_perm=2000,
    seed=0,
)
OUT = "teamsize_out"
# ------------------------------------------------------------------


def load():
    df = pd.read_csv(CFG["data"], encoding="utf-8-sig")
    need = [CFG[k] for k in ("firm", "block", "entry", "newp", "n_auth", "n_inst")]
    miss = [c for c in need if c not in df.columns]
    if miss:
        sys.exit(f"Columns not found: {miss}\nAvailable: {list(df.columns)}\nEdit CFG.")
    d = pd.DataFrame({
        "firm": df[CFG["firm"]].astype(str),
        "block": df[CFG["block"]].astype(str),
        "entry": pd.to_numeric(df[CFG["entry"]], errors="coerce"),
        "newp": (pd.to_numeric(df[CFG["newp"]], errors="coerce") > 0).astype(float),
        "n_auth": pd.to_numeric(df[CFG["n_auth"]], errors="coerce"),
        "n_inst": pd.to_numeric(df[CFG["n_inst"]], errors="coerce"),
    })
    d["sample"] = df[CFG["sample"]].astype(str) if CFG["sample"] else "all"
    d = d.dropna(subset=["entry", "newp", "n_auth", "n_inst"])
    d = d[(d.n_auth >= 1) & (d.n_inst >= 1)].copy()
    d["ln_auth"] = np.log(d.n_auth)
    d["ln_inst"] = np.log(d.n_inst)
    d["ln_nfb"] = np.log(d.groupby(["sample", "firm", "block"])["entry"].transform("size"))
    d["firm_code"] = pd.factorize(d["sample"] + "|" + d.firm)[0]
    return d


def fit_logit(d, rhs, label, sample):
    f = "entry ~ " + rhs + " + C(block)"
    try:
        m = smf.logit(f, d).fit(disp=0, maxiter=200, cov_type="cluster",
                                cov_kwds={"groups": d["firm_code"]})
        b, (lo, hi) = m.params["newp"], m.conf_int().loc["newp"]
        return dict(sample=sample, model=label, n=len(d), firms=d.firm_code.nunique(),
                    OR=np.exp(b), ci_low=np.exp(lo), ci_high=np.exp(hi), p=m.pvalues["newp"])
    except Exception as e:
        return dict(sample=sample, model=label, n=len(d), note=f"failed: {type(e).__name__}")


def fit_lpm(d, label, sample):
    try:
        m = smf.ols("entry ~ newp + ln_auth + ln_inst + C(block) + C(firm_code)", d).fit(
            cov_type="cluster", cov_kwds={"groups": d["firm_code"]})
        lo, hi = m.conf_int().loc["newp"]
        return dict(sample=sample, model=label, n=len(d), firms=d.firm_code.nunique(),
                    pp=100 * m.params["newp"], ci_low=100 * lo, ci_high=100 * hi, p=m.pvalues["newp"])
    except Exception as e:
        return dict(sample=sample, model=label, n=len(d), note=f"failed: {type(e).__name__}")


def perm_test(d, sample, rng):
    """Shuffle newp within firm x block x author-count quintile; statistic = sum(entry*newp)."""
    d = d.copy()
    d["abin"] = d.groupby(["firm", "block"])["n_auth"].transform(
        lambda s: pd.qcut(s.rank(method="first"), q=min(5, max(1, len(s) // 5)), labels=False,
                          duplicates="drop") if len(s) >= 5 else 0)
    keys = d.groupby(["firm", "block", "abin"]).ngroup().to_numpy()
    y, x = d.entry.to_numpy(), d.newp.to_numpy()
    obs = float((y * x).sum())
    order = np.argsort(keys, kind="stable")
    ks, ys, xs = keys[order], y[order], x[order]
    bounds = np.flatnonzero(np.diff(ks)) + 1
    groups = np.split(np.arange(len(ks)), bounds)
    stats = np.empty(CFG["n_perm"])
    for i in range(CFG["n_perm"]):
        xp = xs.copy()
        for g in groups:
            if len(g) > 1:
                xp[g] = rng.permutation(xs[g])
        stats[i] = (ys * xp).sum()
    return dict(sample=sample, model="Permutation (within firm x block x team-size bin)", n=len(d),
                observed=obs, null_mean=stats.mean(), null_sd=stats.std(),
                p=(1 + (stats >= obs).sum()) / (CFG["n_perm"] + 1))


def analyze():
    os.makedirs(OUT, exist_ok=True)
    D = load()
    rng = np.random.default_rng(CFG["seed"])
    first_block = sorted(D.block.unique())[0]
    rows = []
    for s, d in D.groupby("sample"):
        print(f"\n== sample: {s} (n={len(d)}) ==")
        print("corr(newp, ln_auth) = %.3f ; corr(newp, ln_inst) = %.3f" %
              (d.newp.corr(d.ln_auth), d.newp.corr(d.ln_inst)))
        rows += [
            fit_logit(d, "newp + ln_nfb", "M0 baseline (as in main text)", s),
            fit_logit(d, "newp + ln_nfb + ln_auth", "M1 + ln(authors)", s),
            fit_logit(d, "newp + ln_nfb + ln_inst", "M2 + ln(institutions)", s),
            fit_logit(d, "newp + ln_nfb + ln_auth + ln_inst", "M3 + both", s),
            fit_logit(d[d.block != first_block], "newp + ln_nfb + ln_auth + ln_inst",
                      "M4 drop first block (burn-in) + both", s),
            fit_logit(d[d.n_inst >= CFG["min_inst_external"]], "newp + ln_nfb + ln_auth + ln_inst",
                      "M5 only papers with an external institution + both", s),
            fit_lpm(d, "M6 firm-FE LPM + both (pp)", s),
            perm_test(d, s, rng),
        ]
    res = pd.DataFrame(rows)
    res.to_csv(f"{OUT}/results.csv", index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 200, "display.max_colwidth", 60)
    print("\n", res.round(3).to_string(index=False))
    print(f"\nSaved: {OUT}/results.csv")


def inspect():
    df = pd.read_csv(CFG["data"], encoding="utf-8-sig", nrows=5)
    print("Columns:", list(df.columns))
    print(df.head().to_string())


if __name__ == "__main__":
    {"inspect": inspect, "analyze": analyze}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
