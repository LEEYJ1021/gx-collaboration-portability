# gx-collaboration-portability

![status](https://img.shields.io/badge/status-replication%20materials-blue)
![data](https://img.shields.io/badge/data-OpenAlex%20%2B%20JPO%20GX%20patents-green)
![hashes](https://img.shields.io/badge/specification%20hashes-verified-brightgreen)

Replication materials for a holdout replication of publication-based collaboration indicators, using OpenAlex records of Japanese green-transformation (GX) firms, 2006–2024.

**Contents**
1. [Study overview](#1-study-overview)
2. [Main results](#2-main-results)
3. [Status of the tests](#3-status-of-the-tests)
4. [Repository structure](#4-repository-structure)
5. [Data sources and samples](#5-data-sources-and-samples)
6. [Requirements and running the code](#6-requirements-and-running-the-code)
7. [Supplementary analyses (`supplement_teamsize/`)](#7-supplementary-analyses-supplement_teamsize)
8. [Integrity checks and specification files](#8-integrity-checks-and-specification-files)
9. [Notes on data collection](#9-notes-on-data-collection)
10. [Scope conditions](#10-scope-conditions)
11. [Not included](#11-not-included)
12. [Citation and license](#12-citation-and-license)

---

## 1. Study overview

Publication-based collaboration indicators are often reused when the list of monitored firms changes. This study tests how far two such indicators recur across differently constructed firm samples.

- **Cohort:** 66 Japanese listed firms identified through GX patents (patent window 2006–2015) that have OpenAlex papers.
- **Comparison sample:** 40 firm groups ranked 1–40 by publication output.
- **Holdout sample:** 40 further firm groups (stored list, ranks 41–80 nominal), used for replication.

Two signals are examined:

| | Question | Level |
|---|---|---|
| **RQ1 (primary)** | Does the association between a recorded new partner institution and entry into a topic new to the firm replicate in the holdout, and does it remain after accounting for team size? | Paper |
| **RQ2 (secondary, descriptive)** | Is the within-firm rise in the foreign-university co-authorship share seen in the cohort also seen in the comparison and holdout samples? | Firm, over time |

Papers are divided into four blocks (2006–2010, 2011–2015, 2016–2020, 2021–2024). Topic entry is undefined in the first block, so entry analyses use blocks 1–3.

---

## 2. Main results

### RQ1: new partners and new-topic entry (odds ratios, 95% CI, firm-clustered)

| Sample | Common (simplified) entry definition | Analysis papers | Entry papers |
|---|---|---|---|
| Cohort | 1.96 [1.66, 2.31] | 8,351 | 914 (v1 flag) |
| Comparison | 2.26 [1.88, 2.72] | 6,668 | 1,335 |
| **Holdout (P3)** | **2.58 [1.86, 3.59]**, Holm p < 0.001 | 2,782 | 779 |

The association has the same direction in all three samples. The cohort estimate under its original entry flag (v1) is 2.18 [1.82, 2.61]; it is used in the supplementary models below, where it is labelled. It remained positive across three entry definitions and 24 specifications. A test of one external-expertise pathway did not identify that pathway, so association and mechanism are reported separately.

### Post hoc checks on RQ1 (Section 7)

| Check | Result |
|---|---|
| + ln(authors) | 2.64 (cohort v1), 2.61 (comparison), 2.65 (holdout) |
| External-institution papers, both controls | 3.20, 2.78, 2.79 (holdout 95% CI 1.85–4.20) |
| Leave one group out (holdout, 39 contributing groups) | OR 2.46–2.92; lowest lower bound 1.70–1.80 |
| New partner × sample interaction | Wald p = 0.44–0.74 (three samples); 0.45–0.83 (comparison vs holdout). Read as no detected difference, not equivalence. |

### RQ2: foreign-university share (secondary, descriptive)

Within-firm change between the first and last block (percentage points), as in manuscript Table 5:

| Sample | Change | 95% CI |
|---|---|---|
| Cohort | 10.6 | 6.9 to 14.3 |
| Comparison | 6.4 | 0.9 to 11.8 |
| Holdout (P5) | 0.5 | −4.9 to 5.9 |

The holdout test did not meet its criterion (positive lower bound); the interval is read as an absence of an observed rise, not as evidence of no change. Because the cohort is patent-selected and the other samples are publication-selected, this contrast is read as a **boundary condition** on what the indicator carries across samples, not as a test of why the samples differ.

### All five specified holdout tests

| Test | Quantity | Holdout estimate [95% CI] | Holm p (m = 5) | Criterion met |
|---|---|---|---|---|
| P1 | Sole participation among new firm authors (pp) | −8.3 [−17.3, +0.6] | 0.186 | No |
| P2 | External last-author share change (pp) | +19.0 [−3.4, +42.1] | 0.186 | No |
| **P3** | New partner → new-topic entry (OR) | **2.58 [1.86, 3.59]** | < 0.001 | **Yes** |
| P4 | Core-topic HHI change | +0.018 [−0.007, +0.043] | 0.008 | Yes; interval includes zero, not counted as substantive support |
| P5 | Foreign-university share (pp) | +0.5 [−4.9, +5.9] | 0.859 | No |

> **Scope note.** The cohort and the other samples are built on different sampling frames. The design neither rejects nor supports a frame-based explanation of the RQ2 contrast; frame-matched samples are the natural next test.

---

## 3. Status of the tests

- The holdout analysis is a **replication test in a sample not used to define the indicators**, not a blind confirmation. The cohort and comparison results were examined first; the holdout was inspected repeatedly afterwards.
- Only P1–P5 (labelled H1–H5 in `PREREG_holdout_v1.json`) were specified before the formal holdout tests. The designation of P3 and P5 as primary was made during manuscript preparation and is not recorded in the specification file.
- The team-size, leave-one-group-out, homogeneity and approximate-contrast analyses were added afterwards and are exploratory. Their criteria were fixed before each run.
- `prereg/PREREG_v2.json` is a later specification (ranks 81–120 as a new holdout). It is **not analysed** in the paper.

---

## 4. Repository structure

```
gx-collaboration-portability/
├── README.md
├── HASHES.txt                         # SHA-256 of five key files
├── .gitignore
│
├── code23_setup.py                    # Loads inputs, builds the three frames, checks expected counts
├── code23b_firm_clusters.py           # Firm-level indicators, clusters, holdout assignment
├── code24_panel.py                    # Firm-by-block panel, slope reliability
├── code25_traj.py                     # Firm trajectories, slopes, weak-definition tests
├── code26_firm_list.py                # Firm-group master list, OpenAlex institution info (needs env vars)
├── code26b_merge_coders.py            # Merges the two industry coders, agreement statistics
├── code27_h5_industry.py              # Industry/field composition checks on the P5 difference
├── code28_h5_measurement.py           # Measurement checks on the P5 difference
├── code29_paradigm.py                 # Policy-shock event studies, topic gap, network topology
├── code30_theory.py                   # External-expertise pathway tests (T1, T2)
├── code31_BCD.py                      # Definition and layer sensitivity
├── code32_baseline.py                 # Baseline/size-matching checks
├── code33_affil_quality.py            # Affiliation-quality sensitivity
├── code34_final.py                    # Specification manifest, ledger template
├── adjudicate.py                      # Resolves industry-coder disagreements
├── check_cohort_industry.py           # Cohort industry-classification check
├── verify_placeholders.py             # Checks manuscript placeholders against output files
├── firm_master_window.csv             # Cohort firm master (GX patent window)
│
├── supplement_teamsize/               # Post hoc checks on RQ1 (Section 7)
│   ├── prep_cohort.py                 #   Builds cohort paper table with authors/institutions counts
│   ├── prep_outside.py                #   Builds comparison and holdout paper tables; restores Nissan Chemical
│   ├── teamsize_check.py              #   Models M0–M6 and permutation test, by sample
│   ├── step3_extras.py                #   Leave-one-group-out, homogeneity (Wald), matching-audit helpers
│   ├── dose_outside.py                #   Entry rates by number of new partners (comparison, holdout)
│   ├── spp_numbers.py                 #   Consistency checks of manuscript numbers against the data
│   ├── data/
│   │   └── papers_all.csv             #   Derived analysis input (output of prep_*.py)
│   └── results/
│       ├── teamsize_results.csv       #   M0–M6 and permutation results, three samples
│       ├── teamsize_log5.txt          #   Console log of teamsize_check.py
│       ├── lofo_all.csv               #   Leave-one-group-out estimates
│       ├── lofo_log2.txt              #   Leave-one-group-out summary
│       ├── homog_log2.txt             #   Cross-sample homogeneity tests
│       └── rate_by_np_outside.csv     #   Entry rate by number of new partners
│
├── collection_notebooks/              # OpenAlex collection code, outputs cleared, credentials redacted
│   ├── 01_nb.ipynb                    #   (1) topic/firm collection
│   ├── 08_nb.ipynb                    #   (8) main collection and analysis steps
│   ├── 10_nb.ipynb                    #   (10) outside-firm samples, holdout caches, synthesis
│   └── 11_nb.ipynb                    #   (11) manuscript-oriented analysis
│
├── prereg/                            # Later specification (NOT analysed in the paper)
│   ├── PREREG_v2.json                 #   ranks 81–120 as a new holdout; ranks 41–80 as exploration
│   ├── PREREG_v2.sha256.txt
│   └── deviations.md                  #   recorded clarifications to PREREG_v2
│
└── oa_out/
    ├── authorships_cache.jsonl        # Authorship records (cohort)
    ├── outside_works_cache_v2.jsonl   # Comparison sample works (ranks 1–40)
    ├── outside_works_cache_holdout.jsonl  # Holdout sample works (ranks 41–80)
    ├── works.csv                      # Cohort works
    ├── collab_work_features_v3.csv    # Paper-level collaboration features (cohort)
    ├── collab_links_geo.csv           # Paper–institution links with geography
    ├── entry_size_panel.csv           # Entry / size panel (cohort)
    ├── oa_topic_map.csv               # OpenAlex topic → subfield map
    ├── oa_topic_domain_checked.csv    # Topic → domain (checked)
    ├── topic_gx_tagging.csv           # Topic GX class (core/enabling/legacy/other/non-GX)
    ├── gx_review_final.csv            # Final topic classification (rater 1)
    ├── gx_rater_merged.csv            # Two-rater merge (kappa)
    ├── gx_disagreements.csv           # Disputed topics
    │
    └── final/                         # Outputs and specification files
        ├── PREREG_holdout_v1.json     # ★ P1–P5 specification
        ├── PREREG_trajectory_v1.json, PREREG_trajectory_v2.json
        ├── PREREG_industry_rules_v1.json, PREREG_h5_industry_v1.json, PREREG_h5_measure_v1.json
        ├── PREREG_paradigm_v1.json, PREREG_theory_v1.json, PREREG_theory_BCD_v1.json
        ├── PREREG_B_baseline_v1.json, PREREG_B_affil_v1.json, PREREG_final_v1.json
        ├── prereg_manifest.csv
        │
        ├── outside_firms_final.csv        # ★ Firm-group frame
        ├── outside_firm_works_v2.csv      # ★ Comparison sample records
        ├── B_holdout_results.csv          # ★ P1–P5 estimates in three samples
        ├── B_holdout_confirmatory_holm.csv
        ├── holdout_assignment.csv
        ├── B_spec_curve.csv / B_spec_curve.png
        │
        ├── 1_… to 5_…                     # Patent-window coverage, persistence and concentration
        ├── A1_… to A3_…, A_flow_*.csv, A_figures.png, A_window_split.csv   # Concentration, flow counts
        ├── B1_… to B4_…, B_affil_*, B_baseline, B_definitions, B_event_*   # Continuity, entry definitions, event studies
        ├── C1_…, C_*.csv                  # Inflow, layers, missing firms, topic gap
        ├── D1_kappa_ci.csv, D_*.csv       # Topic-classification agreement, firm-block network
        ├── E_*, F_*, G_*                  # Exclusions, multiple-testing registry, block coverage
        ├── H1*, H2*, H5*, HET_*           # P1, P2, P5 decompositions
        ├── T1_*, T2_*                     # External-expertise pathway tests
        ├── X1_… to X5_…                   # Between-sample differences, final registry
        ├── Y0_… to Y6_…                   # Composition and measurement checks
        ├── Z0_… to Z5_…                   # Domain composition checks
        ├── h5_*.csv                       # Industry and measurement checks on P5
        ├── firm_*.csv, slope_*.csv, weak_def_tests.csv, model_ledger_template.csv, oa_inst_info_cache.json
        │
        └── coding/                        # Industry coding by two independent coders
            ├── disagreements_to_adjudicate.csv
            ├── industry_coding_coder1.xlsx, industry_coding_coder2.xlsx
            ├── revised_industry_coding_coder1.xlsx, revised_industry_coding_coder2.xlsx
            └── blank_originals/
```

`★` marks the four CSV/JSON files whose SHA-256 hashes are reported in the paper (Appendix A, Table A1); the fifth hashed file is `prereg/PREREG_v2.json`. The mapping of output files to paper sections is inferred from file names and comments; check against the code before citing a specific file for a specific table. The full file-by-file listing of `oa_out/final/` is in the repository tree.

---

## 5. Data sources and samples

| Source | Use | Access |
|---|---|---|
| OpenAlex | Papers, authorships, institutions, topics (2006–2024; 2025 excluded because indexing was incomplete at retrieval) | Public API |
| Jiang, Zhao & Feng (2024), JPO GX patent data set, *F1000Research* 13, 288 | Cohort definition (patent window 2006–2015: 19,802 unique applications, 133 applicant firms) | Original publication |

| Sample | Firms (groups) | Paper × firm records | With a foreign university | Analysis papers (blocks ≥ 1) | Contributing firms/groups |
|---|---|---|---|---|---|
| Cohort (GX patents) | 66 | 11,050 | 1,492 | 8,351 | 65 |
| Comparison (ranks 1–40) | 40 | 9,633 | 1,154 | 6,668 | 40 |
| Holdout (ranks 41–80) | 40 | 3,678 | 347 | 2,782 | 39 |

- The stored list of 40 holdout groups (`PREREG_holdout_v1.json`) defines the holdout. Thirty-nine groups appear in `outside_firms_final.csv`; the fortieth, Nissan Chemical Corporation (institution `I4210112703`), is absent from that file and is restored by identifier in `supplement_teamsize/prep_outside.py`, which reproduces 3,678 records and the odds ratio of 2.58.
- Daido Metal belongs to the stored list but has no record in the blocks ≥ 1 analysis sample, so 39 holdout groups contribute to the entry models.
- Frame counts are reproduced by `code23_setup.py`.

---

## 6. Requirements and running the code

Python 3.10+ (tested on 3.12) with `numpy`, `pandas`, `scipy`, `statsmodels`, `requests`, `openpyxl`, `matplotlib`. Exact versions are not pinned.

Main pipeline scripts use relative paths (`oa_out/`, `oa_out/final/`) and are run **from the repository root**. `code23_setup.py` defines shared objects, and later scripts run in the same interpreter after it:

```bash
# 1. Build the three frames and check expected counts
python3 -c "exec(open('code23_setup.py').read())"

# 2. Run a later script on top of the setup, e.g. the panel construction
python3 -c "exec(open('code23_setup.py').read()); exec(open('code24_panel.py').read())"
```

Expected setup output:

```
프레임(논문x기업, 기업수, 해외대학 포함 논문): {'코호트': (11050, 66, 1492), '외부1~40': (9633, 40, 1154), '보류41~80': (3678, 40, 347)}
```

Recommended order: `code23_setup` → `code23b` → `code24` → `code25` → `code26` → `code26b` → `code27` → `code28` → `code29` → `code30` → `code31` → `code32` → `code33` → `code34`. Several scripts write `PREREG_*.json` files into `oa_out/final/`; re-running them overwrites those files and changes their hashes, so run them in a scratch copy to keep the deposited specification files intact.

**Verification status.** `code23_setup.py` was tested in a clean copy and reproduces the counts above. The later scripts were not each re-run from a clean clone, and the `supplement_teamsize/` scripts were run in the original working folder (Section 7). Please open an issue if a script fails on a missing input.

### OpenAlex credentials (only needed to re-collect data)

`code26_firm_list.py` reads credentials from environment variables. No credentials are stored in this repository.

```bash
export OPENALEX_API_KEY="..."
export OPENALEX_MAILTO="you@example.org"
```

---

## 7. Supplementary analyses (`supplement_teamsize/`)

These checks on RQ1 were added after the main analysis and were not pre-specified; criteria were fixed before each run. They do not modify the deposited specification files or `HASHES.txt`.

### What each script does

| Script | Purpose | Reads | Writes |
|---|---|---|---|
| `prep_cohort.py` | Counts external institutions per cohort paper (`n_inst` = external institutions + 1) | `oa_out/authorships.csv`*, `oa_out/collab_work_features_v3.csv` | `data/papers.csv` |
| `prep_outside.py` | Builds comparison and holdout tables (new partner, entry, authors, institutions, `np_n`); restores Nissan Chemical; merges the three samples | `oa_out/outside_works_cache_*.jsonl`, `oa_out/final/outside_firms_final.csv`, `PREREG_holdout_v1.json` | `data/papers_all.csv` |
| `teamsize_check.py analyze` | M0–M6 and permutation test, separately by sample | `data/papers_all.csv` | `teamsize_out/results.csv` |
| `step3_extras.py homog \| lofo` | Cross-sample homogeneity (Wald) and leave-one-group-out | `data/papers_all.csv` | `step3_out/` |
| `step3_extras.py audit_make \| audit_sum` | Sheets and summary for a manual institution-matching audit (not yet completed) | `oa_out/authorships.csv`*, `oa_out/final/outside_firms_final.csv` | `step3_out/` |
| `dose_outside.py` | Entry rate by number of new partners (comparison, holdout) | `data/papers_all.csv` | `submit_out/rate_by_np_outside.csv` |
| `spp_numbers.py` | Checks manuscript numbers against the data | `data/papers_all.csv`, `oa_out/final/B_holdout_results.csv` | `submit_out/` |

\* `oa_out/authorships.csv` and `oa_inst_map.csv` come from the original working folder and are **not** part of this repository (the repository holds `authorships_cache.jsonl`). `prep_cohort.py` and the cohort-dependent parts of `prep_outside.py` are therefore provided for documentation; `data/papers_all.csv` is their output and is sufficient to reproduce the models.

### Running

```bash
cd supplement_teamsize
python3 -m pip install pandas numpy statsmodels scipy
mkdir -p teamsize_out step3_out submit_out
ln -s ../oa_out oa_out            # only needed for spp_numbers.py and prep_*.py (not tested in a clean clone)

python3 teamsize_check.py analyze
python3 step3_extras.py homog
python3 step3_extras.py lofo
python3 dose_outside.py
```

`teamsize_check.py` expects these columns in `data/papers_all.csv`: `corp_norm` (firm or group), `blk` (block), `entry`, `has_new_partner`, `n_authors`, `n_inst`, `sample`.

### Models

| Model | Specification |
|---|---|
| M0 | Baseline (equation 1): logit of entry on new partner, block effects and ln(records per firm-block) |
| M1 | + ln(authors) |
| M2 | + ln(institutions) |
| M3 | + both counts |
| M4 | M3 with the first entry-defined block also omitted (burn-in) |
| M5 | Papers with at least one external institution, + both counts |
| M6 | Firm fixed-effects linear probability model, + both counts (supplementary) |
| Permutation | New-partner flags shuffled within firm × block × team-size bin; statistic = entry records with a new partner |

M2, M3 and M5 are supplementary because a new partner implies at least one external institution, so the institution count is mechanically related to the exposure. Standard errors are clustered by firm or group.

### Table H1: odds ratios for a new partner under team-size controls

| Model | Cohort (v1 entry flag) | Comparison | Holdout |
|---|---|---|---|
| M0 | 2.18 [1.82, 2.61] | 2.26 [1.88, 2.72] | 2.58 [1.86, 3.59] |
| M1 + ln(authors) | 2.64 [2.15, 3.25] | 2.61 [2.15, 3.16] | 2.65 [1.94, 3.62] |
| M3 + both | 3.07 [2.40, 3.92] | 2.86 [2.27, 3.60] | 2.81 [1.82, 4.35] |
| M4 burn-in + both | 3.08 [2.33, 4.08] | 2.37 [1.72, 3.27] | 2.61 [1.44, 4.75] |
| M5 external-institution papers + both | 3.20 [2.43, 4.22] | 2.78 [2.22, 3.47] | 2.79 [1.85, 4.20] |

M4 has the widest interval in the holdout (n = 1,669). Permutation tests (observed vs null mean): cohort 455 vs 354, comparison 738 vs 606, holdout 459 vs 404; the p-value is bounded below by 1/2001.

### Leave-one-group-out and homogeneity

| Sample | Model | Range of OR when omitting one group | Lowest lower bound |
|---|---|---|---|
| Holdout (39 groups) | M0 | 2.46–2.92 | 1.73 |
| Holdout | M1 | 2.48–2.92 | 1.80 |
| Holdout | M5 | 2.53–3.25 | 1.70 |
| Comparison (40 groups) | M0 / M1 / M5 | 2.19–2.32 / 2.50–2.69 / 2.65–2.88 | 1.83 / 2.10 / 2.16 |
| Cohort (65 firms) | M0 / M1 / M5 | 2.11–2.27 / 2.57–2.77 / 3.06–3.48 | 1.77 / 2.09 / 2.34 |

Interactions between new partner and sample: Wald p = 0.742 (M0), 0.690 (M1), 0.441 (M5) across the three samples; comparison vs holdout p = 0.482, 0.453, 0.834. These indicate no detected difference and do not establish equivalence.

### Entry rate by number of new partners (comparison and holdout)

| Sample | None | 1 | 2 | 3+ |
|---|---|---|---|---|
| Comparison | 14.3% | 28.0% | 31.8% | 31.3% |
| Holdout | 19.7% | 36.2% | 41.5% | 49.5% |

The clearest difference lies between none and at least one new partner; the Wilson intervals for 1, 2 and 3+ overlap, and no formal trend test was run. Cohort counts by number of new partners are not reported here: the cohort new-partner flag was built in the original working notebooks and the count column has not been reproduced independently. Levels are not compared across samples.

### Notes

- Cohort rows use the v1 entry definition; the common simplified definition gives 1.96.
- Entry is undefined in the first block, which is excluded (8,351 / 6,668 / 2,782 papers).
- `np_n` (number of new partners) is filled for comparison and holdout rows only.
- `n_inst`: in the comparison and holdout samples it excludes only the group's own institutions; in the cohort it excludes all firm institutions.
- M6 is not directly comparable with the linear estimates in the manuscript (different sample and controls).

---

## 8. Integrity checks and specification files

```bash
sha256sum -c HASHES.txt
```

| File | SHA-256 |
|---|---|
| `oa_out/final/PREREG_holdout_v1.json` | `af3e6882741d35c2ccedbaf32aadbf818747afcf13778980b87c8ee4336756d2` |
| `oa_out/final/outside_firms_final.csv` | `3c9880dae8d8d31333a04baa02ec7f0665447f8640943d8cd39d894084bb8d00` |
| `oa_out/final/outside_firm_works_v2.csv` | `6f1b6c0a14d934e4f550b661813706423d0bda68901da63985c583afb01fa8e9` |
| `oa_out/final/B_holdout_results.csv` | `cb7b604ae85d89fb9cdfc426a3a87ce5af791907833d2ec4c705a00fd9dca99b` |
| `prereg/PREREG_v2.json` | `253b13e2b00206b3425fe268eba27c2e4ff38c421dedc701f334016ceb42dd28` |

CSV hashes refer to the files as deposited (UTF-8 with byte-order mark); saving them again in another encoding changes the hash. All five hashes were re-verified after the `supplement_teamsize/` commit.

**What the specification files do and do not show.**

- `PREREG_holdout_v1.json` stores the five holdout tests (H1–H5, corresponding one-to-one to P1–P5), their pass rules, the 40 holdout groups, the resampling settings (500 resamples, seed 0) and the P4 threshold 0.198.
- The `sha256` field embedded in that file (beginning `034a1746b912`) is the hash of its hypothesis block and cannot equal the hash of the complete file. File timestamps show only that it was last written shortly before the results file; neither establishes when the file was fixed. Details are in paper Appendix A.
- The other `PREREG_*.json` files in `oa_out/final/` are logs written by exploratory scripts and are not part of the five-test holdout family; `prereg_manifest.csv` lists them with hashes and modification times.

---

## 9. Notes on data collection

- The cohort is built from patent applicant firms; the comparison and holdout samples are built from firm groups ranked by publication output. Direction and magnitude are compared across samples, not levels.
- `prereg/deviations.md` (item 8) records that the original cohort frame was collected as article/review only and by institution lineage, whereas the comparison and holdout frames used all document types and exact Japanese institution IDs. The primary analysis uses the frames as deposited. Users comparing samples should take these definitional differences into account.
- Cohort partner sets come from a collaboration-link file; comparison and holdout partner sets come from paper-level institution lists. The temporal rule for partner novelty is harmonised, but the source records differ.
- Institution matching, topic classification (single codebook, two raters) and industry coding (two coders) are described in paper Appendix B. The error rate of institution matching has not been quantified; a manual audit (`step3_extras.py audit_make`) is planned.

---

## 10. Scope conditions

The results are conditional on the following design features (full list in paper Section 6.3):

1. **Sampling frames.** Patent-based (cohort) and publication-based (comparison, holdout) frames differ; frame-matched samples are the natural next test for RQ2.
2. **Test status.** Only P1–P5 were specified before the holdout analysis, and the holdout was inspected repeatedly; the supplementary checks are post hoc.
3. **Holdout size.** The holdout is of moderate size (interval width about 11 pp for P5 and about 18 pp for P1), so estimates are most informative about direction and magnitude.
4. **Measurement.** Counts reflect recorded institutional affiliations in an open source; authorship-position measures depend on the reference block; topic classification follows one codebook; counts measure institutional contact on papers, not collaboration between individuals.
5. **Population.** Results come from top-publishing, patent-holding Japanese firms; relevance to young, small or rarely publishing firms was not examined.
6. **Inference.** The observational design supports statements about association, not causation.

A confirmatory holdout (firm ranks 81–120), cohorts from other countries and frame-matched samples are promising extensions.

---

## 11. Not included

- Raw OpenAlex responses (`oa_out/works_raw.jsonl`, `oa_out/cache/`, about 180 MB); archiving (e.g. Zenodo) is planned.
- The Japanese GX patent dataset of Jiang et al. (2024), which is not redistributed. Obtain it from the original source and filter to applications published in 2006–2015.
- `oa_out/authorships.csv` and `oa_inst_map.csv` (original working folder; see Section 7).
- Intermediate pickle files (`*.pkl`), notebooks from exploration stages, and internal working documents.
- Exploratory patent–publication panel analyses (a separate line of work outside this paper's scope).
- Code for analysing ranks 81–120.

---

## 12. Citation and license

**Citation.** [Add the paper reference and the archive DOI (e.g. Zenodo) once available.]

**License.** No license file has been added yet. A common choice is MIT for the code and CC BY 4.0 for the derived data files; choose one before relying on reuse terms. OpenAlex data are available under CC0; the underlying patent dataset (Jiang et al., 2024) is governed by its own terms.
