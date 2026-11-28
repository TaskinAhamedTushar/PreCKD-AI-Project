
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "DEMO_J.XPT"
OUTPUT_FILE = BASE_DIR / "data" / "demographics_clean.csv"

# Load NHANES data
data = pd.read_sas(INPUT_FILE, format="xport")

# Select required columns
required_columns = [
    "SEQN",
    "RIDAGEYR",
    "RIAGENDR",
    "RIDRETH3",
    "DMDEDUC2",
    "INDFMPIR"
]

# Check available columns
available = [
    col for col in required_columns
    if col in data.columns
]

missing = [
    col for col in required_columns
    if col not in data.columns
]

# Extract selected data
clean_data = data[available].copy()

# Rename columns
clean_data = clean_data.rename(columns={
    "SEQN": "participant_id",
    "RIDAGEYR": "age",
    "RIAGENDR": "gender_code",
    "RIDRETH3": "ethnicity_code",
    "DMDEDUC2": "education_code",
    "INDFMPIR": "income_ratio"
})

# Save extracted data
clean_data.to_csv(OUTPUT_FILE, index=False)

print("Demographic data extracted successfully!")
print("Total records:", len(clean_data))
print("Selected columns:", clean_data.columns.tolist())
print("Missing source columns:", missing)
print("Saved file:", OUTPUT_FILE)
