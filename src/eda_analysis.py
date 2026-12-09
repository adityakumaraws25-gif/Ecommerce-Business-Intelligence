
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"
CHART_DIR = REPORT_DIR / "charts"

CHART_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("E-COMMERCE EXPLORATORY DATA ANALYSIS")
print("=" * 60)


# ==========================================
# LOAD DATASETS
# ==========================================

orders = pd.read_csv(
    DATA_DIR / "olist_orders_dataset.csv",
    parse_dates=["order_purchase_timestamp",
                 "order_delivered_customer_date"]
)

items = pd.read_csv(DATA_DIR / "olist_order_items_dataset.csv")
customers = pd.read_csv(DATA_DIR / "olist_customers_dataset.csv")
products = pd.read_csv(DATA_DIR / "olist_products_dataset.csv")
reviews = pd.read_csv(DATA_DIR / "olist_order_reviews_dataset.csv")
payments = pd.read_csv(DATA_DIR / "olist_order_payments_dataset.csv")
translation = pd.read_csv(
    DATA_DIR / "product_category_name_translation.csv"
)

print("\nAll required datasets loaded successfully!")


# ==========================================
# PREPARE DATA
# ==========================================

# Attach order information to each order item
sales = items.merge(
    orders,
    on="order_id",
    how="inner"
)

# Attach product information
sales = sales.merge(
    products,
    on="product_id",
    how="left"
)

# Attach customer location
sales = sales.merge(
    customers[["customer_id", "customer_state"]],
    on="customer_id",
    how="left"
)

# Translate product category names
sales = sales.merge(
    translation,
    on="product_category_name",
    how="left"
)

sales["category_name_english"] = (
    sales["product_category_name_english"]
    .fillna(sales["product_category_name"])
    .fillna("Unknown")
)

# Sales revenue is based on item price.
# Freight is tracked separately.
sales["order_purchase_timestamp"] = pd.to_datetime(
    sales["order_purchase_timestamp"],
    errors="coerce"
)

sales["revenue"] = sales["price"].fillna(0)

sales["month"] = (
    sales["order_purchase_timestamp"]
    .dt.to_period("M")
    .astype(str)
)

# ==========================================
# 1. SALES PERFORMANCE
# ==========================================

monthly_sales = (
    sales.groupby("month")
    .agg(
        total_revenue=("revenue", "sum"),
        total_orders=("order_id", "nunique")
    )
    .reset_index()
)

monthly_sales.to_csv(
    REPORT_DIR / "monthly_sales_analysis.csv",
    index=False
)

# ==========================================
# 2. PRODUCT CATEGORY ANALYSIS
# ==========================================

category_sales = (
    sales.groupby("category_name_english")
    .agg(
        total_revenue=("revenue", "sum"),
        total_products_sold=("order_item_id", "count")
    )
    .sort_values("total_revenue", ascending=False)
    .reset_index()
)

category_sales.to_csv(
    REPORT_DIR / "category_sales_analysis.csv",
    index=False
)

# ==========================================
# 3. GEOGRAPHICAL ANALYSIS
# ==========================================

state_sales = (
    sales.groupby("customer_state")
    .agg(
        total_revenue=("revenue", "sum"),
        total_orders=("order_id", "nunique")
    )
    .sort_values("total_revenue", ascending=False)
    .reset_index()
)

state_sales.to_csv(
    REPORT_DIR / "state_sales_analysis.csv",
    index=False
)


# ==========================================
# 4. CUSTOMER ANALYSIS - CORRECTED
# ==========================================

# Map order records to unique customer identities
customer_mapping = orders[
    ["customer_id", "order_id"]
].merge(
    customers[["customer_id", "customer_unique_id"]],
    on="customer_id",
    how="left"
)

# Count orders placed by each unique customer
customer_orders = (
    customer_mapping.groupby("customer_unique_id")
    .agg(total_orders=("order_id", "nunique"))
    .reset_index()
)

total_customers = customer_orders["customer_unique_id"].nunique()

repeat_customers = (
    customer_orders["total_orders"] > 1
).sum()

repeat_rate = (
    repeat_customers / total_customers * 100
    if total_customers else 0
)

customer_orders.to_csv(
    REPORT_DIR / "customer_order_analysis.csv",
    index=False
)

print("\nCustomer Analysis:")
print("Unique Customers:", total_customers)
print("Repeat Customers:", repeat_customers)
print(f"Repeat Customer Rate: {repeat_rate:.2f}%")


# ==========================================
# 5. AVERAGE ORDER VALUE
# ==========================================

order_revenue = (
    sales.groupby("order_id")["revenue"]
    .sum()
)

total_revenue = sales["revenue"].sum()
total_orders = sales["order_id"].nunique()

average_order_value = (
    total_revenue / total_orders
    if total_orders else 0
)

# ==========================================
# 6. DELIVERY PERFORMANCE
# ==========================================

orders["delivery_days"] = (
    orders["order_delivered_customer_date"]
    - orders["order_purchase_timestamp"]
).dt.total_seconds() / 86400

delivery_data = orders[
    orders["delivery_days"].notna()
    & (orders["delivery_days"] >= 0)
]

average_delivery_days = (
    delivery_data["delivery_days"].mean()
)

# ==========================================
# 7. CUSTOMER REVIEW ANALYSIS
# ==========================================

average_review = reviews[
    "review_score"
].mean()

# ==========================================
# 8. BUSINESS KPI REPORT
# ==========================================

kpi_report = pd.DataFrame({
    "Metric": [
        "Total Revenue (BRL)",
        "Total Orders",
        "Unique Customers",
        "Average Order Value (BRL)",
        "Repeat Customer Rate (%)",
        "Average Delivery Days",
        "Average Review Score"
    ],
    "Value": [
        total_revenue,
        total_orders,
        total_customers,
        average_order_value,
        repeat_rate,
        average_delivery_days,
        average_review
    ]
})

kpi_report.to_csv(
    REPORT_DIR / "business_kpi_report.csv",
    index=False
)

# ==========================================
# 9. VISUALIZATIONS
# ==========================================

# Monthly Revenue Chart
plt.figure(figsize=(12, 6))
plt.plot(
    monthly_sales["month"],
    monthly_sales["total_revenue"],
    marker="o"
)
plt.title("Monthly E-Commerce Revenue")
plt.xlabel("Month")
plt.ylabel("Revenue (BRL)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(CHART_DIR / "monthly_revenue.png")
plt.close()

# Top 10 Product Categories
top_categories = category_sales.head(10).sort_values(
    "total_revenue"
)

plt.figure(figsize=(12, 7))
plt.barh(
    top_categories["category_name_english"],
    top_categories["total_revenue"]
)
plt.title("Top 10 Product Categories by Revenue")
plt.xlabel("Revenue (BRL)")
plt.tight_layout()
plt.savefig(CHART_DIR / "top_categories.png")
plt.close()

# State Revenue
top_states = state_sales.head(10).sort_values(
    "total_revenue"
)

plt.figure(figsize=(10, 6))
plt.barh(
    top_states["customer_state"],
    top_states["total_revenue"]
)
plt.title("Top 10 States by Revenue")
plt.xlabel("Revenue (BRL)")
plt.tight_layout()
plt.savefig(CHART_DIR / "state_revenue.png")
plt.close()

# Customer Order Distribution
plt.figure(figsize=(10, 6))
customer_orders["total_orders"].value_counts().sort_index().head(10).plot(
    kind="bar"
)
plt.title("Customer Order Frequency")
plt.xlabel("Number of Orders")
plt.ylabel("Number of Customers")
plt.tight_layout()
plt.savefig(CHART_DIR / "customer_orders.png")
plt.close()

# ==========================================
# FINAL RESULTS
# ==========================================

print("\n" + "=" * 60)
print("BUSINESS PERFORMANCE SUMMARY")
print("=" * 60)

print(f"Total Revenue: R$ {total_revenue:,.2f}")
print(f"Total Orders: {total_orders:,}")
print(f"Unique Customers: {total_customers:,}")
print(f"Average Order Value: R$ {average_order_value:,.2f}")
print(f"Repeat Customer Rate: {repeat_rate:.2f}%")
print(f"Average Delivery Days: {average_delivery_days:.2f}")
print(f"Average Review Score: {average_review:.2f}")

print("\nTop 5 Product Categories:")
print(category_sales.head(5).to_string(index=False))

print("\nTop 5 States:")
print(state_sales.head(5).to_string(index=False))

print("\nCharts saved in:", CHART_DIR)
print("Reports saved in:", REPORT_DIR)

print("\nEDA ANALYSIS COMPLETED SUCCESSFULLY!")
