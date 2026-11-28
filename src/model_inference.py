
import json
import joblib
import numpy as np
import pandas as pd

from pathlib import Path


# ==================================================
# 1. PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "best_preckd_model.pkl"
THRESHOLD_PATH = BASE_DIR / "models" / "best_threshold.json"


# ==================================================
# 2. MODEL FEATURES
# ==================================================

FEATURES = [
    "age",
    "gender_code",
    "creatinine_mg_dl",
    "bun_mg_dl",
    "potassium_mmol_l",
    "phosphorus_mg_dl",
    "albumin_g_dl"
]


# ==================================================
# 3. LOAD MODEL AND THRESHOLD
# ==================================================

def load_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    if not THRESHOLD_PATH.exists():
        raise FileNotFoundError(
            f"Threshold file not found: {THRESHOLD_PATH}"
        )

    model = joblib.load(MODEL_PATH)

    with open(THRESHOLD_PATH, "r", encoding="utf-8") as file:
        threshold_data = json.load(file)

    if "threshold" not in threshold_data:
        raise ValueError(
            "Threshold missing from best_threshold.json"
        )

    threshold = float(threshold_data["threshold"])

    if not np.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("Invalid model threshold.")

    # Verify trained feature order when available.
    model_features = getattr(
        model,
        "feature_names_in_",
        None
    )

    if model_features is not None:
        if list(model_features) != FEATURES:
            raise ValueError(
                "Model feature mismatch.\n"
                f"Saved: {list(model_features)}\n"
                f"Expected: {FEATURES}"
            )

    # Confirm that the model supports probability prediction.
    if not hasattr(model, "predict_proba"):
        raise TypeError(
            "The saved model does not support predict_proba()."
        )

    # Confirm positive class exists.
    classes = getattr(model, "classes_", None)

    if classes is None or 1 not in classes:
        raise ValueError(
            "Model does not contain the expected positive class (1)."
        )

    model_name = threshold_data.get(
        "model_name",
        type(model).__name__
    )

    return model, threshold, model_name


# ==================================================
# 4. INPUT VALIDATION
# ==================================================

def prepare_patient_input(patient_data):

    if not isinstance(patient_data, dict):
        raise TypeError(
            "patient_data must be a dictionary."
        )

    missing = [
        feature
        for feature in FEATURES
        if feature not in patient_data
        or patient_data[feature] is None
    ]

    if missing:
        raise ValueError(
            "Missing required features: "
            + ", ".join(missing)
        )

    try:
        values = [
            float(patient_data[feature])
            for feature in FEATURES
        ]

    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "All model input features must be numeric."
        )

    if not np.all(np.isfinite(values)):
        raise ValueError(
            "Input contains NaN or infinite values."
        )

    input_data = pd.DataFrame(
        [values],
        columns=FEATURES
    )

    return input_data


# ==================================================
# 5. ALBUMINURIA SCREENING PREDICTION
# ==================================================

def predict_albuminuria_risk(patient_data):
    """
    Research-only albuminuria screening estimate.

    This model does not diagnose CKD.
    """

    model, threshold, model_name = load_model()

    input_data = prepare_patient_input(patient_data)

    # Find the probability column corresponding to class 1.
    classes = list(model.classes_)
    positive_class_index = classes.index(1)

    probabilities = model.predict_proba(input_data)

    probability = float(
        probabilities[0][positive_class_index]
    )

    if not np.isfinite(probability):
        raise ValueError(
            "Model returned an invalid probability."
        )

    probability = float(
        np.clip(probability, 0.0, 1.0)
    )

    is_positive = probability >= threshold

    result = (
        "Positive albuminuria screening"
        if is_positive
        else "Negative albuminuria screening"
    )

    return {
        "probability": round(probability, 4),
        "probability_percent": round(probability * 100, 2),
        "threshold": round(threshold, 4),
        "result": result,
        "model_name": model_name,
        "warning": (
            "Research screening estimate only. "
            "This is not a CKD diagnosis. "
            "A single UACR measurement cannot establish CKD."
        )
    }


# ==================================================
# 6. BASIC MODEL INFERENCE TEST
# ==================================================

if __name__ == "__main__":

    test_patient = {
        "age": 45,
        "gender_code": 1,
        "creatinine_mg_dl": 1.0,
        "bun_mg_dl": 15.0,
        "potassium_mmol_l": 4.2,
        "phosphorus_mg_dl": 3.5,
        "albumin_g_dl": 4.0
    }

    print("\nMODEL INFERENCE TEST")
    print("=" * 50)

    model, threshold, model_name = load_model()

    print("Model loaded successfully.")
    print("Model:", model_name)
    print("Threshold:", threshold)
    print("Features:", FEATURES)

    print("\nRunning prediction...")

    prediction = predict_albuminuria_risk(
        test_patient
    )

    print("\nPrediction Result:")
    print(json.dumps(
        prediction,
        indent=4,
        ensure_ascii=False
    ))

    print("\nALL INFERENCE TESTS COMPLETED")
