
import pandas as pd
from pathlib import Path

# ==========================================
# PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# DATA CLEANING FUNCTION
# ==========================================

def clean_dataset(file_path):

    print("\n" + "=" * 60)
    print("PROCESSING:", file_path.name)
    print("=" * 60)

    # Load dataset
    df = pd.read_csv(file_path, low_memory=False)

    original_rows = len(df)
    original_columns = len(df.columns)

    # Standardize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # Remove extra spaces from text columns
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].str.strip()

        # Convert empty strings into missing values
        df[column] = df[column].replace("", pd.NA)

    # Identify exact duplicate records
    duplicate_count = int(df.duplicated().sum())

    # Remove exact duplicates only
    df = df.drop_duplicates().copy()

    # Convert date and timestamp columns
    date_columns = [
        col for col in df.columns
        if "date" in col or "timestamp" in col
    ]

    for column in date_columns:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce"
        )

    # Calculate missing values
    missing_values = int(df.isna().sum().sum())

    missing_by_column = df.isna().sum()

    # Save cleaned dataset
    output_path = PROCESSED_DIR / file_path.name
    df.to_csv(output_path, index=False)

    # Display report
    print("Original Rows:", original_rows)
    print("Original Columns:", original_columns)
    print("Duplicate Rows Removed:", duplicate_count)
    print("Missing Values Remaining:", missing_values)
    print("Final Rows:", len(df))

    print("\nMissing Values by Column:")
    print(missing_by_column[missing_by_column > 0])

    print("\nSaved:", output_path.name)

    return {
        "file_name": file_path.name,
        "original_rows": original_rows,
        "final_rows": len(df),
        "columns": original_columns,
        "duplicates_removed": duplicate_count,
        "missing_values_remaining": missing_values,
        "status": "Success"
    }


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    print("=" * 60)
    print("E-COMMERCE DATA CLEANING PIPELINE")
    print("=" * 60)

    csv_files = sorted(RAW_DIR.glob("*.csv"))

    if not csv_files:
        print("ERROR: No CSV files found in data/raw/")
        return

    reports = []

    for file in csv_files:

        try:
            result = clean_dataset(file)
            reports.append(result)

        except Exception as error:

            print("\nERROR PROCESSING:", file.name)
            print(error)

            reports.append({
                "file_name": file.name,
                "original_rows": None,
                "final_rows": None,
                "columns": None,
                "duplicates_removed": None,
                "missing_values_remaining": None,
                "status": f"Failed: {error}"
            })

    # Generate data quality report
    report_df = pd.DataFrame(reports)

    report_path = (
        PROCESSED_DIR / "data_quality_report.csv"
    )

    report_df.to_csv(report_path, index=False)

    print("\n" + "=" * 60)
    print("FINAL DATA CLEANING REPORT")
    print("=" * 60)

    print(report_df.to_string(index=False))

    print("\nSuccessful Files:",
          (report_df["status"] == "Success").sum())

    print("Total Files:", len(csv_files))

    print("\nReport saved at:", report_path)
    print("\nDATA CLEANING COMPLETED!")


if __name__ == "__main__":
    main()
