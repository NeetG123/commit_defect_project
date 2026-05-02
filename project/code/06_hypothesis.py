"""
Experiment 6: Hypothesis Formulation, Analysis, and Error Estimation
-------------------------------------------------------------------
Using the best model from Experiment 5, this experiment:

  6.1  States the research hypothesis
  6.2  Formulates the analysis plan
  6.3  Analyzes sample data
  6.4  Interprets results
  6.5  Estimates Type-I and Type-II error rates
"""

import pickle

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import confusion_matrix

RESULT = "/home/claude/project/results"
FIG    = "/home/claude/project/figures"

with open(f"{RESULT}/best_model.pkl", "rb") as f:
    bundle = pickle.load(f)

model     = bundle["model"]
features  = bundle["features"]
X_tr, y_tr = bundle["X_train"], bundle["y_train"]
X_te, y_te = bundle["X_test"],  bundle["y_test"]

print("=" * 70)
print("EXPERIMENT 6  —  HYPOTHESIS TESTING ON THE MODEL")
print("=" * 70)

# =====================================================================
# 6.1  STATE THE HYPOTHESIS
# =====================================================================
print("\n[6.1] HYPOTHESIS")
print("-" * 50)
hypothesis = """
Research Question
  Does commit frequency have a statistically significant effect on
  defect density in open-source software modules?

Null Hypothesis (H0):
  There is NO significant difference in defect counts between modules
  with HIGH commit frequency and modules with LOW commit frequency.
  (mu_high = mu_low)

Alternative Hypothesis (H1):
  Modules with HIGH commit frequency have a significantly DIFFERENT
  (specifically, HIGHER) defect count than modules with LOW commit
  frequency.                                          (mu_high > mu_low)

Significance level (alpha): 0.05
"""
print(hypothesis)

# =====================================================================
# 6.2  ANALYSIS PLAN
# =====================================================================
print("[6.2] ANALYSIS PLAN")
print("-" * 50)
plan = """
1. Split modules into HIGH (top 50 %) and LOW (bottom 50 %) commit
   frequency groups using the median as the cut-off.
2. Test normality with the Shapiro-Wilk test on each group.
3. If both groups are normally distributed, use an independent-samples
   (Welch) t-test. Otherwise, use the Mann-Whitney U test.
4. Apply a one-tailed test (H1: high > low).
5. Reject H0 if p-value < alpha (0.05).
6. Estimate Type-I and Type-II error rates using the classifier
   on the held-out test set.
"""
print(plan)

# =====================================================================
# 6.3  ANALYZE SAMPLE DATA
# =====================================================================
print("[6.3] SAMPLE DATA ANALYSIS")
print("-" * 50)

df = pd.read_csv("/home/claude/project/data/commit_defect_dataset.csv")
median_cf = df["commit_frequency"].median()
high = df.loc[df["commit_frequency"] >  median_cf, "defect_count"].values
low  = df.loc[df["commit_frequency"] <= median_cf, "defect_count"].values

print(f"Cut-off (median commit_frequency): {median_cf:.3f}")
print(f"HIGH group n={len(high):<4}  mean defects = {high.mean():.3f}")
print(f"LOW  group n={len(low):<4}  mean defects = {low.mean():.3f}")

sw_h = stats.shapiro(high[:500] if len(high) > 500 else high)
sw_l = stats.shapiro(low[:500]  if len(low)  > 500 else low)
print(f"\nShapiro-Wilk  HIGH  : W={sw_h.statistic:.4f}  p={sw_h.pvalue:.4g}")
print(f"Shapiro-Wilk  LOW   : W={sw_l.statistic:.4f}  p={sw_l.pvalue:.4g}")

normal = sw_h.pvalue > 0.05 and sw_l.pvalue > 0.05
if normal:
    stat, p = stats.ttest_ind(high, low, equal_var=False, alternative="greater")
    test_used = "Welch's independent-samples t-test (one-tailed)"
else:
    stat, p = stats.mannwhitneyu(high, low, alternative="greater")
    test_used = "Mann-Whitney U test (one-tailed)"

print(f"\nTest used      : {test_used}")
print(f"Test statistic : {stat:.4f}")
print(f"p-value        : {p:.6g}")

# Cohen's d
pooled_sd = np.sqrt((np.var(high, ddof=1) + np.var(low, ddof=1)) / 2)
cohens_d = (high.mean() - low.mean()) / pooled_sd if pooled_sd > 0 else 0.0
print(f"Cohen's d (effect size): {cohens_d:.3f}")

# =====================================================================
# 6.4  INTERPRET RESULTS
# =====================================================================
print("\n[6.4] RESULT INTERPRETATION")
print("-" * 50)
alpha = 0.05
if p < alpha:
    print(f"p = {p:.4g}  <  alpha = {alpha}  →  REJECT H0.")
    print("Evidence SUPPORTS the alternative hypothesis: modules with")
    print("higher commit frequency have significantly MORE defects.")
else:
    print(f"p = {p:.4g}  >=  alpha = {alpha}  →  FAIL to reject H0.")
    print("Insufficient evidence to claim commit frequency affects defects.")

d_abs = abs(cohens_d)
if   d_abs < 0.2: interp = "negligible"
elif d_abs < 0.5: interp = "small"
elif d_abs < 0.8: interp = "medium"
else            : interp = "large"
print(f"Effect size (|d|={d_abs:.3f}) is considered {interp}.")

# =====================================================================
# 6.5  ESTIMATE TYPE-I & TYPE-II ERRORS
# =====================================================================
print("\n[6.5] TYPE-I AND TYPE-II ERROR ESTIMATION")
print("-" * 50)

preds = model.predict(X_te)
cm = confusion_matrix(y_te, preds)
tn, fp, fn, tp = cm.ravel()

type1 = fp / (fp + tn)                  # FPR  P(reject H0 | H0 true)
type2 = fn / (fn + tp)                  # FNR  P(fail to reject | H1 true)
power = 1 - type2

print(f"Confusion matrix (test set):")
print(f"                Pred-Neg    Pred-Pos")
print(f"  Actual-Neg      {tn:4d}        {fp:4d}")
print(f"  Actual-Pos      {fn:4d}        {tp:4d}")
print()
print(f"Type-I error  (alpha, FPR) : {type1:.4f}  ({type1*100:.2f} %)")
print(f"Type-II error (beta, FNR)  : {type2:.4f}  ({type2*100:.2f} %)")
print(f"Statistical power (1-beta) : {power:.4f}  ({power*100:.2f} %)")

# ------------------ save summary & figure ---------------------------
summary = f"""EXPERIMENT 6  —  HYPOTHESIS TESTING SUMMARY
=====================================================
Hypothesis     : H1 = mu_high > mu_low  (one-tailed)
Test used      : {test_used}
Statistic      : {stat:.4f}
p-value        : {p:.6g}
alpha          : {alpha}
Decision       : {"REJECT H0" if p < alpha else "FAIL to reject H0"}
Cohen's d      : {cohens_d:.3f}  ({interp})

MODEL-BASED ERROR ESTIMATES (test set, n={len(y_te)})
Type-I error  (FPR) : {type1:.4f}
Type-II error (FNR) : {type2:.4f}
Power (1-beta)      : {power:.4f}
"""
with open(f"{RESULT}/exp6_hypothesis_summary.txt", "w") as f:
    f.write(summary)

# distribution plot
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
axes[0].hist(low,  bins=15, alpha=0.7, label=f"LOW  (n={len(low)})",  color="steelblue")
axes[0].hist(high, bins=15, alpha=0.7, label=f"HIGH (n={len(high)})", color="crimson")
axes[0].axvline(low.mean(),  color="blue",  linestyle="--", label=f"LOW mean={low.mean():.2f}")
axes[0].axvline(high.mean(), color="red",   linestyle="--", label=f"HIGH mean={high.mean():.2f}")
axes[0].set_xlabel("Defect count"); axes[0].set_ylabel("Frequency")
axes[0].set_title("Defect counts by commit-frequency group")
axes[0].legend()

labels = ["TN", "FP (Type-I)", "FN (Type-II)", "TP"]
values = [tn, fp, fn, tp]
colors = ["green", "orange", "red", "blue"]
axes[1].bar(labels, values, color=colors, alpha=0.75)
for i, v in enumerate(values):
    axes[1].text(i, v + 1, str(v), ha="center", fontweight="bold")
axes[1].set_ylabel("Count")
axes[1].set_title(f"Confusion components  α={type1:.3f}  β={type2:.3f}")
plt.tight_layout()
plt.savefig(f"{FIG}/exp6_hypothesis_analysis.png", bbox_inches="tight")
plt.close()

print("\nSummary + figure saved.")
