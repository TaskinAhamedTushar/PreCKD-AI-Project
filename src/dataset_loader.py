
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset location
DATASET_PATH = BASE_DIR / "data" / "patient_dataset.csv"


def load_dataset():
    if not DATASET_PATH.exists():
        print("Dataset file not found!")
        return None

    data = pd.read_csv(DATASET_PATH)

    print("Dataset loaded successfully!")
    print("Rows and Columns:", data.shape)
    print("\nColumn Names:")
    print(data.columns.tolist())

    return data


if __name__ == "__main__":
    dataset = load_dataset()
