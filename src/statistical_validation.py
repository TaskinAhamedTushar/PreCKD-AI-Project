
"""
Paired statistical validation of missing-data strategies.

Uses the exact common test participants and saved
comparison-specific models from complete_case_comparison.py.

Research prototype only.
"""

import json
import numpy as np
import pandas as pd
import joblib

from pathlib import Path
from scipy.stats import binomtest

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score
)


# =====================================================
# 1. PATHS AND SETTINGS
# =====================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_DIR / "data" / "master_dataset.csv"
MODEL_DIR = PROJECT_DIR / "models"
RESULT_DIR = PROJECT_DIR / "results"

FEATURES = [
    "age",
    "gender_code",
    "creatinine_mg_dl",
    "bun_mg_dl",
    "potassium_mmol_l",
    "phosphorus_mg_dl",
    "albumin_g_dl"
]

RANDOM_STATE = 42
BOOTSTRAP_ITERATIONS = 2000


# =====================================================
# 2. LOAD DATA AND RECREATE EXACT TEST SET
# =====================================================

df = pd.read_csv(DATA_PATH)

df["uacr_mg_g"] = pd.to_numeric(
    df["uacr_mg_g"],
    errors="coerce"
)

df = df.dropna(subset=["uacr_mg_g"]).copy()

df["risk_label"] = (
    df["uacr_mg_g"] >= 30
).astype(int)

X = df[FEATURES].apply(
    pd.to_numeric,
    errors="coerce"
)

y = df["risk_label"]

X_train_val, X_test, y_train_val, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=y
)

X_train, X_val, y_train, y_val = train_test_split(
    X_train_val,
    y_train_val,
    test_size=0.25,
    random_state=RANDOM_STATE,
    stratify=y_train_val
)

# Same complete-case test participants as comparison script
test_mask = X_test.notna().all(axis=1)

X_test_common = X_test.loc[test_mask]
y_test_common = y_test.loc[test_mask]


# =====================================================
# 3. LOAD SAVED COMPARISON MODELS
# =====================================================

median_path = MODEL_DIR / "median_comparison_model.pkl"
cc_path = MODEL_DIR / "complete_case_model.pkl"

if not median_path.exists() or not cc_path.exists():
    raise FileNotFoundError(
        "Comparison models not found. Run complete_case_comparison.py first."
    )

median_model = joblib.load(median_path)
cc_model = joblib.load(cc_path)

with open(
    RESULT_DIR / "comparison_metadata.json",
    "r"
) as file:
    metadata = json.load(file)

median_threshold = metadata["median_imputation_threshold"]
cc_threshold = metadata["complete_case_threshold"]


# =====================================================
# 4. GENERATE TEST PREDICTIONS
# =====================================================

y_true = y_test_common.to_numpy()

median_prob = median_model.predict_proba(
    X_test_common
)[:, 1]

cc_prob = cc_model.predict_proba(
    X_test_common
)[:, 1]

median_pred = (
    median_prob >= median_threshold
).astype(int)

cc_pred = (
    cc_prob >= cc_threshold
).astype(int)

print("=" * 65)
print("PAIRED STATISTICAL VALIDATION")
print("=" * 65)

print("Common test participants:", len(y_true))
print("Positive participants:", int(y_true.sum()))
print("Negative participants:", int(len(y_true) - y_true.sum()))


# =====================================================
# 5. METRIC FUNCTION
# =====================================================

def calculate_metrics(y, probabilities, predictions):

    tn = int(((y == 0) & (predictions == 0)).sum())
    fp = int(((y == 0) & (predictions == 1)).sum())
    fn = int(((y == 1) & (predictions == 0)).sum())
    tp = int(((y == 1) & (predictions == 1)).sum())

    return {
        "accuracy": float(
            accuracy_score(y, predictions)
        ),
        "precision": float(
            precision_score(y, predictions, zero_division=0)
        ),
        "recall": float(
            recall_score(y, predictions, zero_division=0)
        ),
        "f1_score": float(
            f1_score(y, predictions, zero_division=0)
        ),
        "specificity": float(
            tn / (tn + fp) if (tn + fp) else 0
        ),
        "roc_auc": float(
            roc_auc_score(y, probabilities)
        ),
        "pr_auc": float(
            average_precision_score(y, probabilities)
        )
    }


median_metrics = calculate_metrics(
    y_true, median_prob, median_pred
)

cc_metrics = calculate_metrics(
    y_true, cc_prob, cc_pred
)


# =====================================================
# 6. PAIRED BOOTSTRAP CONFIDENCE INTERVALS
# =====================================================

rng = np.random.default_rng(RANDOM_STATE)

metric_names = list(median_metrics.keys())

bootstrap_values = {
    "Median Imputation": {m: [] for m in metric_names},
    "Complete Case": {m: [] for m in metric_names},
    "Difference_Median_minus_Complete": {
        m: [] for m in metric_names
    }
}

n = len(y_true)

for iteration in range(BOOTSTRAP_ITERATIONS):

    indices = rng.integers(0, n, size=n)

    y_b = y_true[indices]

    # Skip resamples containing only one target class
    if len(np.unique(y_b)) < 2:
        continue

    median_b = calculate_metrics(
        y_b,
        median_prob[indices],
        median_pred[indices]
    )

    cc_b = calculate_metrics(
        y_b,
        cc_prob[indices],
        cc_pred[indices]
    )

    for metric in metric_names:

        bootstrap_values[
            "Median Imputation"
        ][metric].append(median_b[metric])

        bootstrap_values[
            "Complete Case"
        ][metric].append(cc_b[metric])

        bootstrap_values[
            "Difference_Median_minus_Complete"
        ][metric].append(
            median_b[metric] - cc_b[metric]
        )


def confidence_interval(values):

    values = np.asarray(values)

    return {
        "lower_95_ci": float(
            np.percentile(values, 2.5)
        ),
        "upper_95_ci": float(
            np.percentile(values, 97.5)
        )
    }


confidence_results = {}

for model_name in [
    "Median Imputation",
    "Complete Case"
]:

    confidence_results[model_name] = {}

    for metric in metric_names:

        confidence_results[model_name][metric] = (
            confidence_interval(
                bootstrap_values[model_name][metric]
            )
        )


# Paired difference confidence intervals
difference_results = {}

for metric in metric_names:

    difference_results[metric] = {
        "observed_difference": float(
            median_metrics[metric] - cc_metrics[metric]
        ),
        **confidence_interval(
            bootstrap_values[
                "Difference_Median_minus_Complete"
            ][metric]
        )
    }


# =====================================================
# 7. MCNEMAR TEST
# =====================================================

median_correct = (
    median_pred == y_true
)

cc_correct = (
    cc_pred == y_true
)

median_only_correct = int(
    (median_correct & ~cc_correct).sum()
)

cc_only_correct = int(
    (~median_correct & cc_correct).sum()
)

discordant_pairs = (
    median_only_correct + cc_only_correct
)

if discordant_pairs > 0:

    mcnemar_result = binomtest(
        min(median_only_correct, cc_only_correct),
        n=discordant_pairs,
        p=0.5,
        alternative="two-sided"
    )

    mcnemar_p_value = float(mcnemar_result.pvalue)

else:
    mcnemar_p_value = 1.0


# =====================================================
# 8. SAVE PREDICTION-LEVEL RESULTS
# =====================================================

prediction_df = pd.DataFrame({
    "actual": y_true,
    "median_probability": median_prob,
    "median_prediction": median_pred,
    "complete_case_probability": cc_prob,
    "complete_case_prediction": cc_pred
})

prediction_df.to_csv(
    RESULT_DIR / "paired_test_predictions.csv",
    index=False
)


# =====================================================
# 9. SAVE STATISTICAL RESULTS
# =====================================================

final_results = {
    "test_participants": int(n),
    "bootstrap_iterations_requested": BOOTSTRAP_ITERATIONS,
    "bootstrap_iterations_valid": int(
        len(bootstrap_values["Median Imputation"]["accuracy"])
    ),
    "confidence_level": "95%",
    "median_imputation_metrics": median_metrics,
    "complete_case_metrics": cc_metrics,
    "confidence_intervals": confidence_results,
    "paired_metric_differences": difference_results,
    "mcnemar_test": {
        "median_only_correct": median_only_correct,
        "complete_case_only_correct": cc_only_correct,
        "discordant_pairs": discordant_pairs,
        "p_value": mcnemar_p_value
    },
    "interpretation_note": (
        "Paired bootstrap confidence intervals quantify uncertainty "
        "on this test sample. McNemar tests paired classification "
        "error differences. Neither establishes clinical utility."
    )
}

output_path = RESULT_DIR / "statistical_validation.json"

with open(output_path, "w") as file:
    json.dump(final_results, file, indent=4)


# =====================================================
# 10. DISPLAY RESULTS
# =====================================================

print("\nPOINT ESTIMATES")
print("-" * 65)

for metric in metric_names:
    print(
        f"{metric:15s} | "
        f"Median: {median_metrics[metric]:.4f} | "
        f"Complete: {cc_metrics[metric]:.4f}"
    )

print("\n95% BOOTSTRAP CONFIDENCE INTERVALS")
print("-" * 65)

for model_name, model_results in confidence_results.items():

    print("\n", model_name)

    for metric, ci in model_results.items():

        print(
            f"{metric:15s}: "
            f"{ci['lower_95_ci']:.4f} - "
            f"{ci['upper_95_ci']:.4f}"
        )

print("\nPAIRED DIFFERENCES: MEDIAN - COMPLETE CASE")
print("-" * 65)

for metric, result in difference_results.items():

    print(
        f"{metric:15s}: "
        f"{result['observed_difference']:.4f} "
        f"(95% CI "
        f"{result['lower_95_ci']:.4f} to "
        f"{result['upper_95_ci']:.4f})"
    )

print("\nMCNEMAR TEST")
print("Median-only correct:", median_only_correct)
print("Complete-case-only correct:", cc_only_correct)
print("P-value:", mcnemar_p_value)

print("\nSaved:")
print(output_path)
print(RESULT_DIR / "paired_test_predictions.csv")

print("\nSTATISTICAL VALIDATION COMPLETED")
