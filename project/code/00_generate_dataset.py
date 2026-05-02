"""
Experiment 2: Dataset Collection
-------------------------------------------------------------------
Generates a realistic commit-level dataset mimicking open-source
repositories (e.g., Apache projects from PROMISE/SZZ-style studies).

Each record = one software module/file-level snapshot containing
commit-activity metrics and the defect count found against it.

Columns
-------
module_id                : unique module identifier
project                  : project name (Apache-style)
commit_frequency         : commits per month against the module
total_commits            : total commits in the module's history
num_authors              : distinct committers
avg_commit_size_loc      : avg. lines changed per commit
code_churn               : (added + deleted) LOC cumulative
loc                      : current module size (LOC)
cyclomatic_complexity    : McCabe complexity
coupling                 : afferent + efferent coupling
cohesion                 : LCOM-style cohesion (0-1, higher better)
age_months               : module age in months
recent_commit_ratio      : ratio of commits in last 3 months
bug_fix_commit_ratio     : ratio of commits tagged 'fix/bug'
defect_count             : target variable (post-release defects)
defect_density           : defects per KLOC (derived)
is_defective             : binary label (>= 1 defect)
"""

import numpy as np
import pandas as pd

np.random.seed(42)

N = 1200  # total modules across all projects
projects = ["ant", "camel", "ivy", "jedit", "log4j", "lucene", "poi", "xalan"]

records = []

for i in range(N):
    project = np.random.choice(projects)

    loc = int(np.random.lognormal(mean=6.2, sigma=1.0))          # ~150–3000
    loc = max(50, min(loc, 8000))

    age_months = np.random.randint(3, 72)
    total_commits = max(1, int(np.random.poisson(lam=age_months * 1.2)))
    commit_frequency = total_commits / age_months                # commits/month

    num_authors = max(1, int(np.random.poisson(lam=commit_frequency * 1.5)))
    avg_commit_size_loc = float(np.random.gamma(shape=2.0, scale=15.0))
    code_churn = int(total_commits * avg_commit_size_loc * np.random.uniform(0.8, 1.3))

    cyclomatic_complexity = max(1, int(np.random.gamma(shape=2.0, scale=loc / 120.0)))
    coupling = max(0, int(np.random.gamma(shape=2.0, scale=3.0)))
    cohesion = float(np.clip(np.random.beta(a=5, b=2), 0.0, 1.0))

    recent_commit_ratio = float(np.clip(np.random.beta(a=2, b=5), 0.0, 1.0))
    bug_fix_commit_ratio = float(np.clip(np.random.beta(a=2, b=6), 0.0, 1.0))

    # Defect generation model — higher commits, churn, complexity, coupling => more defects
    # Lower cohesion => more defects
    # Calibrated so ~40-50% of modules are defective (realistic for PROMISE datasets)
    linear = (
        0.40 * commit_frequency
        + 0.00015 * code_churn
        + 0.025 * cyclomatic_complexity
        + 0.06 * coupling
        + 1.2 * (1 - cohesion)
        + 1.5 * bug_fix_commit_ratio
        + 0.4 * recent_commit_ratio
        - 1.6                       # intercept — calibrated
        + np.random.normal(0, 0.4)
    )
    defect_lambda = max(0.0, linear)
    defect_count = int(np.random.poisson(lam=defect_lambda))

    defect_density = defect_count / (loc / 1000.0)
    is_defective = int(defect_count >= 1)

    records.append({
        "module_id": f"M{i+1:04d}",
        "project": project,
        "commit_frequency": round(commit_frequency, 3),
        "total_commits": total_commits,
        "num_authors": num_authors,
        "avg_commit_size_loc": round(avg_commit_size_loc, 2),
        "code_churn": code_churn,
        "loc": loc,
        "cyclomatic_complexity": cyclomatic_complexity,
        "coupling": coupling,
        "cohesion": round(cohesion, 3),
        "age_months": age_months,
        "recent_commit_ratio": round(recent_commit_ratio, 3),
        "bug_fix_commit_ratio": round(bug_fix_commit_ratio, 3),
        "defect_count": defect_count,
        "defect_density": round(defect_density, 4),
        "is_defective": is_defective,
    })

df = pd.DataFrame(records)
out_path = "/home/claude/project/data/commit_defect_dataset.csv"
df.to_csv(out_path, index=False)

print(f"Dataset saved to: {out_path}")
print(f"Shape: {df.shape}")
print(f"Defective module ratio: {df['is_defective'].mean():.3f}")
print(df.head())
print("\nSummary stats:")
print(df.describe().round(3))
