
import pandas as pd
from pathlib import Path
from getpass import getpass
from sqlalchemy import create_engine, URL, text, inspect

# Database connection
password = getpass("Enter MySQL password: ")

url = URL.create(
    "mysql+pymysql",
    username="root",
    password=password,
    host="localhost",
    port=3306,
    database="ecommerce_analytics",
    query={"charset": "utf8mb4"}
)

engine = create_engine(url)

# Dataset folder
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"

# CSV to MySQL table mapping
datasets = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
    "geolocation": "olist_geolocation_dataset.csv"
}

results = []

print("\nE-COMMERCE DATA IMPORT")
print("=" * 60)

try:
    existing_tables = inspect(engine).get_table_names()

    for table, filename in datasets.items():

        print(f"\nImporting: {table}")
        print("-" * 50)

        try:
            path = DATA_DIR / filename

            if not path.exists():
                raise FileNotFoundError(filename)

            if table not in existing_tables:
                raise ValueError("MySQL table does not exist")

            csv_count = sum(
                len(chunk)
                for chunk in pd.read_csv(
                    path, chunksize=50000
                )
            )

            with engine.begin() as connection:

                existing_count = connection.execute(
                    text(f"SELECT COUNT(*) FROM `{table}`")
                ).scalar()

                if existing_count == csv_count and csv_count > 0:
                    print("Already imported. Skipping.")
                    results.append((table, csv_count, "COUNT MATCH"))
                    continue

                if existing_count > 0:
                    raise ValueError(
                        "Table contains incomplete or unexpected data."
                    )

                imported = 0

                for chunk in pd.read_csv(
                    path,
                    chunksize=50000,
                    low_memory=False
                ):

                    chunk.to_sql(
                        name=table,
                        con=connection,
                        if_exists="append",
                        index=False,
                        chunksize=1000
                    )

                    imported += len(chunk)

                    print(f"Imported {imported:,} rows")

                mysql_count = connection.execute(
                    text(f"SELECT COUNT(*) FROM `{table}`")
                ).scalar()

                if mysql_count != csv_count:
                    raise ValueError("Record count mismatch")

            print(f"SUCCESS: {table}")
            results.append((table, mysql_count, "SUCCESS"))

        except Exception as error:

            print(f"FAILED: {table}")
            print("Reason:", error)

            results.append((table, None, "FAILED"))

    print("\n" + "=" * 60)
    print("FINAL IMPORT REPORT")
    print("=" * 60)

    report = pd.DataFrame(
        results,
        columns=["Table", "Records", "Status"]
    )

    print(report.to_string(index=False))

    if report["Status"].isin(["SUCCESS", "COUNT MATCH"]).all():
        print("\nALL NINE DATASETS PASSED ROW COUNT CHECKS!")
    else:
        print("\nSome datasets require attention.")

finally:
    engine.dispose()
