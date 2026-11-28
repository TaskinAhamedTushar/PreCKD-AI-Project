
import pandas as pd
from pathlib import Path

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# NHANES dataset path
FILE_PATH = BASE_DIR / "data" / "DEMO_J.XPT"

# Read XPT file
data = pd.read_sas(FILE_PATH, format="xport")

print("NHANES Dataset Loaded Successfully!")

print("\nDataset Shape:")
print(data.shape)

print("\nAvailable Columns:")
print(data.columns.tolist())

print("\nFirst 5 Records:")
print(data.head())
