
"""
AI-Driven Pre-CKD Albuminuria Screening Model
NHANES 2017-2018

Research pipeline:
1. UACR-based target creation
2. Allowlisted predictors to reduce target leakage
3. Stratified train/validation/test split
4. 5-fold model comparison on training data
5. Probability calibration using training data only
6. Threshold selection on validation data
7. One-time final evaluation on untouched test data
8. Brier score, calibration curve and bootstrap 95% CIs

Research use only. Not a clinical diagnostic model.
"""

import json
import inspect
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_val_score
)
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.calibration import (
    CalibratedClassifierCV,
    calibration_curve
)

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier
)

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    brier_score_loss,
    log_loss
)

warnings.filterwarnings("ignore", category=FutureWarning)


# =====================================================
# 1. PATH CONFIGURATION
# =====================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_DIR / "data" / "master_dataset.csv"
MODEL_DIR = PROJECT_DIR / "models"
RESULT_DIR = PROJECT_DIR / "results"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
N_SPLITS = 5
BOOTSTRAP_ITERATIONS = 1000


# =====================================================
# 2. HELPER FUNCTIONS
# =====================================================

def safe_roc_auc(y_true, probabilities):
    """Return ROC-AUC safely."""
    if len(np.unique(y_true)) < 2:
        return np.nan

    return float(roc_auc_score(y_true, probabilities))


def safe_pr_auc(y_true, probabilities):
    """Return average precision safely."""
    if len(np.unique(y_true)) < 2:
        return np.nan

    return float(
        average_precision_score(y_true, probabilities)
    )


def calculate_metrics(y_true, probabilities, threshold):
    """Calculate classification and probability metrics."""

    predictions = (
        np.asarray(probabilities) >= threshold
    ).astype(int)

    cm = confusion_matrix(
        y_true,
        predictions,
        labels=[0, 1]
    )

    tn, fp, fn, tp = cm.ravel()

    specificity = (
        tn / (tn + fp)
        if (tn + fp) > 0
        else np.nan
    )

    sensitivity = (
        tp / (tp + fn)
        if (tp + fn) > 0
        else np.nan
    )

    return {
        "threshold": float(threshold),
        "accuracy": float(
            accuracy_score(y_true, predictions)
        ),
        "precision": float(
            precision_score(
                y_true,
                predictions,
                zero_division=0
            )
        ),
        "recall_sensitivity": float(sensitivity),
        "specificity": float(specificity),
        "f1_score": float(
            f1_score(
                y_true,
                predictions,
                zero_division=0
            )
        ),
        "roc_auc": safe_roc_auc(
            y_true,
            probabilities
        ),
        "pr_auc": safe_pr_auc(
            y_true,
            probabilities
        ),
        "brier_score": float(
            brier_score_loss(
                y_true,
                probabilities
            )
        ),
        "confusion_matrix": cm.tolist()
    }


def bootstrap_confidence_intervals(
    y_true,
    probabilities,
    threshold,
    iterations=1000,
    random_state=42
):
    """
    Stratified bootstrap confidence intervals.

    Positive and negative cases are resampled separately
    to preserve class representation.
    """

    rng = np.random.default_rng(random_state)

    y_array = np.asarray(y_true)
    prob_array = np.asarray(probabilities)

    negative_indices = np.where(y_array == 0)[0]
    positive_indices = np.where(y_array == 1)[0]

    if (
        len(negative_indices) < 2
        or len(positive_indices) < 2
    ):
        raise ValueError(
            "Insufficient observations in one class "
            "for bootstrap confidence intervals."
        )

    metric_names = [
        "accuracy",
        "precision",
        "recall_sensitivity",
        "specificity",
        "f1_score",
        "roc_auc",
        "pr_auc",
        "brier_score"
    ]

    bootstrap_values = {
        name: [] for name in metric_names
    }

    for _ in range(iterations):

        sampled_negative = rng.choice(
            negative_indices,
            size=len(negative_indices),
            replace=True
        )

        sampled_positive = rng.choice(
            positive_indices,
            size=len(positive_indices),
            replace=True
        )

        sampled_indices = np.concatenate([
            sampled_negative,
            sampled_positive
        ])

        sampled_y = y_array[sampled_indices]
        sampled_prob = prob_array[sampled_indices]

        result = calculate_metrics(
            sampled_y,
            sampled_prob,
            threshold
        )

        for name in metric_names:
            value = result[name]

            if np.isfinite(value):
                bootstrap_values[name].append(value)

    confidence_intervals = {}

    for name, values in bootstrap_values.items():

        if len(values) == 0:
            confidence_intervals[name] = {
                "lower_95": None,
                "upper_95": None
            }
            continue

        confidence_intervals[name] = {
            "lower_95": float(
                np.percentile(values, 2.5)
            ),
            "upper_95": float(
                np.percentile(values, 97.5)
            )
        }

    return confidence_intervals


def calibration_slope_intercept(y_true, probabilities):
    """
    Estimate calibration intercept and slope using
    logistic regression on predicted probability logits.

    Ideal values:
        Intercept = 0
        Slope = 1
    """

    probabilities = np.clip(
        np.asarray(probabilities),
        1e-6,
        1 - 1e-6
    )

    logits = np.log(
        probabilities / (1 - probabilities)
    ).reshape(-1, 1)

    calibration_model = LogisticRegression(
        C=1e6,
        solver="lbfgs",
        max_iter=2000
    )

    calibration_model.fit(
        logits,
        np.asarray(y_true)
    )

    return {
        "calibration_intercept": float(
            calibration_model.intercept_[0]
        ),
        "calibration_slope": float(
            calibration_model.coef_[0][0]
        )
    }


def build_calibrated_classifier(base_model, cv):
    """
    Support both newer sklearn 'estimator' and older
    sklearn 'base_estimator' parameter names.
    """

    parameters = inspect.signature(
        CalibratedClassifierCV
    ).parameters

    if "estimator" in parameters:
        return CalibratedClassifierCV(
            estimator=base_model,
            method="sigmoid",
            cv=cv,
            ensemble=False
        )

    return CalibratedClassifierCV(
        base_estimator=base_model,
        method="sigmoid",
        cv=cv,
        ensemble=False
    )


# =====================================================
# 3. LOAD DATA
# =====================================================

print("=" * 65)
print("PRE-CKD MODEL VALIDATION")
print("=" * 65)

if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATA_PATH}"
    )

df = pd.read_csv(DATA_PATH)

print("\nDataset shape:", df.shape)


# =====================================================
# 4. CREATE TARGET
# =====================================================

if "uacr_mg_g" not in df.columns:
    raise ValueError(
        "Required target column 'uacr_mg_g' not found."
    )

df["uacr_mg_g"] = pd.to_numeric(
    df["uacr_mg_g"],
    errors="coerce"
)

# Exclude missing target observations.
df = df.dropna(
    subset=["uacr_mg_g"]
).copy()

# Screening label only; not a CKD diagnosis.
df["risk_label"] = (
    df["uacr_mg_g"] >= 30
).astype(int)

if df["risk_label"].nunique() != 2:
    raise ValueError(
        "Target must contain both negative and positive classes."
    )

print("\nTarget distribution:")
print(
    df["risk_label"].value_counts().sort_index()
)


# =====================================================
# 5. FEATURE SELECTION
# =====================================================

# Explicit allowlist.
# UACR and variables derived directly from UACR are excluded.

candidate_features = [
    "age",
    "gender_code",
    "creatinine_mg_dl",
    "bun_mg_dl",
    "potassium_mmol_l",
    "phosphorus_mg_dl",
    "albumin_g_dl"
]

features = [
    column
    for column in candidate_features
    if column in df.columns
]

if not features:
    raise ValueError(
        "No approved predictor columns found."
    )

X = df[features].copy()
y = df["risk_label"].copy()

for column in features:
    X[column] = pd.to_numeric(
        X[column],
        errors="coerce"
    )

# Remove features that contain no usable values.
X = X.dropna(
    axis=1,
    how="all"
)

features = list(X.columns)

if not features:
    raise ValueError(
        "All selected predictors are completely missing."
    )

if X.shape[0] != y.shape[0]:
    raise ValueError(
        "Feature and target row counts do not match."
    )

print("\nSelected predictors:")
print(features)

print("\nFeature missingness:")
print(
    X.isna().mean().round(4)
)


# =====================================================
# 6. TRAIN / VALIDATION / TEST SPLIT
# =====================================================

# 60% training, 20% validation, 20% final test.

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

if min(
    y_train.value_counts().min(),
    y_val.value_counts().min(),
    y_test.value_counts().min()
) < N_SPLITS:
    raise ValueError(
        "At least 5 observations per class are required "
        "in the training, validation and test partitions "
        "for this 5-fold workflow."
    )

print("\nData split:")
print("Training:", X_train.shape)
print("Validation:", X_val.shape)
print("Final test:", X_test.shape)


# =====================================================
# 7. DEFINE CANDIDATE MODELS
# =====================================================

models = {
    "Logistic Regression": Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("model", LogisticRegression(
            max_iter=3000,
            class_weight="balanced",
            random_state=RANDOM_STATE
        ))
    ]),

    "Random Forest": Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("model", RandomForestClassifier(
            n_estimators=300,
            class_weight="balanced",
            min_samples_leaf=2,
            random_state=RANDOM_STATE,
            n_jobs=1
        ))
    ]),

    "Gradient Boosting": Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("model", GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.05,
            max_depth=2,
            random_state=RANDOM_STATE
        ))
    ])
}


# =====================================================
# 8. STRATIFIED CROSS-VALIDATION
# =====================================================

cv = StratifiedKFold(
    n_splits=N_SPLITS,
    shuffle=True,
    random_state=RANDOM_STATE
)

cv_results = {}
comparison_rows = []

print("\n" + "=" * 65)
print("TRAINING-ONLY CROSS-VALIDATION")
print("=" * 65)

for name, model in models.items():

    scores = cross_val_score(
        model,
        X_train,
        y_train,
        cv=cv,
        scoring="roc_auc",
        n_jobs=-1
    )

    cv_results[name] = float(scores.mean())

    comparison_rows.append({
        "Model": name,
        "Mean_CV_ROC_AUC": float(scores.mean()),
        "Std_CV_ROC_AUC": float(scores.std()),
        "Fold_1": float(scores[0]),
        "Fold_2": float(scores[1]),
        "Fold_3": float(scores[2]),
        "Fold_4": float(scores[3]),
        "Fold_5": float(scores[4])
    })

    print(f"\n{name}")
    print("Fold scores:", np.round(scores, 4))
    print("Mean ROC-AUC:", round(scores.mean(), 4))
    print("Std ROC-AUC:", round(scores.std(), 4))


comparison_df = pd.DataFrame(
    comparison_rows
).sort_values(
    by="Mean_CV_ROC_AUC",
    ascending=False
)

comparison_df.to_csv(
    RESULT_DIR / "model_comparison.csv",
    index=False
)


# =====================================================
# 9. SELECT MODEL USING TRAINING CV ONLY
# =====================================================

best_model_name = max(
    cv_results,
    key=cv_results.get
)

base_model = models[best_model_name]

print("\nSelected model:", best_model_name)
print(
    "Training CV ROC-AUC:",
    round(cv_results[best_model_name], 4)
)


# =====================================================
# 10. PROBABILITY CALIBRATION
# =====================================================

# Calibration is fitted using training data only.
# Validation and final test data are not used to fit
# the calibration model.

calibration_cv = StratifiedKFold(
    n_splits=N_SPLITS,
    shuffle=True,
    random_state=RANDOM_STATE
)

calibrated_model = build_calibrated_classifier(
    base_model,
    calibration_cv
)

print("\nFitting probability calibration...")

calibrated_model.fit(
    X_train,
    y_train
)

print("Calibration fitting completed.")


# =====================================================
# 11. VALIDATION-BASED THRESHOLD SELECTION
# =====================================================

val_probabilities = calibrated_model.predict_proba(
    X_val
)[:, 1]

thresholds = np.arange(
    0.05,
    0.951,
    0.01
)

threshold_rows = []

for threshold in thresholds:

    result = calculate_metrics(
        y_val,
        val_probabilities,
        float(threshold)
    )

    threshold_rows.append({
        "threshold": float(threshold),
        "precision": result["precision"],
        "recall_sensitivity": result["recall_sensitivity"],
        "specificity": result["specificity"],
        "f1_score": result["f1_score"]
    })

threshold_df = pd.DataFrame(
    threshold_rows
)

threshold_df.to_csv(
    RESULT_DIR / "threshold_analysis.csv",
    index=False
)

# Primary selection criterion: maximum validation F1.
# If tied, choose the threshold with higher specificity.

best_f1 = threshold_df["f1_score"].max()

tied_thresholds = threshold_df[
    np.isclose(
        threshold_df["f1_score"],
        best_f1
    )
]

best_threshold = float(
    tied_thresholds.sort_values(
        by="specificity",
        ascending=False
    ).iloc[0]["threshold"]
)

print("\nSelected validation threshold:")
print(round(best_threshold, 3))

print("\nValidation threshold metrics:")
print(
    calculate_metrics(
        y_val,
        val_probabilities,
        best_threshold
    )
)


# =====================================================
# 12. FINAL TEST EVALUATION
# =====================================================

# The final test set is evaluated only after model,
# calibration and threshold selection are complete.

print("\n" + "=" * 65)
print("FINAL UNTOUCHED TEST EVALUATION")
print("=" * 65)

test_probabilities = calibrated_model.predict_proba(
    X_test
)[:, 1]

test_metrics = calculate_metrics(
    y_test,
    test_probabilities,
    best_threshold
)

print("\nFinal test metrics:")

for key, value in test_metrics.items():
    print(f"{key}: {value}")


# =====================================================
# 13. CALIBRATION METRICS
# =====================================================

brier_score = brier_score_loss(
    y_test,
    test_probabilities
)

test_log_loss = log_loss(
    y_test,
    np.column_stack([
        1 - test_probabilities,
        test_probabilities
    ]),
    labels=[0, 1]
)

calibration_parameters = calibration_slope_intercept(
    y_test,
    test_probabilities
)

print("\nCalibration metrics:")
print("Brier Score:", round(float(brier_score), 5))
print("Log Loss:", round(float(test_log_loss), 5))
print(
    "Calibration intercept:",
    round(
        calibration_parameters["calibration_intercept"],
        4
    )
)
print(
    "Calibration slope:",
    round(
        calibration_parameters["calibration_slope"],
        4
    )
)


# =====================================================
# 14. CALIBRATION CURVE DATA
# =====================================================

fraction_positive, mean_predicted = calibration_curve(
    y_test,
    test_probabilities,
    n_bins=10,
    strategy="quantile"
)

calibration_df = pd.DataFrame({
    "mean_predicted_probability": mean_predicted,
    "observed_fraction_positive": fraction_positive
})

calibration_df.to_csv(
    RESULT_DIR / "calibration_curve.csv",
    index=False
)

print("\nCalibration curve data:")
print(calibration_df)


# =====================================================
# 15. BOOTSTRAP 95% CONFIDENCE INTERVALS
# =====================================================

print("\nCalculating bootstrap confidence intervals...")

confidence_intervals = bootstrap_confidence_intervals(
    y_test,
    test_probabilities,
    best_threshold,
    iterations=BOOTSTRAP_ITERATIONS,
    random_state=RANDOM_STATE
)

print("\nBootstrap 95% confidence intervals:")

for metric, interval in confidence_intervals.items():
    print(
        metric,
        ":", interval["lower_95"],
        "to",
        interval["upper_95"]
    )


# =====================================================
# 16. SAVE TEST PREDICTIONS
# =====================================================

prediction_df = pd.DataFrame({
    "actual_label": np.asarray(y_test),
    "predicted_probability": test_probabilities,
    "predicted_label": (
        test_probabilities >= best_threshold
    ).astype(int)
})

prediction_df.to_csv(
    RESULT_DIR / "test_predictions.csv",
    index=False
)


# =====================================================
# 17. FEATURE IMPORTANCE
# =====================================================

# Feature importance is calculated from a separate
# uncalibrated estimator fitted only on training data.
# It is descriptive, not causal.

importance_model = models[best_model_name]

importance_model.fit(
    X_train,
    y_train
)

final_estimator = importance_model.named_steps["model"]

if hasattr(final_estimator, "feature_importances_"):

    importance_values = (
        final_estimator.feature_importances_
    )

elif hasattr(final_estimator, "coef_"):

    importance_values = np.abs(
        final_estimator.coef_[0]
    )

else:
    importance_values = None


if importance_values is not None:

    importance_df = pd.DataFrame({
        "Feature": features,
        "Importance": importance_values
    }).sort_values(
        by="Importance",
        ascending=False
    )

    importance_df.to_csv(
        RESULT_DIR / "feature_importance.csv",
        index=False
    )

    print("\nFeature importance:")
    print(importance_df)


# =====================================================
# 18. SAVE FINAL MODEL AND THRESHOLD
# =====================================================

# Preserve existing file names for Dashboard compatibility.

joblib.dump(
    calibrated_model,
    MODEL_DIR / "best_preckd_model.pkl"
)

threshold_data = {
    "model_name": best_model_name,
    "threshold": best_threshold,
    "calibration_method": "sigmoid",
    "target_definition": "UACR >= 30 mg/g",
    "research_only": True
}

with open(
    MODEL_DIR / "best_threshold.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        threshold_data,
        file,
        indent=4
    )


# =====================================================
# 19. SAVE COMPLETE METRICS
# =====================================================

metrics = {
    "model_name": best_model_name,
    "target_definition": "UACR >= 30 mg/g",
    "features": features,
    "data_split": {
        "training_rows": int(len(X_train)),
        "validation_rows": int(len(X_val)),
        "test_rows": int(len(X_test))
    },
    "cross_validation": {
        "folds": N_SPLITS,
        "mean_roc_auc": float(
            cv_results[best_model_name]
        ),
        "all_models": cv_results
    },
    "threshold": best_threshold,
    "calibration_method": "sigmoid",
    "test_metrics": test_metrics,
    "calibration_metrics": {
        "brier_score": float(brier_score),
        "log_loss": float(test_log_loss),
        **calibration_parameters
    },
    "bootstrap_95_percent_confidence_intervals": (
        confidence_intervals
    ),
    "test_class_distribution": {
        "negative": int((np.asarray(y_test) == 0).sum()),
        "positive": int((np.asarray(y_test) == 1).sum())
    },
    "research_only": True,
    "clinical_validation_completed": False
}

with open(
    RESULT_DIR / "model_metrics.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        metrics,
        file,
        indent=4,
        allow_nan=False
    )


# =====================================================
# 20. COMPLETION
# =====================================================

print("\n" + "=" * 65)
print("MODEL VALIDATION PIPELINE COMPLETED")
print("=" * 65)

print("\nSaved calibrated model:")
print(MODEL_DIR / "best_preckd_model.pkl")

print("\nSaved threshold:")
print(MODEL_DIR / "best_threshold.json")

print("\nSaved reports:")
for file_path in sorted(RESULT_DIR.glob("*")):
    print("-", file_path.name)

print("\nImportant:")
print(
    "These results are internal research evaluation results. "
    "They do not establish clinical validity or clinical readiness."
)
