
import pandas as pd
from pathlib import Path
from getpass import getpass
from sqlalchemy import create_engine, URL, text

# =====================================
# DATABASE CONFIGURATION
# =====================================

DB_USER = "root"
DB_PASSWORD = getpass("Enter MySQL password: ")

connection_url = URL.create(
    "mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host="localhost",
    port=3306,
    database="ecommerce_analytics"
)

engine = create_engine(connection_url)

# =====================================
# CSV FILE LOCATION
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

csv_path = (
    BASE_DIR / "data" / "processed"
    / "olist_customers_dataset.csv"
)

# =====================================
# IMPORT CUSTOMERS DATA
# =====================================

try:
    print("\nCUSTOMERS DATA IMPORT")
    print("=" * 40)

    if not csv_path.exists():
        raise FileNotFoundError(
            f"CSV file not found: {csv_path}"
        )

    # Check existing records
    with engine.connect() as connection:
        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM customers")
        ).scalar()

    if existing_count > 0:
        raise ValueError(
            "Customers table is not empty. "
            "Import stopped to prevent duplicate records."
        )

    # Read CSV
    df = pd.read_csv(csv_path)

    print("CSV loaded successfully!")
    print("Rows found:", len(df))

    # Validate columns
    required_columns = [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state"
    ]

    if list(df.columns) != required_columns:
        raise ValueError(
            f"Unexpected CSV columns: {list(df.columns)}"
        )

    # Import into existing MySQL table
    df.to_sql(
        name="customers",
        con=engine,
        if_exists="append",
        index=False,
        chunksize=2000,
        method="multi"
    )

    # Verify import
    with engine.connect() as connection:
        imported_count = connection.execute(
            text("SELECT COUNT(*) FROM customers")
        ).scalar()

    print("\nIMPORT COMPLETED SUCCESSFULLY!")
    print("Records imported:", imported_count)

except Exception as error:
    print("\nIMPORT FAILED!")
    print("Reason:", error)

finally:
    engine.dispose()
