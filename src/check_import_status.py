
import pandas as pd
import pymysql
import getpass
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

password = getpass.getpass("Enter MySQL root password: ")

connection = pymysql.connect(
    host="localhost",
    user="root",
    password=password,
    database="ecommerce_analytics"
)

datasets = {
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv"
}

try:
    with connection.cursor() as cursor:
        for table, filename in datasets.items():
            print("\n" + "=" * 50)
            print("Table:", table)

            file_path = os.path.join(RAW_DIR, filename)

            if not os.path.exists(file_path):
                print("CSV file not found!")
                continue

            csv_count = sum(
                len(chunk)
                for chunk in pd.read_csv(file_path, chunksize=50000)
            )

            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            mysql_count = cursor.fetchone()[0]

            print("CSV records :", csv_count)
            print("MySQL records:", mysql_count)

            if csv_count == mysql_count:
                print("STATUS: MATCHED")
            elif mysql_count == 0:
                print("STATUS: NOT IMPORTED")
            else:
                print("STATUS: INCOMPLETE OR DIFFERENT")

finally:
    connection.close()

print("\nImport status check completed.")
