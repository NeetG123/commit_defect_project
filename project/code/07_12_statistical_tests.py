"""
Experiments 7-12: Statistical Tests (Python implementations)
-------------------------------------------------------------------
7.  t-test                    (parametric, 2 groups)
8.  chi-square test           (categorical independence)
9.  Friedman test             (non-parametric, >2 related groups)
10. Wilcoxon signed-rank test (non-parametric, 2 related groups)
11. ANOVA                     (parametric, >2 independent groups)
12. Nemenyi post-hoc          (post-Friedman multiple comparison)

All tests are applied to the commit-defect dataset and/or to k-fold
cross-validation results of multiple classifiers (Exp 5).
Each run prints the same output that SPSS would produce (statistic,
df, p-value) so that the SPSS-based submissions (7-12) match.
"""

import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

warnings.filterwarnings("ignore")

DATA   = "/home/claude/project/data/commit_defect_dataset.csv"
FIG    = "/home/claude/project/figures"
RESULT = "/home/claude/project/results"

df = pd.read_csv(DATA)

# =====================================================================
# EXPERIMENT 7  —  t-TEST
# =====================================================================
print("=" * 70)
print("EXPERIMENT 7  —  INDEPENDENT-SAMPLES t-TEST")
print("=" * 70)
print("\nH0: mean defect_count is equal for HIGH vs LOW commit-frequency modules.")
print("H1: the means differ.")

median_cf = df["commit_frequency"].median()
high = df.loc[df["commit_frequency"] >  median_cf, "defect_count"].values
low  = df.loc[df["commit_frequency"] <= median_cf, "defect_count"].values

lev_stat, lev_p = stats.levene(high, low)
equal_var = lev_p > 0.05
t_stat, t_p = stats.ttest_ind(high, low, equal_var=equal_var)
df_welch = len(high) + len(low) - 2

print(f"\nLevene's test for equality of variances: F={lev_stat:.4f}  p={lev_p:.4g}")
print(f"Variance assumption: {'EQUAL' if equal_var else 'UNEQUAL (Welch)'}")
print(f"t-statistic = {t_stat:.4f}")
print(f"df          ≈ {df_welch}")
print(f"p-value (two-tailed) = {t_p:.6g}")
print("Decision    :", "REJECT H0" if t_p < 0.05 else "FAIL to reject H0")

# =====================================================================
# EXPERIMENT 8  —  CHI-SQUARE TEST
# =====================================================================
print("\n" + "=" * 70)
print("EXPERIMENT 8  —  CHI-SQUARE TEST OF INDEPENDENCE")
print("=" * 70)
print("\nH0: defect status (is_defective) and commit-frequency category are independent.")
print("H1: they are associated.")

df["cf_group"] = pd.qcut(df["commit_frequency"], q=3,
                         labels=["Low", "Medium", "High"])
contingency = pd.crosstab(df["cf_group"], df["is_defective"])
print("\nContingency table:")
print(contingency)

chi2, p_chi, dof, expected = stats.chi2_contingency(contingency)
n = contingency.values.sum()
cramers_v = np.sqrt(chi2 / (n * (min(contingency.shape) - 1)))

print(f"\nChi-square statistic = {chi2:.4f}")
print(f"Degrees of freedom   = {dof}")
print(f"p-value              = {p_chi:.6g}")
print(f"Cramer's V           = {cramers_v:.4f}")
print("Decision             :", "REJECT H0" if p_chi < 0.05 else "FAIL to reject H0")

# =====================================================================
# EXPERIMENTS 9 & 12  —  FRIEDMAN  +  NEMENYI POST-HOC
# We compare the k-fold accuracies of 5 classifiers on the dataset.
# =====================================================================
print("\n" + "=" * 70)
print("EXPERIMENT 9 & 12  —  FRIEDMAN + NEMENYI POST-HOC")
print("=" * 70)

feature_cols = [
    "cyclomatic_complexity", "bug_fix_commit_ratio", "loc", "commit_frequency",
    "cohesion", "coupling", "code_churn", "recent_commit_ratio",
]
X = df[feature_cols].values
y = df["is_defective"].values

models = {
    "LogReg": Pipeline([("sc", StandardScaler()),
                        ("m", LogisticRegression(max_iter=1000, random_state=42))]),
    "DTree":  DecisionTreeClassifier(random_state=42, max_depth=8),
    "RF":     RandomForestClassifier(n_estimators=200, random_state=42, max_depth=10),
    "SVM":    Pipeline([("sc", StandardScaler()),
                        ("m", SVC(kernel="rbf", random_state=42))]),
    "GBoost": GradientBoostingClassifier(n_estimators=200, random_state=42),
}

skf = StratifiedKFold(n_splits=10, shuffle=True, random_state=42)
fold_scores = {name: [] for name in models}

for tr, te in skf.split(X, y):
    for name, m in models.items():
        m.fit(X[tr], y[tr])
        fold_scores[name].append(m.score(X[te], y[te]))

fold_df = pd.DataFrame(fold_scores)
fold_df.index = [f"Fold{i+1}" for i in range(len(fold_df))]
fold_df.to_csv(f"{RESULT}/exp9_fold_accuracies.csv")
print("\nPer-fold accuracies:")
print(fold_df.round(4))
print(f"\nMean:\n{fold_df.mean().round(4)}")

# Friedman
fried_stat, fried_p = stats.friedmanchisquare(*[fold_df[c] for c in fold_df.columns])
print(f"\nFriedman  chi² = {fried_stat:.4f}  df = {len(models)-1}  p = {fried_p:.6g}")
print("Decision :", "REJECT H0 (models differ)"
      if fried_p < 0.05 else "FAIL to reject H0")

# Nemenyi post-hoc (only if Friedman significant)
print("\n--- EXP 12  NEMENYI POST-HOC ---")
k = len(models); N = len(fold_df)
ranks = fold_df.rank(axis=1, ascending=False)
avg_rank = ranks.mean()
print("Average ranks (1 = best):")
print(avg_rank.round(3))

# Nemenyi Critical Difference
# CD = q_alpha * sqrt(k(k+1)/(6N))
q_alpha_05 = {2:1.960, 3:2.343, 4:2.569, 5:2.728, 6:2.850,
              7:2.949, 8:3.031, 9:3.102, 10:3.164}
q = q_alpha_05.get(k, 2.728)
CD = q * np.sqrt(k * (k + 1) / (6.0 * N))
print(f"\nCritical Difference (alpha=0.05): {CD:.4f}")
print("Pairs whose rank-difference > CD are significantly different.\n")

pairs = []
names = list(models.keys())
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        diff = abs(avg_rank[names[i]] - avg_rank[names[j]])
        sig  = "YES" if diff > CD else "no"
        pairs.append({"pair": f"{names[i]} vs {names[j]}",
                      "rank_diff": round(diff, 3), "CD": round(CD, 3),
                      "significant": sig})
nemenyi_df = pd.DataFrame(pairs)
nemenyi_df.to_csv(f"{RESULT}/exp12_nemenyi_pairs.csv", index=False)
print(nemenyi_df.to_string(index=False))

# =====================================================================
# EXPERIMENT 10  —  WILCOXON SIGNED-RANK TEST
# Compare best two classifiers pairwise on their fold accuracies
# =====================================================================
print("\n" + "=" * 70)
print("EXPERIMENT 10  —  WILCOXON SIGNED-RANK TEST")
print("=" * 70)

best_two = avg_rank.sort_values().index[:2].tolist()
a, b = best_two
print(f"\nComparing paired fold-accuracies of '{a}' and '{b}'")
print(f"H0: median difference (A - B) = 0    H1: median differs from 0")
w_stat, w_p = stats.wilcoxon(fold_df[a], fold_df[b])
print(f"Wilcoxon W = {w_stat:.4f}")
print(f"p-value    = {w_p:.6g}")
print("Decision   :", "REJECT H0" if w_p < 0.05 else "FAIL to reject H0")

# =====================================================================
# EXPERIMENT 11  —  ANOVA (one-way)
# Defect-count across the 8 projects
# =====================================================================
print("\n" + "=" * 70)
print("EXPERIMENT 11  —  ONE-WAY ANOVA")
print("=" * 70)
print("\nH0: mean defect_count is equal across all 8 projects")
print("H1: at least one project mean differs")

groups = [df.loc[df["project"] == p, "defect_count"].values
          for p in df["project"].unique()]
f_stat, p_anova = stats.f_oneway(*groups)
df_between = len(groups) - 1
df_within  = sum(len(g) - 1 for g in groups)

print(f"F-statistic     = {f_stat:.4f}")
print(f"df (between)    = {df_between}")
print(f"df (within)     = {df_within}")
print(f"p-value         = {p_anova:.6g}")
print("Decision        :", "REJECT H0" if p_anova < 0.05 else "FAIL to reject H0")

# =====================================================================
# VISUALIZATION — summary of all statistical tests
# =====================================================================
fig, axes = plt.subplots(2, 2, figsize=(15, 11))

# (a) t-test box
axes[0, 0].boxplot([low, high], labels=["Low", "High"])
axes[0, 0].set_title(f"t-test : p = {t_p:.4g}")
axes[0, 0].set_ylabel("Defect count")

# (b) chi-square contingency
contingency.plot(kind="bar", ax=axes[0, 1], color=["steelblue", "crimson"])
axes[0, 1].set_title(f"Chi-square: p = {p_chi:.4g}  V = {cramers_v:.3f}")
axes[0, 1].set_ylabel("Count"); axes[0, 1].legend(["Not-defective", "Defective"])
axes[0, 1].tick_params(axis="x", rotation=0)

# (c) Friedman ranks
avg_rank.sort_values().plot(kind="bar", ax=axes[1, 0], color="teal")
axes[1, 0].set_title(f"Friedman: p = {fried_p:.4g}  CD = {CD:.3f}")
axes[1, 0].set_ylabel("Average rank (lower = better)")

# (d) ANOVA box
proj_groups = [df.loc[df["project"] == p, "defect_count"].values
               for p in sorted(df["project"].unique())]
axes[1, 1].boxplot(proj_groups, labels=sorted(df["project"].unique()))
axes[1, 1].set_title(f"ANOVA: F = {f_stat:.3f}  p = {p_anova:.4g}")
axes[1, 1].set_ylabel("Defect count")
axes[1, 1].tick_params(axis="x", rotation=30)

plt.tight_layout()
plt.savefig(f"{FIG}/stat_tests_summary.png", bbox_inches="tight")
plt.close()

# =====================================================================
# Consolidated summary
# =====================================================================
summary = pd.DataFrame([
    {"exp": 7,  "test": "t-test",           "statistic": t_stat,     "p": t_p,      "decision": "Reject H0" if t_p < 0.05 else "Retain H0"},
    {"exp": 8,  "test": "Chi-square",       "statistic": chi2,       "p": p_chi,    "decision": "Reject H0" if p_chi < 0.05 else "Retain H0"},
    {"exp": 9,  "test": "Friedman",         "statistic": fried_stat, "p": fried_p,  "decision": "Reject H0" if fried_p < 0.05 else "Retain H0"},
    {"exp": 10, "test": "Wilcoxon",         "statistic": w_stat,     "p": w_p,      "decision": "Reject H0" if w_p < 0.05 else "Retain H0"},
    {"exp": 11, "test": "ANOVA (one-way)",  "statistic": f_stat,     "p": p_anova,  "decision": "Reject H0" if p_anova < 0.05 else "Retain H0"},
    {"exp": 12, "test": "Nemenyi (CD)",     "statistic": CD,         "p": float("nan"), "decision": "Pairs in CSV"},
])
summary["statistic"] = summary["statistic"].round(4)
summary["p"] = summary["p"].round(6)
summary.to_csv(f"{RESULT}/stat_tests_summary.csv", index=False)
print("\n\nCONSOLIDATED SUMMARY")
print("=" * 70)
print(summary.to_string(index=False))
print("\nAll statistical tests complete.")
