
"""
Fair comparison: Median Imputation vs Complete Case.

Both approaches use:
- Identical stratified train/validation/test split
- Same Gradient Boosting configuration
- Same validation participants for threshold selection
- Same final test participants

Research prototype only.
"""

import json
import joblib
import numpy as np
import pandas as pd

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.utils.class_weight import compute_sample_weight

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix
)


# =====================================================
# 1. PATHS AND SETTINGS
# =====================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_DIR / "data" / "master_dataset.csv"
MODEL_DIR = PROJECT_DIR / "models"
RESULT_DIR = PROJECT_DIR / "results"

MODEL_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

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


# =====================================================
# 2. LOAD AND PREPARE DATA
# =====================================================

df = pd.read_csv(DATA_PATH)

df["uacr_mg_g"] = pd.to_numeric(
    df["uacr_mg_g"],
    errors="coerce"
)

df = df.dropna(
    subset=["uacr_mg_g"]
).copy()

df["risk_label"] = (
    df["uacr_mg_g"] >= 30
).astype(int)

missing_features = [
    feature for feature in FEATURES
    if feature not in df.columns
]

if missing_features:
    raise ValueError(
        f"Missing dataset features: {missing_features}"
    )

X = df[FEATURES].apply(
    pd.to_numeric,
    errors="coerce"
)

y = df["risk_label"]

if y.nunique() != 2:
    raise ValueError("Both target classes are required.")

print("=" * 65)
print("FAIR MISSING-DATA STRATEGY COMPARISON")
print("=" * 65)

print("Participants with known UACR:", len(df))
print("\nClass distribution:")
print(y.value_counts())


# =====================================================
# 3. IDENTICAL 60/20/20 DATA SPLIT
# =====================================================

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

print("\nOriginal split:")
print("Training:", len(X_train))
print("Validation:", len(X_val))
print("Testing:", len(X_test))


# =====================================================
# 4. IDENTIFY COMMON COMPLETE-CASE RECORDS
# =====================================================

train_mask = X_train.notna().all(axis=1)
val_mask = X_val.notna().all(axis=1)
test_mask = X_test.notna().all(axis=1)

X_train_cc = X_train.loc[train_mask]
y_train_cc = y_train.loc[train_mask]

X_val_common = X_val.loc[val_mask]
y_val_common = y_val.loc[val_mask]

X_test_common = X_test.loc[test_mask]
y_test_common = y_test.loc[test_mask]

print("\nComplete-case participants:")
print("Training:", len(X_train_cc))
print("Common validation:", len(X_val_common))
print("Common test:", len(X_test_common))

if min(
    len(X_train_cc),
    len(X_val_common),
    len(X_test_common)
) == 0:
    raise ValueError("Insufficient complete-case participants.")

if y_train_cc.nunique() != 2:
    raise ValueError("Complete-case training requires both classes.")

if y_val_common.nunique() != 2:
    raise ValueError("Common validation requires both classes.")

if y_test_common.nunique() != 2:
    raise ValueError("Common test requires both classes.")


# =====================================================
# 5. DEFINE IDENTICAL MODEL CONFIGURATION
# =====================================================

def create_model():
    return GradientBoostingClassifier(
        n_estimators=150,
        learning_rate=0.05,
        max_depth=2,
        random_state=RANDOM_STATE
    )


# =====================================================
# 6. TRAIN MEDIAN-IMPUTATION MODEL
# =====================================================

median_model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("model", create_model())
])

median_weights = compute_sample_weight(
    class_weight="balanced",
    y=y_train
)

median_model.fit(
    X_train,
    y_train,
    model__sample_weight=median_weights
)

print("\nMedian-imputation model trained.")


# =====================================================
# 7. TRAIN COMPLETE-CASE MODEL
# =====================================================

complete_case_model = create_model()

cc_weights = compute_sample_weight(
    class_weight="balanced",
    y=y_train_cc
)

complete_case_model.fit(
    X_train_cc,
    y_train_cc,
    sample_weight=cc_weights
)

print("Complete-case model trained.")


# =====================================================
# 8. THRESHOLD SELECTION ON SAME VALIDATION PARTICIPANTS
# =====================================================

median_val_prob = median_model.predict_proba(
    X_val_common
)[:, 1]

cc_val_prob = complete_case_model.predict_proba(
    X_val_common
)[:, 1]


def find_best_threshold(y_true, probabilities):

    thresholds = np.arange(0.10, 0.91, 0.01)

    scores = []

    for threshold in thresholds:

        predictions = (
            probabilities >= threshold
        ).astype(int)

        scores.append(
            f1_score(
                y_true,
                predictions,
                zero_division=0
            )
        )

    best_index = int(np.argmax(scores))

    return {
        "threshold": float(thresholds[best_index]),
        "validation_f1": float(scores[best_index])
    }


median_threshold_result = find_best_threshold(
    y_val_common,
    median_val_prob
)

cc_threshold_result = find_best_threshold(
    y_val_common,
    cc_val_prob
)

median_threshold = median_threshold_result["threshold"]
cc_threshold = cc_threshold_result["threshold"]

print("\nValidation thresholds:")
print("Median Imputation:", median_threshold_result)
print("Complete Case:", cc_threshold_result)


# =====================================================
# 9. EVALUATION FUNCTION
# =====================================================

def evaluate_model(name, model, X_eval, y_eval, threshold):

    probabilities = model.predict_proba(X_eval)[:, 1]

    predictions = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_eval,
        predictions,
        labels=[0, 1]
    ).ravel()

    return {
        "model": name,
        "threshold": float(threshold),
        "test_participants": int(len(y_eval)),
        "accuracy": float(
            accuracy_score(y_eval, predictions)
        ),
        "precision": float(
            precision_score(y_eval, predictions, zero_division=0)
        ),
        "recall": float(
            recall_score(y_eval, predictions, zero_division=0)
        ),
        "f1_score": float(
            f1_score(y_eval, predictions, zero_division=0)
        ),
        "roc_auc": float(
            roc_auc_score(y_eval, probabilities)
        ),
        "pr_auc": float(
            average_precision_score(y_eval, probabilities)
        ),
        "true_negative": int(tn),
        "false_positive": int(fp),
        "false_negative": int(fn),
        "true_positive": int(tp),
        "confusion_matrix": [
            [int(tn), int(fp)],
            [int(fn), int(tp)]
        ]
    }


# =====================================================
# 10. EVALUATE BOTH ON IDENTICAL TEST PARTICIPANTS
# =====================================================

results = []

results.append(
    evaluate_model(
        "Median Imputation",
        median_model,
        X_test_common,
        y_test_common,
        median_threshold
    )
)

results.append(
    evaluate_model(
        "Complete Case",
        complete_case_model,
        X_test_common,
        y_test_common,
        cc_threshold
    )
)

comparison_df = pd.DataFrame(results)


# =====================================================
# 11. SAVE RESULTS
# =====================================================

comparison_df.to_csv(
    RESULT_DIR / "complete_case_comparison.csv",
    index=False
)

with open(
    RESULT_DIR / "complete_case_comparison.json",
    "w"
) as file:

    json.dump(
        results,
        file,
        indent=4
    )


# Save comparison-specific models.
# Existing app model files are NOT overwritten.

joblib.dump(
    median_model,
    MODEL_DIR / "median_comparison_model.pkl"
)

joblib.dump(
    complete_case_model,
    MODEL_DIR / "complete_case_model.pkl"
)

threshold_metadata = {
    "comparison_method": "Common stratified 60/20/20 split",
    "random_state": RANDOM_STATE,
    "features": FEATURES,
    "median_imputation_threshold": median_threshold,
    "complete_case_threshold": cc_threshold,
    "common_validation_participants": len(X_val_common),
    "common_test_participants": len(X_test_common)
}

with open(
    RESULT_DIR / "comparison_metadata.json",
    "w"
) as file:

    json.dump(
        threshold_metadata,
        file,
        indent=4
    )


# =====================================================
# 12. DISPLAY FINAL RESULTS
# =====================================================

print("\n" + "=" * 65)
print("FINAL FAIR COMPARISON")
print("=" * 65)

display_columns = [
    "model",
    "threshold",
    "test_participants",
    "accuracy",
    "precision",
    "recall",
    "f1_score",
    "roc_auc",
    "pr_auc",
    "true_negative",
    "false_positive",
    "false_negative",
    "true_positive"
]

print(
    comparison_df[display_columns].to_string(index=False)
)

print("\nConfusion matrices:")

for result in results:
    print("\n", result["model"])
    print(np.array(result["confusion_matrix"]))

print("\nSaved comparison files:")
print(RESULT_DIR / "complete_case_comparison.csv")
print(RESULT_DIR / "complete_case_comparison.json")
print(RESULT_DIR / "comparison_metadata.json")

print("\nComparison-specific models saved:")
print(MODEL_DIR / "median_comparison_model.pkl")
print(MODEL_DIR / "complete_case_model.pkl")

print("\nFAIR COMPARISON COMPLETED")
