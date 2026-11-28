import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Load all extracted datasets
demographics = pd.read_csv(DATA_DIR / "demographics_clean.csv")
dietary = pd.read_csv(DATA_DIR / "dietary_clean.csv")
laboratory = pd.read_csv(DATA_DIR / "laboratory_clean.csv")
urine = pd.read_csv(DATA_DIR / "urine_clean.csv")

# Merge datasets using participant_id
master_data = demographics.merge(dietary, on="participant_id", how="inner")
master_data = master_data.merge(laboratory, on="participant_id", how="left")
master_data = master_data.merge(urine, on="participant_id", how="left")

# Remove duplicate participants if any
master_data = master_data.drop_duplicates(subset="participant_id")

# Save master dataset
OUTPUT_FILE = DATA_DIR / "master_dataset.csv"
master_data.to_csv(OUTPUT_FILE, index=False)

print("=" * 50)
print("MASTER DATASET CREATED SUCCESSFULLY!")
print("Total Participants:", len(master_data))
print("Total Columns:", len(master_data.columns))
print("Missing Values:", master_data.isnull().sum().sum())
print("Saved File:", OUTPUT_FILE)
print("=" * 50)
print(master_data.head())