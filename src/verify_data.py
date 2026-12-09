
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"

print("=" * 50)
print("E-COMMERCE DATASET VERIFICATION")
print("=" * 50)

csv_files = list(DATA_DIR.glob("*.csv"))

print(f"\nTotal CSV files found: {len(csv_files)}")

for file in sorted(csv_files):
    try:
        df = pd.read_csv(file)

        print("\nFile:", file.name)
        print("Rows:", df.shape[0])
        print("Columns:", df.shape[1])

    except Exception as e:
        print("Error:", file.name, e)

if len(csv_files) == 9:
    print("\nSUCCESS: All nine CSV files detected!")
else:
    print("\nPlease check your CSV files.")

print("\nVerification completed.")
