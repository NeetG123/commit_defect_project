"""
Experiment 13: Performance Analysis of the Developed Model
-------------------------------------------------------------------
Deep-dive evaluation of the best classifier (Gradient Boosting) from
Experiment 5. Produces:
  - Learning curve (bias/variance diagnostic)
  - Feature-importance ranking
  - Precision-Recall curve
  - Threshold-sensitivity analysis
  - Error-case analysis (which modules are mis-classified?)
  - Final consolidated metrics table
"""

import pickle
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score, average_precision_score, confusion_matrix, f1_score,
    matthews_corrcoef, precision_recall_curve, precision_score, recall_score,
    roc_auc_score,
)
from sklearn.model_selection import learning_curve

warnings.filterwarnings("ignore")

RESULT = "/home/claude/project/results"
FIG    = "/home/claude/project/figures"
DATA   = "/home/claude/project/data/commit_defect_dataset.csv"

with open(f"{RESULT}/best_model.pkl", "rb") as f:
    bundle = pickle.load(f)

model    = bundle["model"]
name     = bundle["name"]
features = bundle["features"]
X_tr, y_tr = bundle["X_train"], bundle["y_train"]
X_te, y_te = bundle["X_test"],  bundle["y_test"]

print("=" * 70)
print(f"EXPERIMENT 13  —  PERFORMANCE ANALYSIS OF '{name}'")
print("=" * 70)

# =====================================================================
# 13.1  Core metrics on held-out test set
# =====================================================================
preds = model.predict(X_te)
proba = model.predict_proba(X_te)[:, 1]

metrics = {
    "Accuracy":    accuracy_score(y_te, preds),
    "Precision":   precision_score(y_te, preds),
    "Recall (TPR)": recall_score(y_te, preds),
    "F1-score":    f1_score(y_te, preds),
    "ROC-AUC":     roc_auc_score(y_te, proba),
    "Avg-Precision (PR-AUC)": average_precision_score(y_te, proba),
    "Matthews CorrCoef (MCC)": matthews_corrcoef(y_te, preds),
}
print("\n[13.1] Held-out test-set metrics")
for k, v in metrics.items():
    print(f"  {k:<28s}: {v:.4f}")

pd.DataFrame(
    [{"metric": k, "value": round(v, 4)} for k, v in metrics.items()]
).to_csv(f"{RESULT}/exp13_core_metrics.csv", index=False)

# =====================================================================
# 13.2  Learning curve
# =====================================================================
print("\n[13.2] Computing learning curve ...")
train_sizes, tr_scores, va_scores = learning_curve(
    model, np.vstack([X_tr, X_te]), np.concatenate([y_tr, y_te]),
    cv=5, scoring="f1", n_jobs=1,
    train_sizes=np.linspace(0.1, 1.0, 8), random_state=42,
)
tr_mean, tr_std = tr_scores.mean(axis=1), tr_scores.std(axis=1)
va_mean, va_std = va_scores.mean(axis=1), va_scores.std(axis=1)

# =====================================================================
# 13.3  Feature importance
# =====================================================================
print("\n[13.3] Feature importance")
if hasattr(model, "feature_importances_"):
    importances = model.feature_importances_
else:
    # permutation importance for non-tree models
    from sklearn.inspection import permutation_importance
    r = permutation_importance(model, X_te, y_te, n_repeats=10,
                               random_state=42, scoring="f1")
    importances = r.importances_mean

fi = (pd.DataFrame({"feature": features, "importance": importances})
      .sort_values("importance", ascending=False)
      .reset_index(drop=True))
fi["importance"] = fi["importance"].round(4)
fi.to_csv(f"{RESULT}/exp13_feature_importance.csv", index=False)
print(fi.to_string(index=False))

# =====================================================================
# 13.4  Precision-recall curve + threshold sensitivity
# =====================================================================
prec, rec, thr = precision_recall_curve(y_te, proba)
# find threshold that maximises F1
f1_grid = 2 * prec * rec / (prec + rec + 1e-12)
best_idx = int(np.argmax(f1_grid[:-1]))
best_thr = thr[best_idx]
print(f"\n[13.4] Threshold that maximises F1: {best_thr:.3f}")
print(f"       -> precision={prec[best_idx]:.3f}  recall={rec[best_idx]:.3f}  "
      f"F1={f1_grid[best_idx]:.3f}")

# sweep thresholds
thresholds = np.linspace(0.1, 0.9, 17)
sweep = []
for t in thresholds:
    p = (proba >= t).astype(int)
    sweep.append({
        "threshold": round(t, 2),
        "precision": round(precision_score(y_te, p, zero_division=0), 4),
        "recall":    round(recall_score(y_te, p, zero_division=0), 4),
        "f1":        round(f1_score(y_te, p, zero_division=0), 4),
        "accuracy":  round(accuracy_score(y_te, p), 4),
    })
sweep_df = pd.DataFrame(sweep)
sweep_df.to_csv(f"{RESULT}/exp13_threshold_sweep.csv", index=False)

# =====================================================================
# 13.5  Error analysis — which kinds of modules get mis-classified?
# =====================================================================
df_all = pd.read_csv(DATA)
# rebuild test-indices is not straightforward; instead inspect test
# rows by matching on feature vectors (unique rows by construction)
test_df = pd.DataFrame(X_te, columns=features)
test_df["actual"] = y_te
test_df["pred"]   = preds
test_df["proba"]  = proba.round(3)
test_df["error_type"] = np.where(
    (test_df["actual"] == 1) & (test_df["pred"] == 0), "False Negative",
    np.where((test_df["actual"] == 0) & (test_df["pred"] == 1), "False Positive",
             "Correct"))

err_summary = (test_df.groupby("error_type")[features]
               .mean().round(3).T)
err_summary.to_csv(f"{RESULT}/exp13_error_analysis.csv")
print("\n[13.5] Mean feature values per prediction outcome:")
print(err_summary)

# =====================================================================
# PLOTS
# =====================================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 11))

# (a) learning curve
ax = axes[0, 0]
ax.plot(train_sizes, tr_mean, "o-", color="steelblue", label="Training F1")
ax.fill_between(train_sizes, tr_mean - tr_std, tr_mean + tr_std,
                alpha=0.2, color="steelblue")
ax.plot(train_sizes, va_mean, "s-", color="crimson", label="Validation F1")
ax.fill_between(train_sizes, va_mean - va_std, va_mean + va_std,
                alpha=0.2, color="crimson")
ax.set_xlabel("Training samples"); ax.set_ylabel("F1 score")
ax.set_title("Learning Curve")
ax.legend(); ax.grid(alpha=0.3)

# (b) feature importance
ax = axes[0, 1]
fi_sorted = fi.sort_values("importance")
ax.barh(fi_sorted["feature"], fi_sorted["importance"], color="teal")
ax.set_xlabel("Importance"); ax.set_title(f"Feature Importance ({name})")

# (c) precision-recall
ax = axes[1, 0]
ap = metrics["Avg-Precision (PR-AUC)"]
ax.plot(rec, prec, lw=2, color="darkorange", label=f"PR curve (AP={ap:.3f})")
ax.scatter(rec[best_idx], prec[best_idx], color="red", s=80, zorder=5,
           label=f"Best F1 @ thr={best_thr:.2f}")
ax.set_xlabel("Recall"); ax.set_ylabel("Precision")
ax.set_title("Precision-Recall Curve"); ax.legend(); ax.grid(alpha=0.3)

# (d) threshold sweep
ax = axes[1, 1]
ax.plot(sweep_df["threshold"], sweep_df["precision"], "o-", label="Precision")
ax.plot(sweep_df["threshold"], sweep_df["recall"],    "s-", label="Recall")
ax.plot(sweep_df["threshold"], sweep_df["f1"],        "^-", label="F1")
ax.axvline(best_thr, linestyle="--", color="gray", alpha=0.7,
           label=f"Best thr={best_thr:.2f}")
ax.set_xlabel("Decision threshold"); ax.set_ylabel("Score")
ax.set_title("Threshold Sensitivity"); ax.legend(); ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig(f"{FIG}/exp13_performance_analysis.png", bbox_inches="tight")
plt.close()

# =====================================================================
# Consolidated report
# =====================================================================
report = f"""EXPERIMENT 13  —  PERFORMANCE ANALYSIS SUMMARY
===================================================
Model           : {name}
Features used   : {', '.join(features)}
Test-set size   : {len(y_te)}  (defective = {int(y_te.sum())})

CORE METRICS
------------
"""
for k, v in metrics.items():
    report += f"  {k:<28s}: {v:.4f}\n"

report += f"""
THRESHOLD OPTIMISATION
----------------------
  Best threshold              : {best_thr:.3f}
  Precision @ best threshold  : {prec[best_idx]:.3f}
  Recall    @ best threshold  : {rec[best_idx]:.3f}
  F1        @ best threshold  : {f1_grid[best_idx]:.3f}

TOP 3 FEATURES BY IMPORTANCE
----------------------------
"""
for _, row in fi.head(3).iterrows():
    report += f"  {row['feature']:<28s}: {row['importance']:.4f}\n"

report += f"""
LEARNING CURVE OBSERVATIONS
---------------------------
  Train F1 (final) : {tr_mean[-1]:.3f}
  Valid F1 (final) : {va_mean[-1]:.3f}
  Gap              : {tr_mean[-1] - va_mean[-1]:.3f}
  Diagnosis        : {"Over-fitting (large gap)" if tr_mean[-1] - va_mean[-1] > 0.15 else "Healthy generalisation"}
"""
with open(f"{RESULT}/exp13_performance_summary.txt", "w") as f:
    f.write(report)

print("\nFinal summary saved to results/exp13_performance_summary.txt")
print("Plot saved to figures/exp13_performance_analysis.png")
