
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "DR1TOT_J.XPT"
OUTPUT_FILE = BASE_DIR / "data" / "dietary_clean.csv"

# Load dietary dataset
data = pd.read_sas(INPUT_FILE, format="xport")

print("Original Dataset Shape:", data.shape)

# Required nutritional columns
required_columns = [
    "SEQN",
    "DR1TKCAL",
    "DR1TPROT",
    "DR1TCARB",
    "DR1TTFAT",
    "DR1TSODI",
    "DR1TPOTA",
    "DR1TPHOS"
]

available = [
    col for col in required_columns
    if col in data.columns
]

missing = [
    col for col in required_columns
    if col not in data.columns
]

# Extract available columns
clean_data = data[available].copy()

# Rename columns
clean_data = clean_data.rename(columns={
    "SEQN": "participant_id",
    "DR1TKCAL": "calories_kcal",
    "DR1TPROT": "protein_g",
    "DR1TCARB": "carbohydrate_g",
    "DR1TTFAT": "total_fat_g",
    "DR1TSODI": "sodium_mg",
    "DR1TPOTA": "potassium_mg",
    "DR1TPHOS": "phosphorus_mg"
})

clean_data.to_csv(OUTPUT_FILE, index=False)

print("\nDietary Data Extracted Successfully!")
print("Total Records:", len(clean_data))
print("Selected Columns:", clean_data.columns.tolist())
print("Missing Columns:", missing)
print("Saved File:", OUTPUT_FILE)
