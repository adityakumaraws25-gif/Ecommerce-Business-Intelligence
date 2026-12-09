
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

files = [
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "product_category_name_translation.csv"
]

print("\nCHECKING CSV DATASETS")
print("=" * 50)

for file in files:
    path = DATA_DIR / file

    print(f"\nFile: {file}")

    if not path.exists():
        print("ERROR: File not found!")
        continue

    df = pd.read_csv(path, nrows=5)

    print("File exists: YES")
    print("Columns:", df.columns.tolist())
    print("Sample rows:")
    print(df.head(2).to_string(index=False))
