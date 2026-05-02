# Commit Frequency & Defect Density Study

An empirical study investigating the relationship between commit activity metrics and software defect density, combining process metrics with code complexity in a unified predictive framework.

## Overview

This project replicates and extends findings from landmark defect prediction studies (Nagappan 2005, Rahman 2013, Kamei 2013) by introducing commit frequency as a rate metric, applying rigorous statistical hypothesis testing, and building a machine learning model for defect prediction across 1,200 synthetic modules modelled after Apache open-source projects.

## Dataset

Synthetic dataset of 1,200 modules across 8 Apache-style projects (ant, camel, ivy, jedit, log4j, lucene, poi, xalan).

| Feature Group | Features |
|---|---|
| Commit metrics | `commit_frequency`, `total_commits`, `num_authors`, `avg_commit_size_loc`, `code_churn`, `recent_commit_ratio`, `bug_fix_commit_ratio` |
| Code metrics | `loc`, `cyclomatic_complexity`, `coupling`, `cohesion` |
| Module age | `age_months` |
| Targets | `defect_count`, `is_defective`, `defect_density` |

Class distribution: ~38% defective / ~62% non-defective.

## Project Structure

```
project/
├── code/
│   ├── 00_generate_dataset.py       # Exp 2 — generate synthetic dataset
│   ├── 03_eda.py                    # Exp 3 — exploratory data analysis
│   ├── 04_feature_extraction.py     # Exp 4 — feature selection & ranking
│   ├── 05_ml_model.py               # Exp 5 — train & evaluate classifiers
│   ├── 06_hypothesis.py             # Exp 6 — Mann-Whitney U hypothesis test
│   ├── 07_12_statistical_tests.py   # Exp 7–12 — Friedman, Nemenyi, Wilcoxon, ANOVA
│   └── 13_performance_analysis.py   # Exp 13 — final model performance analysis
├── data/
│   └── commit_defect_dataset.csv
├── figures/                         # Generated plots (EDA, model, stats)
├── results/                         # CSV and text result files per experiment
├── build_report.js                  # Aggregates results into a report
└── Project_Report_Commit_Frequency_and_Defect_Density.docx
```

## Key Results

**Hypothesis Testing (Exp 6)**
- Mann-Whitney U test rejects H0 (p = 5.76e-05)
- High-frequency commits are significantly associated with higher defect counts
- Effect size (Cohen's d): 0.211 (small); Power: 56.1%

**Best Model: Gradient Boosting Classifier (Exp 13)**

| Metric | Score |
|---|---|
| Accuracy | 72.0% |
| ROC-AUC | 79.5% |
| F1 (default threshold) | 60.4% |
| F1 (optimised threshold = 0.26) | 69.8% |
| MCC | 0.392 |

Top features: `cyclomatic_complexity` (17.9%), `cohesion` (15.0%), `code_churn` (13.6%).

Note: overfitting detected (train F1 92.5% vs validation F1 60.7%).

**EDA Highlights (Exp 3)**
- Strongest correlate with defect count: `cyclomatic_complexity` (r = 0.490)
- `commit_frequency` shows a weak direct correlation (r = 0.098) but a non-linear relationship across quartiles (defect rate Q1 = 0.268 → Q4 = 0.427)

## Dependencies

```
numpy
pandas
scikit-learn
matplotlib
seaborn
scipy
```

Install with:

```bash
pip install numpy pandas scikit-learn matplotlib seaborn scipy
```

## Running the Experiments

Run scripts in order from the `project/code/` directory:

```bash
python 00_generate_dataset.py
python 03_eda.py
python 04_feature_extraction.py
python 05_ml_model.py
python 06_hypothesis.py
python 07_12_statistical_tests.py
python 13_performance_analysis.py
```

Results and figures are written to `project/results/` and `project/figures/`.

## Research Gaps Addressed

- Introduces commit frequency as a **rate metric** (commits/month) rather than a raw count
- Reports balanced metrics (F1, MCC, PR-AUC) to handle class imbalance
- Formal hypothesis testing with effect sizes and error estimates
- Systematic comparison of four feature-ranking techniques (correlation, ReliefF, information gain, PCA)
- Non-parametric cross-model comparison via Friedman / Nemenyi / Wilcoxon tests
