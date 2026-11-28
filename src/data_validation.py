
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "data" / "patient_dataset.csv"


def validate_dataset():

    data = pd.read_csv(DATASET_PATH)

    print("Dataset Validation Report")
    print("-------------------------")

    print("\nTotal Rows:", len(data))
    print("Total Columns:", len(data.columns))

    print("\nMissing Values:")
    print(data.isnull().sum())

    print("\nDuplicate Rows:", data.duplicated().sum())

    print("\nData Types:")
    print(data.dtypes)


if __name__ == "__main__":
    validate_dataset()
