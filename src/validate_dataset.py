import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "master_dataset.csv"

# Load master dataset
df = pd.read_csv(DATA_FILE)

print("=" * 55)
print("MASTER DATASET VALIDATION REPORT")
print("=" * 55)

# Dataset overview
print("\n1. Dataset Shape:")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

# Column names
print("\n2. Available Columns:")
print(df.columns.tolist())

# Missing values
print("\n3. Missing Values:")
print(df.isnull().sum().sort_values(ascending=False))

# Duplicate participants
print("\n4. Duplicate Participant IDs:")
print(df["participant_id"].duplicated().sum())

# Data types
print("\n5. Data Types:")
print(df.dtypes)

# Basic statistics
print("\n6. Statistical Summary:")
print(df.describe())

# Check required columns
required_columns = [
    "participant_id",
    "age",
    "gender_code",
    "calories_kcal",
    "protein_g",
    "creatinine_mg_dl",
    "bun_mg_dl",
    "uacr_mg_g"
]

print("\n7. Required Column Check:")
for column in required_columns:
    if column in df.columns:
        print(f"{column}: FOUND")
    else:
        print(f"{column}: MISSING")

print("\n" + "=" * 55)
print("DATA VALIDATION COMPLETED")
print("=" * 55)