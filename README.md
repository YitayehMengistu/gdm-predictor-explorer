# GDM Predictor Explorer

**Which early-pregnancy variables do gestational diabetes (GDM) prediction models use, and which ones do the models themselves find most important?**

An interactive, searchable catalogue of 93 harmonised early-pregnancy predictors, built from a systematic synthesis of feature-importance analyses (SHAP, permutation, tree-based gain, Boruta/RFE and others) reported by published GDM risk-prediction models.

**Live explorer:** https://yitayehmengistu.github.io/gdm-predictor-explorer/

> Status: companion to a manuscript in preparation. Numbers are provisional until publication. Extraction was AI-assisted and is being independently verified by a second reviewer. This is a research resource, not a clinical decision tool.

## Key findings (current extraction)

| | |
| --- | --- |
| Records screened | 439 |
| Eligible GDM risk-prediction studies | 285 |
| Studies reporting a feature-importance analysis | 45 |
| Rankings combined (valid for prediction before diagnosis) | 31 |
| Models with named predictors (use denominator) | 182 |
| Harmonised variables / categories | 93 / 17 |

- Four **Core** predictors dominate across algorithms and countries: **fasting glucose** (ranked first in 8 of 31 rankings), **BMI** (named in 18 rankings; used in 68 models), **maternal age** and **family history of diabetes**.
- Seven **Established** predictors: previous GDM, HbA1c, triglycerides, body weight, blood pressure, ethnicity and metabolomic features.
- Specialised markers (omics, adipokines, imaging) are used in 3–22% of models but rarely or never rank highly.
- The five leading variables are unchanged across the sensitivity analyses completed so far.

## What the explorer offers

| Tab | What you can do |
| --- | --- |
| Overview | Headline counts, the strongest predictors, how records narrowed to the consensus set, and plain-language evidence tiers |
| Find a variable | Search and filter all 93 variables by category, tier, availability, timing and modifiability; open any variable to see its meaning, counts, where it ranks and which papers ranked it |
| Categories | Use versus importance for 17 predictor categories, and the full catalogue as clickable chips |
| Used vs important | A map of popularity against importance, with the Core zone and 10% thresholds |
| Who ranked what | Every paper's ranking side by side, filterable by method and sortable by year or list size |
| Papers | All 45 importance papers, their method, model, setting, full ranking and consensus status |
| All 439 records | The screening audit trail, linked to the importance records |
| How it was built | Methods glossary, counting rules and caveats |

## Repository contents

```
index.html                 Static explorer (GitHub Pages entry point)
assets/                    d3 v7.9.0, theme tokens, and a small runtime shim (dash-shim.js)
src/explorer.html          Explorer page body (shared with the claude.ai dashboard version)
data/
  GDM_Feature_Importance_Variable_Catalogue.xlsx   Master workbook with live formulas and editable tier thresholds
  explorer_*.json          Data loaded by the explorer ({rows, meta}; meta embeds the export code)
  csv/*.csv                The same tables as CSV
figures/                   Manuscript figures 1–4 (vector PDF and 600-dpi PNG)
code/
  export_explorer_data.py  Workbook -> explorer JSON (run inside data/)
  make_figures.py          JSON -> manuscript figures (run from the repository root)
  build_site.py            src/explorer.html -> index.html (run from the repository root)
```

### Data dictionary (main tables)

**catalogue** (93 rows, one per harmonised variable): `Var_ID`, `Variable`, `Short`, `Domain`, `Subdomain`, `Plain` (plain-language meaning), `Timing`, `Availability` (Routine; Routine-some = routine only in some services; Specialised), `Modifiable`, `Models_n` / `Models_pct` (use among 182 models), `Rankings_n` / `Rankings_pct` (named among 31 consensus rankings), `Rank1_n`, `Top3_n`, `Median_rank`, `Consensus_score`, `Tier`, `Reported_as` (authors' wording), `Note`.

**papers** (45 rows, one per study reporting an importance analysis): study, year, method and method class, model, setting and timing, sample, candidate features, ranking completeness and source, top features, direction of effect, consensus status and reason, flags, source URL.

**ranks** (one row per reported variable in each main ranking): `Record_ID`, `Study`, `Var_ID`, `Reported_Variable`, `Rank` (blank = named in an unordered list), `List_Length`, `Weight` (reciprocal rank), `Status` (in consensus or excluded), `Best_In_Paper`.

**domains** (17 rows), **summary** (headline counts), **screening** (439 rows: decision and importance finding per record).

## Methods in brief

- Eligible studies developed, validated, updated or implemented multivariable models estimating an individual's risk of GDM before diagnosis.
- Rankings were excluded if they used current-pregnancy glucose-load values, measurements from the 24–28-week diagnostic window, or information known only after birth (leakage).
- One main ranking per study (the eligible model with the earliest predictor timing). Ranks were taken from text and tables only; orders shown only in figures were not read.
- Consensus score = sum over rankings of 1/rank (items in an unordered list of length L take rank (L+1)/2).
- Tiers: **Core** = named in ≥25% of rankings and used in ≥15% of models; **Established** = ≥10% of either; **Emerging** = ≥1 ranking or ≥3 models; otherwise **Rarely used**; leakage or diagnostic-test variables are **Not valid**.

### Limitations

Importance from different algorithms and populations is not directly comparable and reflects predictive contribution, not causation. A variable can only rank if it was offered as a candidate. Many rankings are partial. Machine-learning papers silent on importance in their abstracts have not all been read in full. Harmonisation is rule based. Extraction was AI-assisted (Claude, Anthropic) and is being verified by a second reviewer.

## Reproduce

```bash
pip install pandas openpyxl matplotlib pillow
cd data && python ../code/export_explorer_data.py && cd ..   # workbook -> JSON
python code/make_figures.py                                  # JSON -> figures
python code/build_site.py                                    # rebuild index.html
python -m http.server 8000                                   # preview at http://localhost:8000
```

## How to cite

Citation details are in [`CITATION.cff`](CITATION.cff); a DOI will be added once the repository is archived on Zenodo. Please also cite the accompanying article when published.

## Licence

Data, catalogue and figures: [CC BY 4.0](LICENSE-DATA.md). Code: [MIT](LICENSE). d3 is distributed under the ISC licence.
