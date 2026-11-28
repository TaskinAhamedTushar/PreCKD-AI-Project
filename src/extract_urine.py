
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "ALB_CR_J.XPT"
OUTPUT_FILE = BASE_DIR / "data" / "urine_clean.csv"

# Load urine dataset
data = pd.read_sas(INPUT_FILE, format="xport")

print("Original Dataset Shape:", data.shape)

# Required columns
required_columns = [
    "SEQN",
    "URXUMA",
    "URXUCR",
    "URDACT"
]

available = [
    col for col in required_columns
    if col in data.columns
]

missing = [
    col for col in required_columns
    if col not in data.columns
]

# Extract data
clean_data = data[available].copy()

# Rename columns
clean_data = clean_data.rename(columns={
    "SEQN": "participant_id",
    "URXUMA": "urine_albumin_ug_ml",
    "URXUCR": "urine_creatinine_mg_dl",
    "URDACT": "uacr_mg_g"
})

# Save extracted data
clean_data.to_csv(OUTPUT_FILE, index=False)

print("\nUrine Data Extracted Successfully!")
print("Total Records:", len(clean_data))
print("Selected Columns:", clean_data.columns.tolist())
print("Missing Source Columns:", missing)
print("Saved File:", OUTPUT_FILE)
