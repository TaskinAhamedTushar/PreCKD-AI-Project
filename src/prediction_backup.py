import pandas as pd
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    roc_auc_score
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "master_dataset.csv"

# Load dataset
df = pd.read_csv(DATA_FILE)

# Check required columns
required = [
    "age",
    "creatinine_mg_dl",
    "uacr_mg_g"
]

for col in required:
    if col not in df.columns:
        raise ValueError(f"Required column missing: {col}")

# Select features
features = [
    col for col in [
        "age",
        "gender_code",
        "creatinine_mg_dl",
        "bun_mg_dl",
        "potassium_mmol_l",
        "phosphorus_mg_dl",
        "albumin_g_dl"
    ]
    if col in df.columns
]

# Research screening label (NOT a CKD diagnosis)
# UACR >= 30 mg/g is an albuminuria screening threshold.
df["risk_label"] = (
    pd.to_numeric(df["uacr_mg_g"], errors="coerce") >= 30
).astype(int)

# Keep rows with a measurable UACR and at least one feature
df = df.dropna(subset=["uacr_mg_g"])

X = df[features].apply(pd.to_numeric, errors="coerce")
y = df["risk_label"]

if y.nunique() < 2:
    raise ValueError("The dataset contains only one target class.")

# Split data before imputation/model training
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Random Forest pipeline
rf_model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("model", RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced"
    ))
])

# Gradient Boosting pipeline
gb_model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("model", GradientBoostingClassifier(random_state=42))
])

models = {
    "Random Forest": rf_model,
    "Gradient Boosting": gb_model
}

for name, model in models.items():
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    print("\n", "=" * 45)
    print(name)
    print("Accuracy:", accuracy_score(y_test, predictions))
    print("Confusion Matrix:\n", confusion_matrix(y_test, predictions))
    print("Classification Report:\n",
          classification_report(y_test, predictions, zero_division=0))

    if y_test.nunique() == 2:
        probabilities = model.predict_proba(X_test)[:, 1]
        print("ROC-AUC:", roc_auc_score(y_test, probabilities))

print("\nResearch screening model evaluation completed.")
print("This is not a clinical CKD diagnosis.")