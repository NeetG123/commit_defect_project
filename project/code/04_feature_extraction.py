"""
Experiment 4: Feature Extraction / Feature Selection
-------------------------------------------------------------------
Implements four feature evaluation techniques:

  (1) Correlation-based Feature Evaluation (Pearson + point-biserial)
  (2) ReliefF attribute evaluation
  (3) Information Gain (Mutual Information)
  (4) Principal Component Analysis (PCA)

Target variable : is_defective (binary)
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.feature_selection import mutual_info_classif
from sklearn.preprocessing import StandardScaler

DATA   = "/home/claude/project/data/commit_defect_dataset.csv"
FIG    = "/home/claude/project/figures"
RESULT = "/home/claude/project/results"

df = pd.read_csv(DATA)
feature_cols = [
    "commit_frequency", "total_commits", "num_authors", "avg_commit_size_loc",
    "code_churn", "loc", "cyclomatic_complexity", "coupling", "cohesion",
    "age_months", "recent_commit_ratio", "bug_fix_commit_ratio",
]
X = df[feature_cols].values
y = df["is_defective"].values
y_reg = df["defect_count"].values   # for correlation with continuous target

print("=" * 70)
print("EXPERIMENT 4  —  FEATURE EXTRACTION / EVALUATION")
print("=" * 70)
print(f"Features: {len(feature_cols)}  |  Samples: {len(X)}")

# =====================================================================
# 4.1  Correlation-based Feature Evaluation
# =====================================================================
print("\n[4.1] CORRELATION-BASED FEATURE EVALUATION")
print("-" * 50)

corr_results = []
for feat in feature_cols:
    pearson = np.corrcoef(df[feat], y_reg)[0, 1]
    point_biserial = np.corrcoef(df[feat], y)[0, 1]
    corr_results.append({
        "feature": feat,
        "pearson_with_defect_count": round(pearson, 4),
        "point_biserial_with_is_defective": round(point_biserial, 4),
        "abs_corr": round(abs(point_biserial), 4),
    })
corr_df = (pd.DataFrame(corr_results)
           .sort_values("abs_corr", ascending=False)
           .reset_index(drop=True))
corr_df.to_csv(f"{RESULT}/fe_correlation_ranking.csv", index=False)
print(corr_df.to_string(index=False))

# =====================================================================
# 4.2  ReliefF Attribute Evaluation
# =====================================================================
print("\n[4.2] RELIEF-F ATTRIBUTE EVALUATION")
print("-" * 50)

def relieff(X, y, k=10, n_iter=300, random_state=42):
    """
    Simple ReliefF implementation for binary classification.

    For each randomly chosen instance, find k nearest hits (same class)
    and k nearest misses (opposite class). Update each feature's weight
    by (miss_diff - hit_diff) averaged over iterations.
    """
    rng = np.random.RandomState(random_state)
    Xs = StandardScaler().fit_transform(X)
    n, d = Xs.shape
    weights = np.zeros(d)
    for _ in range(n_iter):
        i = rng.randint(n)
        same = np.where(y == y[i])[0]
        diff = np.where(y != y[i])[0]
        same = same[same != i]
        if len(same) == 0 or len(diff) == 0:
            continue
        dist_same = np.sum((Xs[same] - Xs[i]) ** 2, axis=1)
        dist_diff = np.sum((Xs[diff] - Xs[i]) ** 2, axis=1)
        hits   = same[np.argsort(dist_same)[:k]]
        misses = diff[np.argsort(dist_diff)[:k]]
        hit_diff  = np.mean(np.abs(Xs[hits]   - Xs[i]), axis=0)
        miss_diff = np.mean(np.abs(Xs[misses] - Xs[i]), axis=0)
        weights += (miss_diff - hit_diff) / n_iter
    return weights

relief_weights = relieff(X, y, k=10, n_iter=300)
relief_df = (pd.DataFrame({"feature": feature_cols, "relief_weight": relief_weights})
             .sort_values("relief_weight", ascending=False)
             .reset_index(drop=True))
relief_df["relief_weight"] = relief_df["relief_weight"].round(5)
relief_df.to_csv(f"{RESULT}/fe_relief_ranking.csv", index=False)
print(relief_df.to_string(index=False))

# =====================================================================
# 4.3  Information Gain (Mutual Information)
# =====================================================================
print("\n[4.3] INFORMATION GAIN (Mutual Information)")
print("-" * 50)

ig_scores = mutual_info_classif(X, y, random_state=42)
ig_df = (pd.DataFrame({"feature": feature_cols, "info_gain": ig_scores})
         .sort_values("info_gain", ascending=False)
         .reset_index(drop=True))
ig_df["info_gain"] = ig_df["info_gain"].round(4)
ig_df.to_csv(f"{RESULT}/fe_info_gain_ranking.csv", index=False)
print(ig_df.to_string(index=False))

# =====================================================================
# 4.4  Principal Component Analysis (PCA)
# =====================================================================
print("\n[4.4] PRINCIPAL COMPONENT ANALYSIS")
print("-" * 50)

X_std = StandardScaler().fit_transform(X)
pca = PCA(n_components=len(feature_cols))
pca.fit(X_std)

expl = pca.explained_variance_ratio_
cum  = np.cumsum(expl)
pca_summary = pd.DataFrame({
    "component":       [f"PC{i+1}" for i in range(len(expl))],
    "eigenvalue":      pca.explained_variance_.round(4),
    "explained_var":   expl.round(4),
    "cumulative_var":  cum.round(4),
})
pca_summary.to_csv(f"{RESULT}/fe_pca_summary.csv", index=False)
print(pca_summary.to_string(index=False))

n95 = int(np.argmax(cum >= 0.95) + 1)
print(f"\nComponents needed to retain 95% variance: {n95}")

# loadings
loadings = pd.DataFrame(
    pca.components_.T,
    index=feature_cols,
    columns=[f"PC{i+1}" for i in range(len(expl))],
).round(3)
loadings.to_csv(f"{RESULT}/fe_pca_loadings.csv")

# =====================================================================
# VISUALIZATIONS
# =====================================================================
fig, axes = plt.subplots(2, 2, figsize=(15, 11))

# (a) correlation
d = corr_df.sort_values("abs_corr")
axes[0, 0].barh(d["feature"], d["abs_corr"], color="steelblue")
axes[0, 0].set_title("Correlation-based Ranking |r|")
axes[0, 0].set_xlabel("|Point-biserial correlation|")

# (b) relief
d = relief_df.sort_values("relief_weight")
axes[0, 1].barh(d["feature"], d["relief_weight"], color="darkorange")
axes[0, 1].set_title("ReliefF Attribute Weights")
axes[0, 1].set_xlabel("Weight")

# (c) info gain
d = ig_df.sort_values("info_gain")
axes[1, 0].barh(d["feature"], d["info_gain"], color="seagreen")
axes[1, 0].set_title("Information Gain (Mutual Information)")
axes[1, 0].set_xlabel("MI score")

# (d) PCA scree
axes[1, 1].bar(range(1, len(expl) + 1), expl, alpha=0.7, color="mediumpurple",
               label="Individual")
axes[1, 1].plot(range(1, len(expl) + 1), cum, "ro-", label="Cumulative")
axes[1, 1].axhline(0.95, linestyle="--", color="gray", alpha=0.7)
axes[1, 1].set_title("PCA Scree Plot")
axes[1, 1].set_xlabel("Principal Component")
axes[1, 1].set_ylabel("Variance Explained")
axes[1, 1].legend()

plt.tight_layout()
plt.savefig(f"{FIG}/fe_fig_all_techniques.png", bbox_inches="tight")
plt.close()

# =====================================================================
# COMBINED RANKING
# =====================================================================
def rank(series, ascending=False):
    return series.rank(ascending=ascending, method="min").astype(int)

combined = pd.DataFrame({"feature": feature_cols})
combined = combined.merge(corr_df[["feature", "abs_corr"]], on="feature")
combined = combined.merge(relief_df[["feature", "relief_weight"]], on="feature")
combined = combined.merge(ig_df[["feature", "info_gain"]], on="feature")

combined["rank_corr"]   = rank(combined["abs_corr"])
combined["rank_relief"] = rank(combined["relief_weight"])
combined["rank_ig"]     = rank(combined["info_gain"])
combined["avg_rank"]    = combined[["rank_corr", "rank_relief", "rank_ig"]].mean(axis=1)
combined = combined.sort_values("avg_rank").reset_index(drop=True)
combined.to_csv(f"{RESULT}/fe_combined_ranking.csv", index=False)

print("\n[4.5] COMBINED RANKING (lower = more important)")
print("-" * 50)
print(combined.to_string(index=False))

print("\nAll feature-extraction results saved to results/ and figures/.")
