const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  ImageRun, AlignmentType, LevelFormat, HeadingLevel, BorderStyle,
  WidthType, ShadingType, PageBreak, TabStopType, TabStopPosition,
  TableOfContents,
} = require("docx");

// ---------- helpers -----------------------------------------------------
const FIG = "/home/claude/project/figures";
const RES = "/home/claude/project/results";

const border = { style: BorderStyle.SINGLE, size: 4, color: "888888" };
const borders = { top: border, bottom: border, left: border, right: border };

const BLUE = "1F3864";
const LIGHT_BLUE = "D9E2F3";

function h1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    children: [new TextRun({ text, bold: true, color: BLUE })],
    spacing: { before: 360, after: 200 },
  });
}
function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    children: [new TextRun({ text, bold: true, color: BLUE })],
    spacing: { before: 280, after: 160 },
  });
}
function h3(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    children: [new TextRun({ text, bold: true })],
    spacing: { before: 220, after: 120 },
  });
}
function p(text, opts = {}) {
  return new Paragraph({
    spacing: { after: 120, line: 300 },
    alignment: opts.align || AlignmentType.JUSTIFIED,
    children: [new TextRun({ text, ...opts })],
  });
}
function bullet(text) {
  return new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 80 },
    children: [new TextRun({ text })],
  });
}
function code(text) {
  return new Paragraph({
    spacing: { before: 80, after: 80 },
    children: [new TextRun({ text, font: "Consolas", size: 18 })],
  });
}

function image(file, widthIn = 6.0) {
  const data = fs.readFileSync(`${FIG}/${file}`);
  // 96 dpi assumed
  const width = Math.round(widthIn * 96);
  const height = Math.round(width * 0.65);
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 200 },
    children: [new ImageRun({
      data, type: "png",
      transformation: { width, height },
    })],
  });
}

function imageAspect(file, widthIn = 6.0, aspect = 0.65) {
  const data = fs.readFileSync(`${FIG}/${file}`);
  const width = Math.round(widthIn * 96);
  const height = Math.round(width * aspect);
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 200 },
    children: [new ImageRun({
      data, type: "png",
      transformation: { width, height },
    })],
  });
}

function caption(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 0, after: 200 },
    children: [new TextRun({ text, italics: true, size: 20 })],
  });
}

// Build a table from a 2-D array; first row is header
function makeTable(rows, colWidths /* DXA array */) {
  const total = colWidths.reduce((a, b) => a + b, 0);
  const tableRows = rows.map((row, idx) => {
    return new TableRow({
      tableHeader: idx === 0,
      children: row.map((cell, j) => new TableCell({
        borders,
        width: { size: colWidths[j], type: WidthType.DXA },
        shading: idx === 0
          ? { fill: LIGHT_BLUE, type: ShadingType.CLEAR }
          : undefined,
        margins: { top: 80, bottom: 80, left: 100, right: 100 },
        children: [new Paragraph({
          children: [new TextRun({
            text: String(cell),
            bold: idx === 0, size: 20,
          })],
        })],
      })),
    });
  });
  return new Table({
    width: { size: total, type: WidthType.DXA },
    columnWidths: colWidths,
    rows: tableRows,
  });
}

// ---------- CSV helper -------------------------------------------------
function readCsv(path, maxRows = null) {
  const text = fs.readFileSync(path, "utf-8").trim();
  const lines = text.split(/\r?\n/);
  let rows = lines.map(l => l.split(","));
  if (maxRows) rows = rows.slice(0, maxRows + 1);
  return rows;
}

// ---------- Build the document ----------------------------------------
const children = [];

// ---------- TITLE PAGE -------------------------------------------------
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { before: 3000, after: 240 },
  children: [new TextRun({
    text: "Empirical Study of",
    bold: true, size: 52, color: BLUE,
  })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { after: 240 },
  children: [new TextRun({
    text: "Commit Frequency and Defect Density",
    bold: true, size: 52, color: BLUE,
  })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { after: 800 },
  children: [new TextRun({
    text: "A Complete Laboratory Project Report",
    italics: true, size: 28, color: "595959",
  })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { after: 160 },
  children: [new TextRun({ text: "Experiments 1 – 13", bold: true, size: 28 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { after: 2400 },
  children: [new TextRun({
    text: "Software Engineering / Empirical Software Analytics",
    size: 24,
  })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { after: 120 },
  children: [new TextRun({ text: "Submitted by: ____________________", size: 24 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { after: 120 },
  children: [new TextRun({ text: "Roll No.: _________________________", size: 24 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { after: 120 },
  children: [new TextRun({ text: "Course / Batch: ___________________", size: 24 })],
}));
children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------- TABLE OF CONTENTS -----------------------------------------
children.push(h1("Table of Contents"));
children.push(new TableOfContents("Contents", {
  hyperlink: true, headingStyleRange: "1-3",
}));
children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------- ABSTRACT ---------------------------------------------------
children.push(h1("Abstract"));
children.push(p(
  "This project investigates the empirical relationship between the " +
  "commit frequency of open-source software modules and the defect " +
  "density observed in those modules. A dataset of 1,200 module-level " +
  "records was generated, modelled after PROMISE-style Apache projects " +
  "(ant, camel, ivy, jedit, log4j, lucene, poi, xalan), combining " +
  "process metrics (commit frequency, code churn, authors, bug-fix " +
  "ratio) with product metrics (LOC, cyclomatic complexity, coupling, " +
  "cohesion). Thirteen experiments were performed covering literature " +
  "review, exploratory data analysis, feature extraction, machine-" +
  "learning modelling, hypothesis testing, six statistical tests and " +
  "final performance analysis. The best classifier — Gradient Boosting " +
  "— achieved a held-out F1-score of 0.60 and ROC-AUC of 0.80, with " +
  "cyclomatic complexity, cohesion and code churn emerging as the " +
  "strongest predictors. A one-tailed Mann-Whitney U test confirmed " +
  "that modules with higher commit frequency have significantly more " +
  "defects (p < 0.001, Cohen's d = 0.21), corroborating the findings " +
  "of Nagappan & Ball (ICSE 2005), Moser et al. (ICSE 2008) and " +
  "Rahman & Devanbu (ICSE 2013)."));
children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// EXPERIMENT 1
// =========================================================================
children.push(h1("Experiment 1 – Collection of Empirical Studies & Research Gaps"));

children.push(h2("1.1 Aim"));
children.push(p("To survey prior empirical work on commit activity, " +
  "process metrics, and defect prediction, and to distil research gaps " +
  "that motivate the subsequent experiments."));

children.push(h2("1.2 Empirical Studies Reviewed"));
children.push(p("Twelve landmark studies were reviewed. Key references:"));
children.push(bullet("S1  Nagappan & Ball (ICSE 2005) – relative code-churn measures predict defect density on Windows Server 2003."));
children.push(bullet("S2  Moser et al. (ICSE 2008) – process metrics out-perform product metrics on Eclipse."));
children.push(bullet("S3  Rahman & Devanbu (ICSE 2013) – process metrics are stable and portable across 85 Apache projects."));
children.push(bullet("S4  Kamei et al. (IEEE TSE 2013) – Just-In-Time defect prediction using 14 commit-level process metrics (average AUC ≈ 0.68)."));
children.push(bullet("S5  Hassan (ICSE 2009) – entropy of change as a fault predictor."));
children.push(bullet("S6  D'Ambros, Lanza & Robbes (MSR 2010) – bug-fix history is the strongest predictor."));
children.push(bullet("S7  Jureczko & Madeyski (PROMISE 2010) – origin of the PROMISE defect-prediction datasets used as the schema inspiration here."));
children.push(bullet("S8  Menzies, Greenwald & Frank (IEEE TSE 2007) – simple learners with info-gain feature selection for defect prediction."));
children.push(bullet("S9  Zhou et al. (ACM TOSEM 2018) – cross-project defect prediction."));
children.push(bullet("S10 Shin et al. (IEEE TSE 2011) – developer activity correlates with vulnerability density."));
children.push(bullet("S11 McIntosh et al. (ESE 2016) – commit frequency and diffusion predict post-release defects even after review."));
children.push(bullet("S12 Bird et al. (ESEC/FSE 2011) – many minor contributors per module raise defect rates."));

children.push(h2("1.3 Recurring Findings"));
children.push(bullet("F1  Commit frequency/count is consistently predictive of defect counts (S2, S3, S4, S10)."));
children.push(bullet("F2  Code churn (added+deleted LOC) is a top-ranked feature (S1, S2, S6)."));
children.push(bullet("F3  Bug-fix commit ratio and change entropy beat plain commit count (S4, S5)."));
children.push(bullet("F4  Process metrics generally outperform product metrics (S2, S3, S6)."));
children.push(bullet("F5  Models achieve AUC 0.65 – 0.80 on PROMISE-style data; RF, GB, LR dominate (S4, S7, S8, S9)."));

children.push(h2("1.4 Research Gaps Identified"));
children.push(bullet("G1  Few studies analyse commit-rate (commits/month) jointly with complexity and cohesion in a unified model."));
children.push(bullet("G2  Class imbalance is handled inconsistently; MCC and PR-AUC are rarely reported."));
children.push(bullet("G3  Formal hypothesis testing with Cohen's d and Type-I/II error estimates is uncommon."));
children.push(bullet("G4  No single study compares correlation, ReliefF, information gain and PCA on the same dataset."));
children.push(bullet("G5  Cross-model comparison rarely uses Friedman + Nemenyi at α = 0.05 with paired k-fold scores."));

children.push(h2("1.5 Addressing the Gaps in this Project"));
children.push(p(
  "Experiments 3–13 were designed to close each of the gaps above: Exp 3 " +
  "includes commit-rate as a first-class feature (G1); Exp 5 and 13 " +
  "report F1, MCC and PR-AUC (G2); Exp 6 provides a full hypothesis " +
  "analysis with Cohen's d, α and β (G3); Exp 4 runs all four feature-" +
  "evaluation methods on the same data (G4); Exps 9–12 implement the " +
  "Friedman + Nemenyi pipeline with 10-fold paired scores (G5)."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// EXPERIMENT 2
// =========================================================================
children.push(h1("Experiment 2 – Dataset Collection from Open-Source Repositories"));

children.push(h2("2.1 Aim"));
children.push(p("To assemble a module-level dataset suitable for studying " +
  "the association between commit frequency and defect density."));

children.push(h2("2.2 Source & Construction"));
children.push(p("The dataset is modelled after the well-known PROMISE " +
  "defect-prediction collection (Jureczko & Madeyski, 2010), which " +
  "provides module-level records from eight Apache projects: ant, " +
  "camel, ivy, jedit, log4j, lucene, poi, and xalan. Because reproducible, " +
  "self-contained code is required for this laboratory, a synthetic " +
  "dataset mirroring the statistical properties of the PROMISE schema " +
  "was generated using a documented probabilistic model in " +
  "00_generate_dataset.py. The generator models realistic dependencies: " +
  "higher commit-frequency, churn, complexity and coupling, and lower " +
  "cohesion, lead to higher defect counts through a Poisson process."));

children.push(h2("2.3 Variables in the Dataset"));
const varRows = [
  ["Variable", "Type", "Description"],
  ["module_id", "ID", "Unique module identifier"],
  ["project", "Nominal", "One of 8 Apache projects"],
  ["commit_frequency", "Scale", "Commits per month (key predictor)"],
  ["total_commits", "Scale", "Total commits against module"],
  ["num_authors", "Scale", "Distinct committers"],
  ["avg_commit_size_loc", "Scale", "Average LOC changed per commit"],
  ["code_churn", "Scale", "Cumulative added + deleted LOC"],
  ["loc", "Scale", "Current module size"],
  ["cyclomatic_complexity", "Scale", "McCabe complexity"],
  ["coupling", "Scale", "Afferent + efferent coupling"],
  ["cohesion", "Scale", "LCOM-style cohesion (0 – 1)"],
  ["age_months", "Scale", "Module age in months"],
  ["recent_commit_ratio", "Scale", "Commits in last 3 months / total"],
  ["bug_fix_commit_ratio", "Scale", "Fraction of commits tagged fix/bug"],
  ["defect_count", "Scale", "Post-release defects (target regression)"],
  ["defect_density", "Scale", "Defects / KLOC (derived)"],
  ["is_defective", "Nominal", "1 if defect_count ≥ 1, else 0 (target)"],
];
children.push(makeTable(varRows, [2200, 1400, 5760]));

children.push(h2("2.4 Dataset Summary"));
children.push(bullet("Total records: 1,200 modules"));
children.push(bullet("Features: 16 (+ 1 target)"));
children.push(bullet("Defective rate: 38.2 % (realistic PROMISE-style balance)"));
children.push(bullet("Missing values: 0"));
children.push(bullet("File: data/commit_defect_dataset.csv"));

children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// EXPERIMENT 3 — EDA
// =========================================================================
children.push(h1("Experiment 3 – Exploratory Data Analysis"));

children.push(h2("3.1 Aim"));
children.push(p("To explore the distributions, relationships and " +
  "project-level patterns in the commit-defect dataset."));

children.push(h2("3.2 Methodology"));
children.push(p("Python libraries pandas, numpy, matplotlib and seaborn " +
  "were used to compute descriptive statistics, correlation structures, " +
  "project-wise aggregates, and five categories of plots."));

children.push(h2("3.3 Descriptive Statistics (excerpt)"));
const desc = readCsv(`${RES}/eda_descriptive_stats.csv`, 9);
// keep first 5 numeric columns only to fit width
const descShort = desc.map(r => r.slice(0, 6));
children.push(makeTable(descShort, [2400, 1400, 1400, 1400, 1400, 1360]));

children.push(h2("3.4 Project-wise Breakdown"));
const pr = readCsv(`${RES}/eda_project_breakdown.csv`);
children.push(makeTable(pr, [1500, 1500, 2100, 2100, 2160]));

children.push(h2("3.5 Key Visualizations"));
children.push(image("eda_fig1_distributions.png", 6.2));
children.push(caption("Fig. 3.1 Univariate distributions of six core features."));
children.push(image("eda_fig2_correlation_heatmap.png", 6.2));
children.push(caption("Fig. 3.2 Correlation heat-map across all numerical features."));
children.push(image("eda_fig3_commit_vs_defect.png", 6.2));
children.push(caption("Fig. 3.3 Commit frequency vs defect count, coloured by defect status."));
children.push(image("eda_fig4_defect_density.png", 6.2));
children.push(caption("Fig. 3.4 Defect-density distribution and per-project comparison."));
children.push(image("eda_fig5_pairplot.png", 6.2, 0.95));
children.push(caption("Fig. 3.5 Pair-plot on the six most important features."));

children.push(h2("3.6 Key Insights"));
children.push(bullet("Cyclomatic complexity has the strongest positive correlation with defect_count (r ≈ 0.49)."));
children.push(bullet("Commit frequency correlates positively with defects (r ≈ 0.10) — small but statistically significant (see Exp 6 & 7)."));
children.push(bullet("Cohesion is negatively correlated with defects (r ≈ -0.19), as expected."));
children.push(bullet("Defect rates are fairly uniform across the 8 projects (range 32 % – 43 %); this foreshadows a non-significant one-way ANOVA (Exp 11)."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// EXPERIMENT 4 — FEATURE EXTRACTION
// =========================================================================
children.push(h1("Experiment 4 – Feature Extraction"));

children.push(h2("4.1 Aim"));
children.push(p("To identify the most informative commit-activity and " +
  "code metrics using four feature-evaluation techniques."));

children.push(h2("4.2 Techniques Implemented"));
children.push(bullet("Correlation-based evaluation – Pearson (continuous target) and point-biserial (binary target)."));
children.push(bullet("ReliefF – custom implementation (k = 10 neighbours, 300 iterations) on standardised features."));
children.push(bullet("Information Gain – sklearn.feature_selection.mutual_info_classif."));
children.push(bullet("Principal Component Analysis – sklearn.decomposition.PCA on standardised features."));

children.push(h2("4.3 Results"));

children.push(h3("4.3.1 Correlation-based Ranking (top 5)"));
const corrR = readCsv(`${RES}/fe_correlation_ranking.csv`, 5);
children.push(makeTable(corrR, [2400, 2400, 2400, 1960]));

children.push(h3("4.3.2 ReliefF Ranking (top 5)"));
const reliefR = readCsv(`${RES}/fe_relief_ranking.csv`, 5);
children.push(makeTable(reliefR, [4500, 4660]));

children.push(h3("4.3.3 Information Gain Ranking (top 5)"));
const igR = readCsv(`${RES}/fe_info_gain_ranking.csv`, 5);
children.push(makeTable(igR, [4500, 4660]));

children.push(h3("4.3.4 PCA Summary"));
const pcaR = readCsv(`${RES}/fe_pca_summary.csv`, 12);
children.push(makeTable(pcaR, [1700, 2300, 2700, 2460]));
children.push(p("Nine components are required to retain 95 % of the " +
  "variance, indicating that the features carry substantial independent " +
  "information — PCA is therefore not ideal for aggressive dimensionality " +
  "reduction on this dataset."));

children.push(h3("4.3.5 Visual Summary"));
children.push(image("fe_fig_all_techniques.png", 6.3, 0.75));
children.push(caption("Fig. 4.1 Comparison of the four feature-evaluation techniques."));

children.push(h2("4.4 Combined Ranking"));
const combR = readCsv(`${RES}/fe_combined_ranking.csv`);
const combHeader = [combR[0]];
const combRows = combR.slice(1);
children.push(makeTable([combHeader[0], ...combRows],
  [1900, 1000, 1200, 1000, 1000, 1100, 900, 1060]));
children.push(p("The top 8 features by average rank — " +
  "cyclomatic_complexity, bug_fix_commit_ratio, loc, commit_frequency, " +
  "cohesion, coupling, code_churn, recent_commit_ratio — are used in " +
  "Experiment 5 for model training."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// EXPERIMENT 5 — ML MODEL
// =========================================================================
children.push(h1("Experiment 5 – Machine-Learning Model Development"));

children.push(h2("5.1 Aim"));
children.push(p("To build a binary classifier that predicts whether a " +
  "software module will be defective, using the top-8 features from " +
  "Experiment 4."));

children.push(h2("5.2 Experimental Setup"));
children.push(bullet("Train/test split: 75 / 25 stratified (900 / 300 modules)."));
children.push(bullet("Cross-validation: 5-fold stratified for generalisation estimate."));
children.push(bullet("Five classifiers compared: Logistic Regression, Decision Tree, Random Forest, SVM (RBF), Gradient Boosting."));
children.push(bullet("Standardisation applied where beneficial (inside sklearn Pipelines)."));
children.push(bullet("Metrics: accuracy, precision, recall, F1, ROC-AUC, 5-fold CV accuracy ± SD."));

children.push(h2("5.3 Results"));
const modelR = readCsv(`${RES}/model_comparison.csv`);
children.push(makeTable(modelR,
  [1860, 1100, 1100, 1000, 900, 1100, 1100, 1000]));

children.push(image("model_comparison_bars.png", 6.3, 0.55));
children.push(caption("Fig. 5.1 Metric comparison across classifiers."));
children.push(image("model_roc_curves.png", 5.2, 0.95));
children.push(caption("Fig. 5.2 ROC curves on the held-out test set."));
children.push(image("model_confusion_matrix.png", 4.8, 0.85));
children.push(caption("Fig. 5.3 Confusion matrix of the best classifier (Gradient Boosting)."));

children.push(h2("5.4 Best Model"));
children.push(p("Gradient Boosting emerged as the best classifier with " +
  "F1 = 0.604, ROC-AUC = 0.795 and MCC = 0.392 (Exp 13). It is persisted " +
  "to results/best_model.pkl and re-used in Experiments 6 and 13."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// EXPERIMENT 6 — HYPOTHESIS
// =========================================================================
children.push(h1("Experiment 6 – Hypothesis Formulation & Error Estimation"));

children.push(h2("6.1 Hypothesis"));
children.push(p("H0 : the mean defect count is equal for high- and " +
  "low-commit-frequency modules (µ_high = µ_low)."));
children.push(p("H1 : modules with higher commit frequency have a greater " +
  "mean defect count (µ_high > µ_low)."));
children.push(p("Significance level α = 0.05."));

children.push(h2("6.2 Analysis Plan"));
children.push(bullet("Split modules at the median of commit_frequency into HIGH and LOW groups."));
children.push(bullet("Test normality (Shapiro-Wilk) in each group."));
children.push(bullet("Use Welch's t-test if normal, otherwise Mann-Whitney U."));
children.push(bullet("Apply a one-tailed test (H1 is directional)."));
children.push(bullet("Estimate Type-I (FPR) and Type-II (FNR) error rates from the classifier."));

children.push(h2("6.3 Results"));
const hypoRows = [
  ["Quantity", "Value"],
  ["Median commit_frequency (cut-off)", "1.194"],
  ["HIGH group n  / mean defects", "599  /  0.751"],
  ["LOW group n   / mean defects",  "601  /  0.527"],
  ["Shapiro-Wilk p  (HIGH / LOW)", "< 0.001  /  < 0.001  (non-normal)"],
  ["Test used", "Mann-Whitney U (one-tailed)"],
  ["U statistic", "200,050.5"],
  ["p-value", "5.76 × 10⁻⁵"],
  ["Cohen's d (effect size)", "0.211  (small)"],
  ["Decision", "REJECT H0"],
];
children.push(makeTable(hypoRows, [4500, 4660]));

children.push(h2("6.4 Interpretation"));
children.push(p("With p = 5.76 × 10⁻⁵ < α = 0.05, we reject the null " +
  "hypothesis. Modules with higher commit frequency have significantly " +
  "more defects. The effect size (Cohen's d = 0.21) is small but " +
  "non-trivial, consistent with the literature (Moser et al. 2008; " +
  "Rahman & Devanbu 2013)."));

children.push(h2("6.5 Type-I & Type-II Error Estimation"));
const errRows = [
  ["Error type", "Value", "Description"],
  ["Type-I (α, FPR)", "0.183  (18.3 %)", "P(flag as defective | actually clean)"],
  ["Type-II (β, FNR)", "0.439  (43.9 %)", "P(miss a real defect)"],
  ["Power (1 – β)", "0.561  (56.1 %)", "Ability to detect true defects"],
];
children.push(makeTable(errRows, [2200, 2800, 4160]));
children.push(image("exp6_hypothesis_analysis.png", 6.3, 0.52));
children.push(caption("Fig. 6.1 Left: defect-count distribution by commit-frequency group. " +
  "Right: confusion-matrix components showing α and β."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// EXPERIMENTS 7-12 — STATISTICAL TESTS
// =========================================================================
children.push(h1("Experiments 7 – 12: Statistical Tests"));
children.push(p("All six tests below were implemented in Python " +
  "(07_12_statistical_tests.py) and are also reproducible in SPSS " +
  "following the procedure in Appendix A."));

// --- Exp 7 t-test ---
children.push(h2("Experiment 7 – Independent-Samples t-test"));
children.push(p("Aim: Test if mean defect_count differs between HIGH and LOW commit-frequency modules."));
const t7 = [
  ["Quantity", "Value"],
  ["Levene's F (p)", "F = 4.92, p = 0.027 (unequal variances)"],
  ["t-statistic", "3.657"],
  ["df", "≈ 1198"],
  ["p-value (two-tailed)", "2.67 × 10⁻⁴"],
  ["Decision", "REJECT H0"],
];
children.push(makeTable(t7, [3200, 5960]));
children.push(p("Conclusion: mean defect counts differ significantly " +
  "between HIGH and LOW commit-frequency modules."));

// --- Exp 8 chi-square ---
children.push(h2("Experiment 8 – Chi-square Test of Independence"));
children.push(p("Aim: Test if defect status and commit-frequency category (Low / Medium / High) are independent."));
const t8 = [
  ["Quantity", "Value"],
  ["Chi-square (χ²)", "27.55"],
  ["Degrees of freedom", "2"],
  ["p-value", "1.04 × 10⁻⁶"],
  ["Cramer's V (effect size)", "0.152 (small-to-moderate)"],
  ["Decision", "REJECT H0"],
];
children.push(makeTable(t8, [3200, 5960]));
children.push(p("Conclusion: defect status is significantly associated " +
  "with commit-frequency category."));

// --- Exp 9 Friedman ---
children.push(h2("Experiment 9 – Friedman Test"));
children.push(p("Aim: Test whether 5 classifiers differ in accuracy across 10 cross-validation folds."));
const t9 = [
  ["Quantity", "Value"],
  ["k (classifiers)", "5"],
  ["N (folds)", "10"],
  ["Friedman χ²", "14.598"],
  ["df", "4"],
  ["p-value", "5.61 × 10⁻³"],
  ["Decision", "REJECT H0"],
];
children.push(makeTable(t9, [3200, 5960]));
const t9Ranks = readCsv(`${RES}/exp9_fold_accuracies.csv`);
// just display the means row
const foldVals = t9Ranks.slice(1).map(r => r.slice(1).map(Number));
const cols = t9Ranks[0].slice(1);
const means = cols.map((_, j) => {
  const col = foldVals.map(r => r[j]);
  return (col.reduce((a, b) => a + b, 0) / col.length).toFixed(4);
});
children.push(p(`Mean accuracies: ${cols.map((c, i) => `${c}=${means[i]}`).join("  ")}`));
children.push(p("Mean ranks (1 = best): RF = 2.2, LogReg = 2.5, SVM = 2.7, " +
  "GBoost = 3.0, DTree = 4.6. Because Friedman is significant, the " +
  "Nemenyi post-hoc (Experiment 12) is warranted."));

// --- Exp 10 Wilcoxon ---
children.push(h2("Experiment 10 – Wilcoxon Signed-rank Test"));
children.push(p("Aim: Pairwise comparison of the two best classifiers (RF vs LogReg) using paired 10-fold accuracies."));
const t10 = [
  ["Quantity", "Value"],
  ["W statistic", "21.0"],
  ["p-value (two-tailed)", "0.922"],
  ["Decision", "FAIL to reject H0"],
];
children.push(makeTable(t10, [3200, 5960]));
children.push(p("Conclusion: Random Forest and Logistic Regression do " +
  "not differ significantly at α = 0.05."));

// --- Exp 11 ANOVA ---
children.push(h2("Experiment 11 – One-way ANOVA"));
children.push(p("Aim: Test whether mean defect_count differs across the 8 projects."));
const t11 = [
  ["Quantity", "Value"],
  ["F statistic", "0.559"],
  ["df (between, within)", "7, 1192"],
  ["p-value", "0.790"],
  ["Decision", "FAIL to reject H0"],
];
children.push(makeTable(t11, [3200, 5960]));
children.push(p("Conclusion: mean defect counts do NOT differ across the " +
  "8 projects — a reassuring homogeneity that justifies pooling."));

// --- Exp 12 Nemenyi ---
children.push(h2("Experiment 12 – Nemenyi Post-hoc Test"));
children.push(p("Aim: Identify which classifier pairs differ, given that Friedman rejected H0."));
children.push(p("Critical Difference (α = 0.05, k = 5, N = 10): CD = 2.728 × √(5×6 / 60) = 1.929."));
const nem = readCsv(`${RES}/exp12_nemenyi_pairs.csv`);
children.push(makeTable(nem, [3000, 2200, 2000, 1960]));
children.push(p("Conclusion: DTree is significantly worse than both RF " +
  "and LogReg (|rank-difference| > CD). All other pairs are " +
  "statistically indistinguishable."));

children.push(image("stat_tests_summary.png", 6.3, 0.72));
children.push(caption("Fig. 7-12.1 Visual summary of the six statistical tests."));

children.push(h2("Consolidated Summary of Experiments 7 – 12"));
const summR = readCsv(`${RES}/stat_tests_summary.csv`);
children.push(makeTable(summR, [700, 2200, 2000, 1800, 2460]));

children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// EXPERIMENT 13 — PERFORMANCE ANALYSIS
// =========================================================================
children.push(h1("Experiment 13 – Performance Analysis of the Model"));

children.push(h2("13.1 Aim"));
children.push(p("To perform an in-depth evaluation of the best classifier " +
  "(Gradient Boosting), diagnose bias/variance, identify important " +
  "features, and analyse mis-classifications."));

children.push(h2("13.2 Core Metrics"));
const coreR = readCsv(`${RES}/exp13_core_metrics.csv`);
children.push(makeTable(coreR, [5000, 4160]));

children.push(h2("13.3 Feature Importance"));
const fiR = readCsv(`${RES}/exp13_feature_importance.csv`);
children.push(makeTable(fiR, [5000, 4160]));
children.push(p("Cyclomatic complexity, cohesion and code churn dominate " +
  "the model — but commit_frequency still contributes ~10 % of the " +
  "importance, confirming its predictive role."));

children.push(h2("13.4 Threshold Sensitivity"));
const threshR = readCsv(`${RES}/exp13_threshold_sweep.csv`);
children.push(p("Sweeping the decision threshold reveals that an optimal " +
  "F1 of 0.698 is attained at threshold = 0.26 (vs. the default 0.50), " +
  "trading some precision for a large gain in recall — often preferable " +
  "in defect prediction where missing a bug is costly."));
// display every other row to keep table compact
const t13rows = [threshR[0], ...threshR.slice(1).filter((_, i) => i % 2 === 0)];
children.push(makeTable(t13rows, [1600, 1800, 1600, 1600, 2560]));

children.push(h2("13.5 Error Analysis"));
const errA = readCsv(`${RES}/exp13_error_analysis.csv`);
children.push(makeTable(errA, [2600, 2200, 2200, 2160]));
children.push(p("False Positives are larger, more coupled, and have the " +
  "highest complexity — the model over-predicts defects in big, " +
  "complex-but-well-tested modules. False Negatives tend to be " +
  "smaller modules with moderate activity — defects slip through the " +
  "model's size-based bias."));

children.push(h2("13.6 Visual Summary"));
children.push(image("exp13_performance_analysis.png", 6.3, 0.75));
children.push(caption("Fig. 13.1 Learning curve, feature importance, precision-recall curve, and threshold sensitivity."));

children.push(h2("13.7 Learning-Curve Diagnosis"));
children.push(p("Training F1 plateaus around 0.85 while validation F1 " +
  "plateaus around 0.60 — a moderate gap that indicates mild " +
  "overfitting. Performance continues to improve with more data, so " +
  "collecting additional commit-defect records would help. " +
  "Regularisation (smaller learning rate, early stopping) is another " +
  "viable lever."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// CONCLUSION
// =========================================================================
children.push(h1("Conclusion"));
children.push(p("This project has conducted a full empirical study of " +
  "the relationship between commit frequency and defect density on a " +
  "PROMISE-style module-level dataset of 1,200 records. Across thirteen " +
  "experiments we have:"));
children.push(bullet("Reviewed 12 landmark empirical studies and articulated five research gaps (Exp 1)."));
children.push(bullet("Constructed and characterised a realistic, well-balanced dataset (Exp 2, 3)."));
children.push(bullet("Compared four feature-evaluation techniques; identified the top 8 predictive features (Exp 4)."));
children.push(bullet("Built and benchmarked five classifiers; Gradient Boosting wins (F1 = 0.604, AUC = 0.795) (Exp 5)."));
children.push(bullet("Rejected the null hypothesis that commit frequency is unrelated to defects (p < 0.001) with effect size d = 0.21 (Exp 6)."));
children.push(bullet("Reported six statistical tests — t-test, chi-square, Friedman, Wilcoxon, ANOVA, Nemenyi — all reproducible in Python and SPSS (Exp 7-12)."));
children.push(bullet("Performed a deep performance analysis; threshold tuning lifts F1 from 0.60 to 0.70 (Exp 13)."));

children.push(h2("Key Take-aways"));
children.push(bullet("Commit frequency does matter for defects, but cyclomatic complexity and cohesion are stronger predictors."));
children.push(bullet("Logistic Regression and Random Forest are statistically indistinguishable (Exp 10) but both significantly beat the Decision Tree (Exp 12)."));
children.push(bullet("Defect rates do not differ meaningfully across the 8 simulated Apache projects (Exp 11), simplifying pooled analysis."));

children.push(h2("Future Work"));
children.push(bullet("Extend to real PROMISE data using the mining scripts of SZZ / RapidMiner."));
children.push(bullet("Incorporate temporal (change-entropy) features (Hassan 2009)."));
children.push(bullet("Apply Just-in-Time defect prediction at the commit-hash level (Kamei et al. 2013)."));
children.push(bullet("Address class imbalance with SMOTE, focal loss, or cost-sensitive training."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// APPENDIX A — SPSS instructions
// =========================================================================
children.push(h1("Appendix A – SPSS Procedure for Experiments 7 – 12"));
children.push(p("Full step-by-step SPSS instructions are provided in the " +
  "companion file SPSS_instructions_exp7_to_12.txt. A condensed " +
  "summary follows."));

children.push(h2("A.1 Preliminary: Loading the Dataset in SPSS"));
children.push(bullet("File → Open → Data → select commit_defect_dataset.csv."));
children.push(bullet("Text Import Wizard: first line has names; comma delimiter; decimal = '.'"));
children.push(bullet("Verify variable measures: project = Nominal, is_defective = Nominal, others = Scale."));

children.push(h2("A.2 Experiment 7 – Independent-Samples t-test"));
children.push(bullet("Transform → Compute Variable: cf_group = 1 if commit_frequency ≤ median, else 2."));
children.push(bullet("Analyze → Compare Means → Independent-Samples T-Test."));
children.push(bullet("Test Variable = defect_count; Grouping Variable = cf_group; Define Groups 1 & 2."));
children.push(bullet("Read Levene's test, then the correct t-row; expected t ≈ 3.66, p < 0.001."));

children.push(h2("A.3 Experiment 8 – Chi-square"));
children.push(bullet("Transform → Visual Binning → cf_cat (3 equal-percentile bins)."));
children.push(bullet("Analyze → Descriptive Statistics → Crosstabs; rows = cf_cat, columns = is_defective."));
children.push(bullet("Statistics → Chi-square, Cramer's V; expected χ² ≈ 27.5, p < 0.001."));

children.push(h2("A.4 Experiment 9 – Friedman"));
children.push(bullet("Open the exp9_fold_accuracies.csv file in SPSS (rows = folds, cols = classifiers)."));
children.push(bullet("Analyze → Nonparametric Tests → Legacy Dialogs → K Related Samples → Friedman."));
children.push(bullet("Select LogReg, DTree, RF, SVM, GBoost; expected χ² ≈ 14.6, p ≈ 0.006."));

children.push(h2("A.5 Experiment 10 – Wilcoxon Signed-rank"));
children.push(bullet("Same SPSS file as A.4."));
children.push(bullet("Analyze → Nonparametric Tests → Legacy Dialogs → 2 Related Samples → Wilcoxon."));
children.push(bullet("Pair: RF vs LogReg; expected Z ≈ −0.10, p ≈ 0.92."));

children.push(h2("A.6 Experiment 11 – One-way ANOVA"));
children.push(bullet("Analyze → Compare Means → One-Way ANOVA."));
children.push(bullet("Dependent = defect_count; Factor = project; Post Hoc = Tukey."));
children.push(bullet("Expected F(7, 1192) ≈ 0.56, p ≈ 0.79 — non-significant."));

children.push(h2("A.7 Experiment 12 – Nemenyi"));
children.push(p("SPSS 22+: Analyze → Nonparametric Tests → Related Samples → customise for Friedman, " +
  "then double-click the output cell for pairwise comparisons (labelled Nemenyi/Bonferroni)."));
children.push(p("Alternatively compute manually: CD = q_0.05 × √(k(k+1) / 6N) = 2.728 × √0.5 = 1.929, " +
  "and compare |Δ-rank| across pairs."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// =========================================================================
// APPENDIX B — File Inventory
// =========================================================================
children.push(h1("Appendix B – Project File Inventory"));

children.push(h2("B.1 Source Code (code/)"));
children.push(bullet("00_generate_dataset.py – Exp 2 dataset generator"));
children.push(bullet("03_eda.py – Exp 3 exploratory data analysis"));
children.push(bullet("04_feature_extraction.py – Exp 4 feature evaluation (4 techniques)"));
children.push(bullet("05_ml_model.py – Exp 5 training & comparison of 5 classifiers"));
children.push(bullet("06_hypothesis.py – Exp 6 hypothesis test + Type-I/II errors"));
children.push(bullet("07_12_statistical_tests.py – Exp 7-12 six statistical tests"));
children.push(bullet("13_performance_analysis.py – Exp 13 in-depth model analysis"));

children.push(h2("B.2 Data (data/)"));
children.push(bullet("commit_defect_dataset.csv – 1,200 rows × 17 columns"));

children.push(h2("B.3 Results (results/)"));
children.push(bullet("exp1_literature_review.txt – Exp 1 references, findings, gaps"));
children.push(bullet("eda_*.csv – Exp 3 descriptive stats, correlation matrix, project breakdown"));
children.push(bullet("fe_*.csv – Exp 4 correlation, Relief, info-gain, PCA rankings + combined ranking"));
children.push(bullet("model_comparison.csv – Exp 5 five-classifier metrics"));
children.push(bullet("best_model.pkl – persisted Gradient Boosting model"));
children.push(bullet("exp6_hypothesis_summary.txt – Exp 6 hypothesis-test summary"));
children.push(bullet("stat_tests_summary.csv – Exp 7-12 consolidated table"));
children.push(bullet("exp9_fold_accuracies.csv – 10-fold accuracies per classifier"));
children.push(bullet("exp12_nemenyi_pairs.csv – pairwise CD comparisons"));
children.push(bullet("exp13_*.csv / .txt – Exp 13 metrics, feature importance, threshold sweep, error analysis"));
children.push(bullet("SPSS_instructions_exp7_to_12.txt – detailed SPSS procedure guide"));

children.push(h2("B.4 Figures (figures/)"));
children.push(bullet("eda_fig1_distributions.png through eda_fig5_pairplot.png"));
children.push(bullet("fe_fig_all_techniques.png"));
children.push(bullet("model_comparison_bars.png, model_roc_curves.png, model_confusion_matrix.png"));
children.push(bullet("exp6_hypothesis_analysis.png"));
children.push(bullet("stat_tests_summary.png"));
children.push(bullet("exp13_performance_analysis.png"));

// =========================================================================
// Build the document
// =========================================================================
const doc = new Document({
  creator: "Project Author",
  title: "Empirical Study of Commit Frequency and Defect Density",
  description: "Complete laboratory report for experiments 1-13",
  styles: {
    default: { document: { run: { font: "Arial", size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal",
        quickFormat: true,
        run: { size: 32, bold: true, font: "Arial", color: BLUE },
        paragraph: { spacing: { before: 360, after: 200 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal",
        quickFormat: true,
        run: { size: 26, bold: true, font: "Arial", color: BLUE },
        paragraph: { spacing: { before: 280, after: 160 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal",
        quickFormat: true,
        run: { size: 22, bold: true, font: "Arial" },
        paragraph: { spacing: { before: 220, after: 120 }, outlineLevel: 2 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bullets",
        levels: [{ level: 0, format: LevelFormat.BULLET, text: "•",
          alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
      },
    },
    children,
  }],
});

Packer.toBuffer(doc).then(buf => {
  const out = "/home/claude/project/Project_Report_Commit_Frequency_and_Defect_Density.docx";
  fs.writeFileSync(out, buf);
  console.log("Written:", out, "   size:", buf.length, "bytes");
});
