"""Build the COM4303 Assignment 3 Jupyter Notebook cleanly using nbformat."""

import os
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(text: str):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text: str):
    cells.append(nbf.v4.new_code_cell(text.strip()))


# Title & Section 1
md("""
# Student Academic Performance Analysis and Prediction Using Machine Learning
**Course:** COM4303 – Data Science (Assignment 3)  
**Domain:** Education | **Task:** Supervised Binary Classification | **Dataset:** UCI Student Performance (`student-por.csv`)

---

## 1. Problem Formulation

### 1.1 Background & Main Problem
Academic institutions often identify struggling students only after formal examination results are published, leaving limited time for proactive intervention. In secondary education, final academic outcomes are shaped not only by prior grades, but also by study habits, school attendance, family educational support, previous class failures, and social behaviors.

This project investigates whether **non-grade student characteristics** can predict if a student is **at risk of failing** (`G3 < 10`) without relying on previous period examination grades. To prevent grade-based target leakage and isolate non-grade predictors, first- and second-period grades (`G1` and `G2`) are strictly excluded from the feature set.

### 1.2 Research Question
> *Can supervised machine learning predict whether a student is at risk of failing based on their study habits, attendance, family background, and other non-grade characteristics?*

### 1.3 Objectives & Originality
1. Identify non-grade factors associated with students' final academic status.
2. Acquire, inspect, and preprocess the UCI Portuguese-language Student Performance dataset (`student-por.csv`).
3. Perform Exploratory Data Analysis (EDA) across study time, absences, family support, prior failures, and numerical correlations.
4. Train and compare **Logistic Regression**, **Decision Tree**, and **Random Forest** classifiers inside leakage-free pipelines.
5. Prioritize **Recall for the At-Risk class** alongside Accuracy, Precision, and F1-score, since missing an at-risk student is costlier than a false alarm.
6. Extract top predictive features and interpret findings for educational decision-making.
""")

# Section 2: Data Acquisition & Preprocessing
md("""
## 2. Data Acquisition & Preprocessing

The dataset is sourced from the **UCI Machine Learning Repository** (*Student Performance*, Cortez & Silva, 2008). We use `student-por.csv`, which contains **649 student records** and **33 attributes** collected from two Portuguese secondary schools (Gabriel Pereira and Mousinho da Silveira).
""")

code("""
import json
import os
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", context="notebook")
os.makedirs("figures", exist_ok=True)
os.makedirs("results", exist_ok=True)

RANDOM_STATE = 42
""")

code("""
# Load the official UCI Portuguese student performance dataset
df = pd.read_csv("data/student-por.csv", sep=";")
RAW_ROWS, RAW_COLS = df.shape
print(f"Dataset shape: {RAW_ROWS} rows x {RAW_COLS} columns")
df.head()
""")

code("""
# Inspect data types, missing values, duplicates, and numeric ranges
print("Missing values per column (total):", int(df.isnull().sum().sum()))
print("Duplicate rows:", int(df.duplicated().sum()))
print("\\nData types summary:")
print(df.dtypes.value_counts())
print("\\nNumeric summary:")
display(df.describe().T[["count", "mean", "std", "min", "50%", "max"]])
""")

code("""
# Define binary target variable: 1 = At risk of failing (G3 < 10), 0 = Passing (G3 >= 10)
df["academic_status"] = (df["G3"] < 10).astype(int)
df["status_label"] = df["academic_status"].map({0: "Passing (G3 >= 10)", 1: "At Risk (G3 < 10)"})

status_counts = df["academic_status"].value_counts().sort_index()
status_pct = (df["academic_status"].value_counts(normalize=True).sort_index() * 100).round(2)
print("Target distribution:")
for k in [0, 1]:
    label = "Passing (0)" if k == 0 else "At Risk (1)"
    print(f"  {label}: {status_counts[k]} students ({status_pct[k]}%)")

# Exclude G1, G2, and G3 from input features to avoid grade leakage
leakage_cols = ["G1", "G2", "G3", "academic_status", "status_label"]
X = df.drop(columns=leakage_cols)
y = df["academic_status"]

assert not any(col in X.columns for col in ["G1", "G2", "G3"]), "Grade columns leaked into X!"

numerical_features = X.select_dtypes(include=[np.number]).columns.tolist()
categorical_features = X.select_dtypes(exclude=[np.number]).columns.tolist()

print(f"\\nInput features: {X.shape[1]} ({len(numerical_features)} numerical, {len(categorical_features)} categorical)")
print("Numerical:", numerical_features)
print("Categorical:", categorical_features)
""")

# Section 3A: EDA
md("""
## 3. Exploratory Data Analysis (EDA) & AI Techniques

### 3.1 Exploratory Data Analysis
We inspect six core relationships:
- **A.** Overall academic performance distribution (Passing vs. At Risk)
- **B.** Weekly study time (`studytime`) vs. academic outcomes
- **C.** School absences (`absences`) vs. academic outcomes
- **D.** Family educational support (`famsup`) vs. academic outcomes
- **E.** Previous class failures (`failures`) vs. academic outcomes
- **F.** Numerical feature correlations with `academic_status`
""")

code("""
# A. Academic Performance Distribution (Visualization 1)
fig, ax = plt.subplots(figsize=(6.8, 4.4))
labels = ["Passing (G3 >= 10)", "At Risk of Failing (G3 < 10)"]
counts = [int(status_counts[0]), int(status_counts[1])]
colors = ["#2E86AB", "#D9534F"]

bars = ax.bar(labels, counts, color=colors, width=0.52, edgecolor="black", linewidth=0.6)
for bar, cnt in zip(bars, counts):
    pct = cnt / len(df) * 100
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 10,
        f"{cnt} ({pct:.1f}%)",
        ha="center",
        va="bottom",
        fontsize=10.5,
        fontweight="bold",
    )

ax.set_title("Academic Performance Distribution (UCI Student-Por, n = 649)", fontsize=12, fontweight="bold", pad=12)
ax.set_ylabel("Number of Students", fontsize=10.5)
ax.set_ylim(0, max(counts) * 1.16)
ax.grid(axis="x", visible=False)
plt.tight_layout()
plt.savefig("figures/01_academic_performance_distribution.png", dpi=300)
plt.show()
""")

code("""
# B. Study Time and Academic Performance (Visualization 2)
study_map = {1: "< 2 hrs", 2: "2–5 hrs", 3: "5–10 hrs", 4: "> 10 hrs"}
study_summary = (
    df.groupby("studytime")["academic_status"]
    .agg(total="count", at_risk="sum", at_risk_rate="mean")
    .reset_index()
)
study_summary["study_label"] = study_summary["studytime"].map(study_map)
study_summary["at_risk_pct"] = study_summary["at_risk_rate"] * 100
study_summary["passing"] = study_summary["total"] - study_summary["at_risk"]
display(study_summary[["study_label", "total", "passing", "at_risk", "at_risk_pct"]])

fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.3))

# Left: Stacked counts
axes[0].bar(study_summary["study_label"], study_summary["passing"], label="Passing", color="#2E86AB", edgecolor="black", linewidth=0.5)
axes[0].bar(study_summary["study_label"], study_summary["at_risk"], bottom=study_summary["passing"], label="At Risk", color="#D9534F", edgecolor="black", linewidth=0.5)
axes[0].set_title("Student Outcomes by Weekly Study Time", fontsize=11, fontweight="bold")
axes[0].set_xlabel("Weekly Study Time")
axes[0].set_ylabel("Number of Students")
axes[0].legend(frameon=True)
axes[0].grid(axis="x", visible=False)

# Right: At-risk percentage
bars = axes[1].bar(study_summary["study_label"], study_summary["at_risk_pct"], color="#E67E22", edgecolor="black", linewidth=0.5)
for bar, pct in zip(bars, study_summary["at_risk_pct"]):
    axes[1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.6, f"{pct:.1f}%", ha="center", va="bottom", fontsize=9.5, fontweight="bold")
axes[1].set_title("At-Risk Rate (%) by Weekly Study Time", fontsize=11, fontweight="bold")
axes[1].set_xlabel("Weekly Study Time")
axes[1].set_ylabel("At-Risk Rate (%)")
axes[1].set_ylim(0, max(study_summary["at_risk_pct"]) * 1.22)
axes[1].grid(axis="x", visible=False)

plt.tight_layout()
plt.savefig("figures/02_study_time_analysis.png", dpi=300)
plt.show()
""")

code("""
# C. School Attendance (Absences) and Performance (Visualization 3)
absence_stats = df.groupby("status_label")["absences"].agg(["count", "mean", "median", "std", "max"])
display(absence_stats)

fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.3))

sns.boxplot(
    data=df,
    x="status_label",
    y="absences",
    palette={"Passing (G3 >= 10)": "#2E86AB", "At Risk (G3 < 10)": "#D9534F"},
    ax=axes[0],
    width=0.48,
)
axes[0].set_title("Absences Distribution by Academic Status", fontsize=11, fontweight="bold")
axes[0].set_xlabel("")
axes[0].set_ylabel("Number of School Absences")

# Grouped absence bins for clearer failure-rate comparison
df["absence_bin"] = pd.cut(df["absences"], bins=[-1, 0, 4, 9, 100], labels=["0", "1–4", "5–9", "10+"])
abs_bin_summary = df.groupby("absence_bin", observed=False)["academic_status"].agg(["count", "mean"]).reset_index()
abs_bin_summary["pct"] = abs_bin_summary["mean"] * 100

bars = axes[1].bar(abs_bin_summary["absence_bin"].astype(str), abs_bin_summary["pct"], color="#8E44AD", edgecolor="black", linewidth=0.5)
for bar, pct, cnt in zip(bars, abs_bin_summary["pct"], abs_bin_summary["count"]):
    axes[1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.6, f"{pct:.1f}%\\n(n={cnt})", ha="center", va="bottom", fontsize=9, fontweight="bold")
axes[1].set_title("At-Risk Rate (%) by Absence Bracket", fontsize=11, fontweight="bold")
axes[1].set_xlabel("School Absences Bracket")
axes[1].set_ylabel("At-Risk Rate (%)")
axes[1].set_ylim(0, max(abs_bin_summary["pct"]) * 1.28)
axes[1].grid(axis="x", visible=False)

plt.tight_layout()
plt.savefig("figures/03_attendance_analysis.png", dpi=300)
plt.show()
""")

code("""
# D & E. Family Educational Support and Previous Class Failures
famsup_summary = df.groupby("famsup")["academic_status"].agg(total="count", at_risk="sum", at_risk_rate="mean")
famsup_summary["at_risk_pct"] = (famsup_summary["at_risk_rate"] * 100).round(2)
print("D. Family Educational Support (famsup) vs. Academic Status:")
display(famsup_summary)

failures_summary = df.groupby("failures")["academic_status"].agg(total="count", at_risk="sum", at_risk_rate="mean")
failures_summary["at_risk_pct"] = (failures_summary["at_risk_rate"] * 100).round(2)
print("\\nE. Previous Class Failures vs. Academic Status:")
display(failures_summary)
""")

code("""
# F. Numerical Correlation Heatmap (Visualization 4)
corr_cols = numerical_features + ["academic_status"]
corr_matrix = df[corr_cols].corr()

fig, ax = plt.subplots(figsize=(10.2, 8.2))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
sns.heatmap(
    corr_matrix,
    mask=mask,
    annot=True,
    fmt=".2f",
    cmap="RdBu_r",
    center=0,
    vmin=-0.6,
    vmax=0.6,
    square=True,
    linewidths=0.4,
    cbar_kws={"shrink": 0.8},
    annot_kws={"size": 8},
    ax=ax,
)
ax.set_title("Correlation Heatmap of Numerical Attributes and Academic Status", fontsize=12, fontweight="bold", pad=12)
plt.tight_layout()
plt.savefig("figures/04_correlation_heatmap.png", dpi=300)
plt.show()

print("Top correlations with academic_status:")
display(corr_matrix["academic_status"].drop("academic_status").sort_values(ascending=False).to_frame("pearson_r"))
""")

# Section 3B: Machine Learning Setup
md("""
### 3.2 Machine Learning Methodology & Pipelines

We evaluate a **Majority-Class Baseline** (`DummyClassifier(strategy="most_frequent")`, which always predicts *Passing*) alongside three supervised binary classifiers trained on the **exact same 80% / 20% stratified split** (`n_train = 519`, `n_test = 130`):
1. **Majority Baseline (Always Passing)** — benchmark showing the accuracy trap (`84.62%` test accuracy, `0.0000` at-risk recall)
2. **Logistic Regression** (linear probability baseline)
3. **Decision Tree Classifier** (interpretable rule-based model, regularized via `max_depth=5`, `min_samples_leaf=5`)
4. **Random Forest Classifier** (300-tree ensemble, regularized via `max_depth=5`, `min_samples_leaf=4`)

Because only **15.41%** (100/649) of students belong to the positive **At Risk** class, a naive majority baseline or unweighted classifier can score ~84% overall accuracy while identifying **0% to 25%** of failing students. To align the three learned models with the project objective of detecting at-risk students, we apply `class_weight="balanced"` uniformly across Logistic Regression, Decision Tree, and Random Forest inside scikit-learn `Pipeline` objects containing a `ColumnTransformer` (`StandardScaler` for numerical features, `OneHotEncoder(handle_unknown="ignore")` for categorical features). Putting preprocessing inside the `Pipeline` prevents any data leakage between training and validation/test folds.
""")

code("""
# Stratified 80% / 20% train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE
)
print(f"Training set: {X_train.shape[0]} samples (At-risk rate: {y_train.mean()*100:.2f}%)")
print(f"Testing set : {X_test.shape[0]} samples (At-risk rate: {y_test.mean()*100:.2f}%)")

# Leakage-free preprocessing transformer
preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numerical_features),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
    ]
)

models = {
    "Majority Baseline": DummyClassifier(strategy="most_frequent"),
    "Logistic Regression": LogisticRegression(
        max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE
    ),
    "Decision Tree": DecisionTreeClassifier(
        max_depth=5, min_samples_leaf=5, class_weight="balanced", random_state=RANDOM_STATE
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=300, max_depth=5, min_samples_leaf=4, class_weight="balanced", random_state=RANDOM_STATE
    ),
}
""")

# Section 4: Results & Interpretation
md("""
## 4. Experimental Results & Interpretation

We report both **5-fold Stratified Cross-Validation** on the training set (to verify stability without touching the test set) and final evaluation on the **held-out 20% test set** (`n = 130`, including 20 at-risk students and 110 passing students). Precision, Recall, and F1-score are evaluated for the positive **At Risk (`1`)** class.
""")

code("""
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
results_rows = []
cv_rows = []
fitted_pipelines = {}
predictions = {}

for name, clf in models.items():
    pipe = Pipeline([("preprocessor", preprocessor), ("classifier", clf)])

    # 5-fold CV on training data only
    cv_scores = cross_validate(
        pipe, X_train, y_train, cv=cv, scoring=["accuracy", "precision", "recall", "f1"]
    )
    cv_rows.append({
        "Model": name,
        "CV Accuracy": cv_scores["test_accuracy"].mean(),
        "CV Precision": cv_scores["test_precision"].mean(),
        "CV Recall": cv_scores["test_recall"].mean(),
        "CV F1-score": cv_scores["test_f1"].mean(),
    })

    # Fit on full training set and evaluate on held-out test set
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    fitted_pipelines[name] = pipe
    predictions[name] = y_pred

    results_rows.append({
        "Model": name,
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred, pos_label=1, zero_division=0),
        "Recall": recall_score(y_test, y_pred, pos_label=1, zero_division=0),
        "F1-score": f1_score(y_test, y_pred, pos_label=1, zero_division=0),
    })

cv_df = pd.DataFrame(cv_rows).set_index("Model")
results_df = pd.DataFrame(results_rows).set_index("Model")

print("5-Fold Stratified CV Performance (Training Set, n=519):")
display(cv_df.round(4))

print("\\nHeld-Out Test Set Performance (n=130):")
display(results_df.round(4))

for name in models:
    print(f"\\n--- Classification Report: {name} ---")
    print(classification_report(y_test, predictions[name], target_names=["Passing (0)", "At Risk (1)"]))
""")

code("""
# Machine Learning Model Comparison (Visualization 5)
plot_df = results_df.reset_index().melt(id_vars="Model", var_name="Metric", value_name="Score")

fig, ax = plt.subplots(figsize=(10.2, 4.9))
palette = {"Accuracy": "#2E86AB", "Precision": "#7F8C8D", "Recall": "#D9534F", "F1-score": "#27AE60"}
sns.barplot(data=plot_df, x="Model", y="Score", hue="Metric", palette=palette, edgecolor="black", linewidth=0.5, ax=ax)

for container in ax.containers:
    ax.bar_label(container, fmt="%.2f", padding=3, fontsize=8.2, fontweight="bold")

ax.set_title("Model Performance Comparison vs. Majority Baseline (At-Risk Positive Class)", fontsize=12, fontweight="bold", pad=12)
ax.set_xlabel("")
ax.set_ylabel("Score (0.0 – 1.0)")
ax.set_ylim(0, 1.04)
ax.legend(title="Metric", ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.10), frameon=True)
ax.grid(axis="x", visible=False)
plt.tight_layout()
plt.savefig("figures/05_model_comparison.png", dpi=300, bbox_inches="tight")
plt.show()
""")

code("""
# Confusion Matrix for Best Model: Random Forest (Visualization 6)
best_model_name = results_df["F1-score"].idxmax()
cm = confusion_matrix(y_test, predictions[best_model_name])

fig, ax = plt.subplots(figsize=(5.8, 4.6))
sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    cbar=False,
    xticklabels=["Predicted: Passing (0)", "Predicted: At Risk (1)"],
    yticklabels=["Actual: Passing (0)", "Actual: At Risk (1)"],
    annot_kws={"size": 13, "weight": "bold"},
    linewidths=0.8,
    linecolor="white",
    ax=ax,
)
ax.set_title(f"Confusion Matrix — {best_model_name} (n = 130)", fontsize=12, fontweight="bold", pad=10)
plt.tight_layout()
plt.savefig("figures/06_confusion_matrix.png", dpi=300)
plt.show()

tn, fp, fn, tp = cm.ravel()
print(f"Best model: {best_model_name} | TN={tn}, FP={fp}, FN={fn}, TP={tp}")
""")

code("""
# Feature Importance Analysis Grouped by Original Variable (Visualization 7)
rf_pipe = fitted_pipelines["Random Forest"]
feature_names = rf_pipe.named_steps["preprocessor"].get_feature_names_out()
importances = rf_pipe.named_steps["classifier"].feature_importances_


def map_to_original_var(transformed_name: str) -> str:
    if transformed_name.startswith("num__"):
        return transformed_name.replace("num__", "", 1)
    raw = transformed_name.replace("cat__", "", 1)
    for col in categorical_features:
        if raw.startswith(col + "_"):
            return col
    return raw


fi_raw = pd.DataFrame({
    "Original_Variable": [map_to_original_var(fn) for fn in feature_names],
    "Importance": importances,
})
fi_df = (
    fi_raw.groupby("Original_Variable", as_index=False)["Importance"]
    .sum()
    .rename(columns={"Original_Variable": "Feature"})
    .sort_values("Importance", ascending=False)
    .head(15)
)
display(fi_df)

fig, ax = plt.subplots(figsize=(8.6, 5.2))
sns.barplot(data=fi_df, x="Importance", y="Feature", color="#1F618D", edgecolor="black", linewidth=0.4, ax=ax)
for bar in ax.patches:
    w = bar.get_width()
    ax.text(w + 0.003, bar.get_y() + bar.get_height() / 2, f"{w:.3f}", va="center", fontsize=8.5)

ax.set_title("Top 15 Influential Non-Grade Variables (Grouped Random Forest Importance)", fontsize=11.5, fontweight="bold", pad=10)
ax.set_xlabel("Aggregated Gini Feature Importance")
ax.set_ylabel("")
ax.set_xlim(0, fi_df["Importance"].max() * 1.18)
ax.grid(axis="y", visible=False)
plt.tight_layout()
plt.savefig("figures/07_feature_importance.png", dpi=300)
plt.show()
""")

code("""
# Persist verified experimental metrics for downstream reporting
summary_payload = {
    "dataset_rows": int(RAW_ROWS),
    "dataset_cols": int(RAW_COLS),
    "missing_values": int(df.isnull().sum().sum()),
    "duplicates": int(df.duplicated().sum()),
    "passing_count": int(status_counts[0]),
    "at_risk_count": int(status_counts[1]),
    "passing_pct": float(status_pct[0]),
    "at_risk_pct": float(status_pct[1]),
    "train_size": int(len(X_train)),
    "test_size": int(len(X_test)),
    "studytime_at_risk_pct": {
        study_map[int(r["studytime"])]: round(float(r["at_risk_pct"]), 2)
        for _, r in study_summary.iterrows()
    },
    "absences_stats": {
        "passing_mean": round(float(df.loc[df["academic_status"] == 0, "absences"].mean()), 2),
        "at_risk_mean": round(float(df.loc[df["academic_status"] == 1, "absences"].mean()), 2),
        "passing_median": round(float(df.loc[df["academic_status"] == 0, "absences"].median()), 2),
        "at_risk_median": round(float(df.loc[df["academic_status"] == 1, "absences"].median()), 2),
    },
    "famsup_at_risk_pct": {
        k: float(v) for k, v in famsup_summary["at_risk_pct"].to_dict().items()
    },
    "failures_at_risk_pct": {
        int(k): float(v) for k, v in failures_summary["at_risk_pct"].to_dict().items()
    },
    "top_correlations": {
        k: round(float(v), 4)
        for k, v in corr_matrix["academic_status"].drop("academic_status").sort_values(key=abs, ascending=False).head(6).to_dict().items()
    },
    "cv_results": cv_df.round(4).to_dict(orient="index"),
    "test_results": results_df.round(4).to_dict(orient="index"),
    "best_model": best_model_name,
    "best_confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    "top_features": [
        {"feature": row["Feature"], "importance": round(float(row["Importance"]), 4)}
        for _, row in fi_df.head(10).iterrows()
    ],
}

with open("results/metrics_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary_payload, f, indent=2)

print("Saved verified experimental summary to results/metrics_summary.json")
""")

md("""
### 4.1 Key Findings Answering the Research Questions
1. **Proportion at risk of failing:** Out of 649 students, **100 (15.41%)** scored below 10/20 on `G3` and are classified as at risk, while **549 (84.59%)** passed.
2. **Weekly study time:** Failure risk declines monotonically as study time increases—from **23.58%** for students studying `< 2 hrs/week` down to **13.44%** (`2–5 hrs`), **7.22%** (`5–10 hrs`), and **5.71%** (`> 10 hrs`).
3. **School absenteeism:** At-risk students average **4.61 absences** (median 2.5) compared to **3.49 absences** (median 2.0) for passing students, with failure risk increasing noticeably once absences reach 10 or more.
4. **Influential student characteristics:** When grouping one-hot encoded indicators under their original variables, `school` (`0.2102`), prior `failures` (`0.1521`, `r = 0.3802`), `higher` (higher-education aspiration, `0.1118`), `studytime` (`0.0431`, `r = -0.1651`), `Fedu` (`0.0362`, `r = -0.1462`), `reason` (`0.0355`), `famrel` (`0.0316`), `goout` (`0.0303`), `absences` (`0.0284`), and `freetime` (`0.0282`) are the top 10 most influential predictors in the Random Forest model.
5. **Best-performing algorithm vs. majority baseline:** A naive **Majority Baseline** (always predicting *Passing*) achieves **84.62%** test accuracy (`84.59%` overall)—higher than Random Forest's **82.31%**—but yields **0.0000 At-Risk Recall** and **0.0000 F1-score**, failing to identify any at-risk student (`0/20`). By contrast, **Random Forest** achieves the best **At-Risk Recall (0.7500)**, **F1-score (0.5660)**, and **Precision (0.4545)**, correctly identifying **15 out of 20** at-risk students using non-grade features without `G1` or `G2`.

---

## 5. Reflection
- **Challenges faced:** Addressing the 84.6% / 15.4% class imbalance (where a majority-class baseline reaches 84.62% test accuracy with 0% at-risk recall), preventing data leakage by wrapping scaling and one-hot encoding inside `Pipeline`, and controlling overfitting on a modest sample (`n = 649`).
- **Knowledge gained:** Practical mastery of end-to-end supervised ML workflows, stratified validation, class-weighted loss functions, grouping one-hot feature importances back to original variables, and evaluating models beyond raw accuracy.
- **Limitations:** Data comes from only two Portuguese secondary schools (`n = 649`), limiting cross-cultural generalization; the dataset records attributes across the academic period without establishing pre-exam measurement timing; observational correlations do not prove causation; and the model should support—never replace—educator judgment.
""")

nb["cells"] = cells
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out_nb = os.path.join(root_dir, "student_performance_analysis.ipynb")
with open(out_nb, "w", encoding="utf-8") as f:
    nbf.write(nb, f)

print(f"Generated {out_nb} successfully.")
