import pandas as pd
from pathlib import Path
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "master_dataset.csv"
OUTPUT_FILE = BASE_DIR / "data" / "preprocessed_dataset.csv"

# Load dataset
df = pd.read_csv(DATA_FILE)

print("Original Dataset:", df.shape)

# Select useful features
features = [
    "age",
    "gender_code",
    "calories_kcal",
    "protein_g",
    "total_fat_g",
    "sodium_mg",
    "potassium_mg",
    "phosphorus_mg",
    "creatinine_mg_dl",
    "bun_mg_dl",
    "uacr_mg_g"
]

available_features = [col for col in features if col in df.columns]

df = df[["participant_id"] + available_features].copy()

# Convert columns to numeric
for col in available_features:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Handle missing values using median
for col in available_features:
    df[col] = df[col].fillna(df[col].median())

# Remove rows with no usable feature values
df = df.dropna(subset=available_features, how="all")

# Save processed dataset
df.to_csv(OUTPUT_FILE, index=False)

print("Preprocessing Completed Successfully!")
print("Final Dataset Shape:", df.shape)
print("Saved File:", OUTPUT_FILE)