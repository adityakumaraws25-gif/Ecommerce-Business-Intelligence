
import pandas as pd
from pathlib import Path
from getpass import getpass
from sqlalchemy import create_engine, URL, text
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter

# ==========================================
# DATABASE CONNECTION
# ==========================================

password = getpass("Enter MySQL password: ")

url = URL.create(
    "mysql+pymysql",
    username="root",
    password=password,
    host="localhost",
    port=3306,
    database="ecommerce_analytics"
)

engine = create_engine(url)

# ==========================================
# OUTPUT LOCATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
EXCEL_DIR = BASE_DIR / "excel"

EXCEL_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = EXCEL_DIR / "Ecommerce_Business_Report.xlsx"

# ==========================================
# SQL BUSINESS REPORTS
# ==========================================

queries = {

    "Executive Summary": """
        SELECT 'Merchandise Revenue (BRL)' AS Metric,
        ROUND(SUM(i.price), 2) AS Value
        FROM order_items i
        JOIN orders o ON i.order_id = o.order_id
        WHERE o.order_status = 'delivered'

        UNION ALL

        SELECT 'Total Orders', COUNT(*)
        FROM orders

        UNION ALL

        SELECT 'Delivered Orders', COUNT(*)
        FROM orders
        WHERE order_status = 'delivered'

        UNION ALL

        SELECT 'Unique Customers',
        COUNT(DISTINCT customer_unique_id)
        FROM customers

        UNION ALL

        SELECT 'Average Order Value (BRL)',
        ROUND(SUM(i.price) /
            NULLIF(COUNT(DISTINCT i.order_id), 0), 2)
        FROM order_items i
        JOIN orders o ON i.order_id = o.order_id
        WHERE o.order_status = 'delivered'

        UNION ALL

        SELECT 'Delivery Completion Rate (%)',
        ROUND(100.0 * SUM(
            CASE WHEN order_status = 'delivered'
            THEN 1 ELSE 0 END
        ) / COUNT(*), 2)
        FROM orders

        UNION ALL

        SELECT 'Repeat Customer Rate (%)',
        ROUND(100.0 * SUM(frequency > 1) /
        NULLIF(COUNT(*), 0), 2)
        FROM (
            SELECT c.customer_unique_id,
            COUNT(DISTINCT o.order_id) AS frequency
            FROM customers c
            JOIN orders o
            ON c.customer_id = o.customer_id
            WHERE o.order_status = 'delivered'
            GROUP BY c.customer_unique_id
        ) customer_frequency
    """,

    "Monthly Sales": """
        SELECT
            DATE_FORMAT(
                o.order_purchase_timestamp, '%Y-%m'
            ) AS Sales_Month,
            COUNT(DISTINCT o.order_id) AS Total_Orders,
            ROUND(SUM(i.price), 2) AS Revenue_BRL
        FROM orders o
        JOIN order_items i ON o.order_id = i.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY Sales_Month
        ORDER BY Sales_Month
    """,

    "Product Performance": """
        SELECT
            COALESCE(
                t.product_category_name_english,
                p.product_category_name,
                'Unknown'
            ) AS Category,
            COUNT(*) AS Units_Sold,
            ROUND(SUM(i.price), 2) AS Revenue_BRL
        FROM order_items i
        JOIN products p
            ON i.product_id = p.product_id
        JOIN orders o
            ON i.order_id = o.order_id
        LEFT JOIN category_translation t
            ON p.product_category_name =
               t.product_category_name
        WHERE o.order_status = 'delivered'
        GROUP BY Category
        ORDER BY Revenue_BRL DESC
    """,

    "State Performance": """
        SELECT
            c.customer_state AS State,
            COUNT(DISTINCT c.customer_unique_id)
                AS Unique_Customers,
            COUNT(DISTINCT o.order_id) AS Total_Orders,
            ROUND(SUM(i.price), 2) AS Revenue_BRL
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        JOIN order_items i ON o.order_id = i.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY State
        ORDER BY Revenue_BRL DESC
    """,

    "Seller Performance": """
        SELECT
            s.seller_id AS Seller_ID,
            s.seller_city AS City,
            s.seller_state AS State,
            COUNT(DISTINCT o.order_id) AS Total_Orders,
            COUNT(*) AS Units_Sold,
            ROUND(SUM(i.price), 2) AS Revenue_BRL
        FROM sellers s
        JOIN order_items i ON s.seller_id = i.seller_id
        JOIN orders o ON i.order_id = o.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY s.seller_id, s.seller_city, s.seller_state
        ORDER BY Revenue_BRL DESC
    """,

    "Payment Analysis": """
        SELECT
            payment_type AS Payment_Method,
            COUNT(*) AS Transactions,
            COUNT(DISTINCT order_id) AS Total_Orders,
            ROUND(SUM(payment_value), 2) AS Payment_BRL
        FROM order_payments
        GROUP BY payment_type
        ORDER BY Payment_BRL DESC
    """,

    "Customer Retention": """
        WITH customer_frequency AS (
            SELECT
                c.customer_unique_id,
                COUNT(DISTINCT o.order_id) AS frequency
            FROM customers c
            JOIN orders o ON c.customer_id = o.customer_id
            WHERE o.order_status = 'delivered'
            GROUP BY c.customer_unique_id
        )
        SELECT
            CASE
                WHEN frequency = 1
                THEN 'One-time Customers'
                ELSE 'Repeat Customers'
            END AS Customer_Type,
            COUNT(*) AS Total_Customers
        FROM customer_frequency
        GROUP BY Customer_Type
    """,

    "Delivery Performance": """
        SELECT
            c.customer_state AS State,
            COUNT(*) AS Analyzed_Orders,

            ROUND(AVG(TIMESTAMPDIFF(
                HOUR,
                o.order_purchase_timestamp,
                o.order_delivered_customer_date
            ) / 24.0), 2) AS Avg_Delivery_Days,

            SUM(CASE WHEN
                DATE(o.order_delivered_customer_date) >
                DATE(o.order_estimated_delivery_date)
                THEN 1 ELSE 0 END
            ) AS Late_Orders,

            ROUND(100.0 * SUM(CASE WHEN
                DATE(o.order_delivered_customer_date) <=
                DATE(o.order_estimated_delivery_date)
                THEN 1 ELSE 0 END
            ) / COUNT(*), 2) AS On_Time_Rate_Pct

        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        WHERE o.order_status = 'delivered'
        AND o.order_delivered_customer_date IS NOT NULL
        AND o.order_estimated_delivery_date IS NOT NULL
        AND o.order_delivered_customer_date >=
            o.order_purchase_timestamp
        GROUP BY State
        ORDER BY Avg_Delivery_Days DESC
    """,

    "Customer Satisfaction": """
        SELECT
            review_score AS Review_Score,
            COUNT(*) AS Total_Reviews,
            ROUND(COUNT(*) * 100.0 /
                (SELECT COUNT(*) FROM order_reviews
                WHERE review_score BETWEEN 1 AND 5),
                2
            ) AS Percentage
        FROM order_reviews
        WHERE review_score BETWEEN 1 AND 5
        GROUP BY review_score
        ORDER BY review_score DESC
    """,

    "RFM Segmentation": """
        SELECT
            customer_segment AS Customer_Segment,
            COUNT(*) AS Total_Customers,
            ROUND(AVG(recency), 2) AS Avg_Recency,
            ROUND(AVG(frequency), 2) AS Avg_Frequency,
            ROUND(AVG(monetary), 2) AS Avg_Spending_BRL,
            ROUND(SUM(monetary), 2) AS Revenue_BRL
        FROM customer_rfm
        GROUP BY customer_segment
        ORDER BY Revenue_BRL DESC
    """
}

# ==========================================
# EXCEL REPORT GENERATION
# ==========================================

print("\nE-COMMERCE EXCEL REPORT GENERATOR")
print("=" * 55)

try:

    with pd.ExcelWriter(
        OUTPUT_FILE,
        engine="openpyxl"
    ) as writer:

        for sheet_name, query in queries.items():

            print(f"Generating: {sheet_name}")

            df = pd.read_sql(text(query), engine)

            df.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False
            )

        workbook = writer.book

        # ==================================
        # PROFESSIONAL FORMATTING
        # ==================================

        for sheet_index, worksheet in enumerate(
            workbook.worksheets, start=1
        ):

            worksheet.freeze_panes = "A2"
            worksheet.sheet_view.showGridLines = False

            # Add formatted Excel table
            if worksheet.max_row > 1:

                table = Table(
                    displayName=f"BusinessTable{sheet_index}",
                    ref=worksheet.dimensions
                )

                table.tableStyleInfo = TableStyleInfo(
                    name="TableStyleMedium2",
                    showFirstColumn=False,
                    showLastColumn=False,
                    showRowStripes=True,
                    showColumnStripes=False
                )

                worksheet.add_table(table)

            # Header formatting
            for cell in worksheet[1]:

                cell.fill = PatternFill(
                    "solid", fgColor="17365D"
                )

                cell.font = Font(
                    color="FFFFFF",
                    bold=True
                )

                cell.alignment = Alignment(
                    horizontal="center",
                    vertical="center"
                )

            worksheet.row_dimensions[1].height = 30

            # Column width and number formatting
            for column in worksheet.columns:

                column_letter = column[0].column_letter
                header = str(column[0].value)

                max_length = max(
                    len(str(cell.value or ""))
                    for cell in column
                )

                worksheet.column_dimensions[
                    column_letter
                ].width = min(max(max_length + 4, 16), 42)

                for cell in column[1:]:

                    if isinstance(cell.value, (int, float)):

                        if "BRL" in header:
                            cell.number_format = '"R$" #,##0.00'

                        elif any(word in header for word in [
                            "Avg", "Pct", "Percentage"
                        ]):
                            cell.number_format = '#,##0.00'

                        else:
                            cell.number_format = '#,##0'

            # Revenue conditional formatting
            for cell in worksheet[1]:

                if cell.value == "Revenue_BRL":

                    letter = get_column_letter(cell.column)

                    worksheet.conditional_formatting.add(
                        f"{letter}2:{letter}{worksheet.max_row}",
                        ColorScaleRule(
                            start_type="min",
                            start_color="FFFFFF",
                            end_type="max",
                            end_color="63BE7B"
                        )
                    )

        # Executive summary KPI formatting
        summary = workbook["Executive Summary"]

        for row in range(2, summary.max_row + 1):

            metric = str(summary.cell(row, 1).value)
            value = summary.cell(row, 2)

            if "BRL" in metric:
                value.number_format = '"R$" #,##0.00'
            elif "(%)" in metric:
                value.number_format = '0.00"%"'
            else:
                value.number_format = '#,##0'

            value.font = Font(
                bold=True,
                color="17365D",
                size=12
            )

        # ==================================
        # MONTHLY REVENUE LINE CHART
        # ==================================

        ws = workbook["Monthly Sales"]

        chart = LineChart()
        chart.title = "Monthly Revenue Trend"
        chart.y_axis.title = "Revenue (BRL)"
        chart.x_axis.title = "Month"

        chart.add_data(
            Reference(
                ws,
                min_col=3,
                min_row=1,
                max_row=ws.max_row
            ),
            titles_from_data=True
        )

        chart.set_categories(
            Reference(
                ws,
                min_col=1,
                min_row=2,
                max_row=ws.max_row
            )
        )

        chart.width = 26
        chart.height = 12
        chart.legend = None

        ws.add_chart(chart, "E2")

        # ==================================
        # BAR CHART GENERATOR
        # ==================================

        def add_bar_chart(
            sheet_name, title, value_col,
            category_col, limit, position
        ):

            ws = workbook[sheet_name]

            last_row = min(ws.max_row, limit + 1)

            chart = BarChart()
            chart.type = "bar"
            chart.title = title
            chart.width = 25
            chart.height = 12
            chart.legend = None

            chart.add_data(
                Reference(
                    ws,
                    min_col=value_col,
                    min_row=1,
                    max_row=last_row
                ),
                titles_from_data=True
            )

            chart.set_categories(
                Reference(
                    ws,
                    min_col=category_col,
                    min_row=2,
                    max_row=last_row
                )
            )

            chart.y_axis.reverseOrder = True

            ws.add_chart(chart, position)

        add_bar_chart(
            "Product Performance",
            "Top 10 Product Categories",
            3, 1, 10, "E2"
        )

        add_bar_chart(
            "State Performance",
            "Top 10 States by Revenue",
            4, 1, 10, "F2"
        )

        add_bar_chart(
            "Payment Analysis",
            "Payment Method Distribution",
            2, 1, 5, "F2"
        )

        add_bar_chart(
            "RFM Segmentation",
            "Customer Segments",
            2, 1, 10, "H2"
        )

    print("\n" + "=" * 55)
    print("EXCEL REPORT GENERATED SUCCESSFULLY!")
    print("Total worksheets:", len(queries))
    print("Saved at:", OUTPUT_FILE)
    print("=" * 55)

finally:
    engine.dispose()
