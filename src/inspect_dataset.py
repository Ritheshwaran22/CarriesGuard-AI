import pandas as pd
from pathlib import Path

DATA_DIR = Path("dataset")

files = [
    "DEMO_J.xpt",
    "OHQ_J.xpt",
    "OHXDEN_J.xpt"
]

for filename in files:
    path = DATA_DIR / filename

    print("\n" + "=" * 60)
    print(f"FILE: {filename}")
    print("=" * 60)

    if not path.exists():
        print("File not found!")
        continue

    df = pd.read_sas(path, format="xport")

    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isnull().sum().to_string())

    print("\nFirst 5 records:")
    print(df.head().to_string())

print("\nDataset inspection completed!")