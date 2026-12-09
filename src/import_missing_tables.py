
import os
import getpass
import pandas as pd
from sqlalchemy import create_engine, URL, text

# Project folders
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

# MySQL connection
password = getpass.getpass("Enter MySQL root password: ")

connection_url = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password=password,
    host="localhost",
    port=3306,
    database="ecommerce_analytics"
)

engine = create_engine(connection_url)

# Datasets to import
datasets = {
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv"
}

for table, filename in datasets.items():

    print("\n" + "=" * 55)
    print("IMPORTING:", table)

    file_path = os.path.join(RAW_DIR, filename)

    if not os.path.exists(file_path):
        print("ERROR: CSV file not found:", filename)
        continue

    try:
        # Each table gets its own transaction.
        # If its import fails, that table's changes are rolled back.
        with engine.begin() as connection:

            result = connection.execute(
                text(f"SELECT COUNT(*) FROM `{table}`")
            )
            existing_count = result.scalar()

            if existing_count > 0:
                print("SKIPPED: Table already contains records.")
                continue

            total_imported = 0

            for chunk in pd.read_csv(file_path, chunksize=10000):

                chunk.to_sql(
                    name=table,
                    con=connection,
                    if_exists="append",
                    index=False,
                    chunksize=1000
                )

                total_imported += len(chunk)
                print("Imported records:", total_imported)

        # Verify after successful commit
        with engine.connect() as connection:
            result = connection.execute(
                text(f"SELECT COUNT(*) FROM `{table}`")
            )
            final_count = result.scalar()

        print("SUCCESS!")
        print("Total records in MySQL:", final_count)

    except Exception as error:
        print("IMPORT FAILED:", table)
        print("Error:", error)
        print("You can investigate this table before retrying.")

engine.dispose()

print("\nALL IMPORT TASKS FINISHED.")
