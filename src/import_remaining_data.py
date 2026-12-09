
import pandas as pd
from pathlib import Path
from getpass import getpass
from sqlalchemy import create_engine, URL, text

# ==========================================
# DATABASE CONNECTION
# ==========================================

DB_PASSWORD = getpass("Enter MySQL password: ")

connection_url = URL.create(
    "mysql+pymysql",
    username="root",
    password=DB_PASSWORD,
    host="localhost",
    port=3306,
    database="ecommerce_analytics"
)

engine = create_engine(connection_url)

# ==========================================
# PROJECT PATH
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

# ==========================================
# CSV FILE AND MYSQL TABLE MAPPING
# ==========================================

datasets = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv"
}

# ==========================================
# IMPORT FUNCTION
# ==========================================

def import_dataset(table_name, file_name):

    file_path = DATA_DIR / file_name

    print(f"\nImporting: {table_name}")
    print("-" * 45)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with engine.connect() as connection:
        count = connection.execute(
            text(f"SELECT COUNT(*) FROM `{table_name}`")
        ).scalar()

    if count > 0:
        print(f"SKIPPED: Table already contains {count} records.")
        return

    total_rows = 0

    # Read large files in chunks to reduce memory usage
    for chunk in pd.read_csv(
        file_path,
        chunksize=50000,
        low_memory=False
    ):

        chunk.to_sql(
            name=table_name,
            con=engine,
            if_exists="append",
            index=False,
            chunksize=1000,
            method=None
        )

        total_rows += len(chunk)
        print(f"Imported {total_rows:,} rows...")

    print(f"SUCCESS: {table_name} imported!")
    print(f"Total records: {total_rows:,}")


# ==========================================
# MAIN PROGRAM
# ==========================================

try:

    print("\nE-COMMERCE DATA IMPORT STARTED")
    print("=" * 50)

    for table_name, file_name in datasets.items():
        import_dataset(table_name, file_name)

    print("\nALL DATASETS PROCESSED SUCCESSFULLY!")

except Exception as error:

    print("\nIMPORT STOPPED!")
    print("Error:", error)
    print("Do not rerun until the affected table is checked.")

finally:
    engine.dispose()
