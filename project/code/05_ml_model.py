"""
Experiment 5: Machine Learning Model Development
-------------------------------------------------------------------
Builds and compares multiple classifiers for predicting whether a
software module is defective, using commit-activity features.

Models
------
  - Logistic Regression
  - Decision Tree
  - Random Forest
  - Support Vector Machine (RBF)
  - Gradient Boosting

The best model is persisted for use in later experiments (6, 13).
"""

import pickle
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix, f1_score,
    precision_score, recall_score, roc_auc_score, roc_curve,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

warnings.filterwarnings("ignore")

DATA   = "/home/claude/project/data/commit_defect_dataset.csv"
FIG    = "/home/claude/project/figures"
RESULT = "/home/claude/project/results"

df = pd.read_csv(DATA)

# feature set selected by combined ranking (top 8) from Exp 4
feature_cols = [
    "cyclomatic_complexity", "bug_fix_commit_ratio", "loc", "commit_frequency",
    "cohesion", "coupling", "code_churn", "recent_commit_ratio",
]
X = df[feature_cols].values
y = df["is_defective"].values

X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

print("=" * 70)
print("EXPERIMENT 5  —  MACHINE LEARNING MODEL DEVELOPMENT")
print("=" * 70)
print(f"Features used ({len(feature_cols)}): {feature_cols}")
print(f"Train size: {len(y_tr)}   Test size: {len(y_te)}")
print(f"Train defect rate: {y_tr.mean():.3f}   Test defect rate: {y_te.mean():.3f}")

# ---------- models --------------------------------------------------
models = {
    "Logistic Regression": Pipeline([
        ("sc", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42)),
    ]),
    "Decision Tree":       DecisionTreeClassifier(random_state=42, max_depth=8),
    "Random Forest":       RandomForestClassifier(n_estimators=200, random_state=42, max_depth=10),
    "SVM (RBF)":           Pipeline([
        ("sc", StandardScaler()),
        ("clf", SVC(kernel="rbf", probability=True, random_state=42)),
    ]),
    "Gradient Boosting":   GradientBoostingClassifier(n_estimators=200, random_state=42),
}

results = []
roc_data = {}

print("\nTraining & evaluating models...")
for name, model in models.items():
    model.fit(X_tr, y_tr)
    preds = model.predict(X_te)
    proba = model.predict_proba(X_te)[:, 1]

    acc  = accuracy_score(y_te, preds)
    prec = precision_score(y_te, preds)
    rec  = recall_score(y_te, preds)
    f1   = f1_score(y_te, preds)
    auc  = roc_auc_score(y_te, proba)
    cv   = cross_val_score(
        model, X, y, cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42),
        scoring="accuracy",
    )

    results.append({
        "model":      name,
        "accuracy":   round(acc, 4),
        "precision":  round(prec, 4),
        "recall":     round(rec, 4),
        "f1":         round(f1, 4),
        "roc_auc":    round(auc, 4),
        "cv_acc_mean": round(cv.mean(), 4),
        "cv_acc_std":  round(cv.std(), 4),
    })
    fpr, tpr, _ = roc_curve(y_te, proba)
    roc_data[name] = (fpr, tpr, auc)
    print(f"  {name:<22s}  acc={acc:.3f}  f1={f1:.3f}  auc={auc:.3f}")

res_df = pd.DataFrame(results).sort_values("f1", ascending=False)
res_df.to_csv(f"{RESULT}/model_comparison.csv", index=False)
print("\nModel comparison (sorted by F1):")
print(res_df.to_string(index=False))

best_name  = res_df.iloc[0]["model"]
best_model = models[best_name]
print(f"\nBest model: {best_name}")

# -------------------- confusion matrix for best model -------------------
preds_best = best_model.predict(X_te)
cm = confusion_matrix(y_te, preds_best)
print(f"\nConfusion matrix ({best_name}):")
print(cm)
print(f"\nClassification report ({best_name}):")
print(classification_report(y_te, preds_best,
                            target_names=["Non-defective", "Defective"]))

# ------------- plots -----------------------------------------------
# 1. metric comparison bar chart
fig, ax = plt.subplots(figsize=(11, 6))
metrics = ["accuracy", "precision", "recall", "f1", "roc_auc"]
xpos = np.arange(len(res_df))
width = 0.16
for i, m in enumerate(metrics):
    ax.bar(xpos + i * width, res_df[m], width, label=m)
ax.set_xticks(xpos + 2 * width)
ax.set_xticklabels(res_df["model"], rotation=20, ha="right")
ax.set_ylabel("Score")
ax.set_title("Model Performance Comparison")
ax.set_ylim(0, 1.05)
ax.legend(loc="lower right", ncol=5)
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(f"{FIG}/model_comparison_bars.png", bbox_inches="tight")
plt.close()

# 2. ROC curves
fig, ax = plt.subplots(figsize=(8, 7))
for name, (fpr, tpr, auc) in roc_data.items():
    ax.plot(fpr, tpr, lw=2, label=f"{name} (AUC={auc:.3f})")
ax.plot([0, 1], [0, 1], "k--", alpha=0.5)
ax.set_xlabel("False Positive Rate")
ax.set_ylabel("True Positive Rate")
ax.set_title("ROC Curves — Defect Prediction")
ax.legend(loc="lower right")
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(f"{FIG}/model_roc_curves.png", bbox_inches="tight")
plt.close()

# 3. confusion matrix heatmap
fig, ax = plt.subplots(figsize=(6, 5))
im = ax.imshow(cm, cmap="Blues")
for i in range(2):
    for j in range(2):
        ax.text(j, i, cm[i, j], ha="center", va="center",
                color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=16)
ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
ax.set_xticklabels(["Non-defective", "Defective"])
ax.set_yticklabels(["Non-defective", "Defective"])
ax.set_xlabel("Predicted"); ax.set_ylabel("Actual")
ax.set_title(f"Confusion Matrix — {best_name}")
plt.colorbar(im, ax=ax, fraction=0.046)
plt.tight_layout()
plt.savefig(f"{FIG}/model_confusion_matrix.png", bbox_inches="tight")
plt.close()

# ------------- persist ---------------------------------------------
with open(f"{RESULT}/best_model.pkl", "wb") as f:
    pickle.dump({
        "model":    best_model,
        "name":     best_name,
        "features": feature_cols,
        "X_test":   X_te,
        "y_test":   y_te,
        "X_train":  X_tr,
        "y_train":  y_tr,
    }, f)

print(f"\nBest model ({best_name}) persisted to results/best_model.pkl")
print("Figures saved: model_comparison_bars.png, model_roc_curves.png, model_confusion_matrix.png")
