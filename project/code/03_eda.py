"""
Experiment 3: Exploratory Data Analysis (EDA)
-------------------------------------------------------------------
Performs descriptive statistics, univariate/bivariate analysis, and
visualization on the commit-defect dataset.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sns.set_style("whitegrid")
plt.rcParams.update({"figure.dpi": 100, "savefig.dpi": 130, "font.size": 10})

DATA   = "/home/claude/project/data/commit_defect_dataset.csv"
FIG    = "/home/claude/project/figures"
RESULT = "/home/claude/project/results"

df = pd.read_csv(DATA)

print("=" * 70)
print("EXPERIMENT 3  —  EXPLORATORY DATA ANALYSIS")
print("=" * 70)

# -------- 1. Shape, dtypes, missing values ---------------------------
print(f"\n[1] Dataset shape        : {df.shape}")
print(f"    Total modules        : {len(df)}")
print(f"    Total features       : {df.shape[1] - 1}")
print(f"    Missing values (sum) : {df.isna().sum().sum()}")
print(f"    Duplicate rows       : {df.duplicated().sum()}")

# -------- 2. Descriptive statistics ----------------------------------
numeric = df.select_dtypes(include=np.number)
desc = numeric.describe().T.round(3)
desc["skew"]     = numeric.skew().round(3)
desc["kurtosis"] = numeric.kurtosis().round(3)
desc.to_csv(f"{RESULT}/eda_descriptive_stats.csv")
print("\n[2] Descriptive statistics saved to results/eda_descriptive_stats.csv")
print(desc[["mean", "std", "min", "max", "skew"]].head(10))

# -------- 3. Class balance ------------------------------------------
print("\n[3] Target variable distribution")
print(df["is_defective"].value_counts())
print(df["is_defective"].value_counts(normalize=True).round(3))

# -------- 4. Project-wise breakdown ---------------------------------
proj = df.groupby("project").agg(
    modules=("module_id", "count"),
    avg_commits=("commit_frequency", "mean"),
    avg_defects=("defect_count", "mean"),
    defect_rate=("is_defective", "mean"),
).round(3)
proj.to_csv(f"{RESULT}/eda_project_breakdown.csv")
print("\n[4] Project-wise breakdown:")
print(proj)

# -------- 5. Correlation matrix -------------------------------------
corr = numeric.corr().round(3)
corr.to_csv(f"{RESULT}/eda_correlation_matrix.csv")

# =====================  VISUALIZATIONS  ==============================

# Fig 1: distribution of key features
fig, axes = plt.subplots(2, 3, figsize=(14, 8))
for ax, col in zip(axes.flat, ["commit_frequency", "total_commits", "code_churn",
                               "cyclomatic_complexity", "defect_count", "loc"]):
    sns.histplot(df[col], kde=True, ax=ax, color="steelblue")
    ax.set_title(f"Distribution of {col}")
fig.suptitle("Feature Distributions", fontsize=14, y=1.02)
plt.tight_layout()
plt.savefig(f"{FIG}/eda_fig1_distributions.png", bbox_inches="tight")
plt.close()

# Fig 2: correlation heatmap
fig, ax = plt.subplots(figsize=(12, 9))
sns.heatmap(corr, annot=True, cmap="RdBu_r", center=0, fmt=".2f",
            annot_kws={"size": 7}, cbar_kws={"shrink": 0.8}, ax=ax)
ax.set_title("Correlation Heatmap of Numerical Features", fontsize=13)
plt.tight_layout()
plt.savefig(f"{FIG}/eda_fig2_correlation_heatmap.png", bbox_inches="tight")
plt.close()

# Fig 3: commit frequency vs defect count (core research question)
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.scatterplot(data=df, x="commit_frequency", y="defect_count",
                hue="is_defective", alpha=0.6, ax=axes[0],
                palette={0: "green", 1: "red"})
axes[0].set_title("Commit Frequency vs Defect Count")

sns.boxplot(data=df, x="is_defective", y="commit_frequency",
            ax=axes[1], palette=["lightgreen", "lightcoral"])
axes[1].set_title("Commit Frequency by Defect Status")
axes[1].set_xticklabels(["Non-defective", "Defective"])
plt.tight_layout()
plt.savefig(f"{FIG}/eda_fig3_commit_vs_defect.png", bbox_inches="tight")
plt.close()

# Fig 4: defect density distribution
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.histplot(df["defect_density"], bins=40, kde=True, color="darkorange", ax=axes[0])
axes[0].set_title("Defect Density Distribution")
axes[0].set_xlabel("Defect Density (defects / KLOC)")

sns.boxplot(data=df, x="project", y="defect_density", ax=axes[1], palette="Set2")
axes[1].set_title("Defect Density by Project")
axes[1].tick_params(axis="x", rotation=45)
plt.tight_layout()
plt.savefig(f"{FIG}/eda_fig4_defect_density.png", bbox_inches="tight")
plt.close()

# Fig 5: pair plot on most important features
subset = df[["commit_frequency", "code_churn", "cyclomatic_complexity",
             "coupling", "defect_count", "is_defective"]].sample(400, random_state=1)
g = sns.pairplot(subset, hue="is_defective", corner=True, diag_kind="kde",
                 palette={0: "steelblue", 1: "crimson"}, plot_kws={"alpha": 0.5, "s": 18})
g.fig.suptitle("Pairwise Feature Relationships", y=1.02)
plt.savefig(f"{FIG}/eda_fig5_pairplot.png", bbox_inches="tight")
plt.close()

print("\n[5] Visualizations saved:")
for f in ["eda_fig1_distributions.png", "eda_fig2_correlation_heatmap.png",
          "eda_fig3_commit_vs_defect.png", "eda_fig4_defect_density.png",
          "eda_fig5_pairplot.png"]:
    print(f"    - figures/{f}")

# -------- 6. Key insights -------------------------------------------
with open(f"{RESULT}/eda_key_insights.txt", "w") as fh:
    fh.write("EDA KEY INSIGHTS\n" + "=" * 50 + "\n\n")
    top_corr = corr["defect_count"].drop("defect_count").abs().sort_values(ascending=False)
    fh.write("Top features correlated with defect_count:\n")
    for k, v in top_corr.head(8).items():
        fh.write(f"  {k:<28s} : {v:.3f}\n")
    fh.write(f"\nPearson r (commit_frequency ↔ defect_count): "
             f"{corr.loc['commit_frequency', 'defect_count']:.3f}\n")
    fh.write(f"Defect rate per commit_frequency quartile:\n")
    df["cf_q"] = pd.qcut(df["commit_frequency"], 4, labels=["Q1", "Q2", "Q3", "Q4"])
    q = df.groupby("cf_q")["is_defective"].mean().round(3)
    for k, v in q.items():
        fh.write(f"  {k} : {v}\n")

print("\n[6] Key insights saved to results/eda_key_insights.txt")
print("\nEDA complete.")
