
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "BIOPRO_J.XPT"
OUTPUT_FILE = BASE_DIR / "data" / "laboratory_clean.csv"

# Load laboratory dataset
data = pd.read_sas(INPUT_FILE, format="xport")

print("Original Dataset Shape:", data.shape)

# Required laboratory variables
required_columns = [
    "SEQN",
    "LBXSCR",
    "LBXSBU",
    "LBXSKSI",
    "LBXSPH",
    "LBXSNASI",
    "LBXSAL",
    "LBXSCA",
    "LBXSGL"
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

# Extract data
clean_data = data[available].copy()

# Rename columns
clean_data = clean_data.rename(columns={
    "SEQN": "participant_id",
    "LBXSCR": "creatinine_mg_dl",
    "LBXSBU": "bun_mg_dl",
    "LBXSKSI": "potassium_mmol_l",
    "LBXSPH": "phosphorus_mg_dl",
    "LBXSNASI": "sodium_mmol_l",
    "LBXSAL": "albumin_g_dl",
    "LBXSCA": "calcium_mg_dl",
    "LBXSGL": "glucose_mg_dl"
})

# Save extracted data
clean_data.to_csv(OUTPUT_FILE, index=False)

print("\nLaboratory Data Extracted Successfully!")
print("Total Records:", len(clean_data))
print("Selected Columns:", clean_data.columns.tolist())
print("Missing Source Columns:", missing)
print("Saved File:", OUTPUT_FILE)
