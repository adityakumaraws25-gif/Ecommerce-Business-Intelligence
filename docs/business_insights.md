# E-Commerce Business Intelligence – Business Insights Report

## 1. Executive Summary

This project analyzes the Brazilian Olist e-commerce dataset covering the 2016–2018 period. The objective is to transform raw transactional data into actionable business insights using Python, MySQL, Excel and Power BI.

The analysis focuses on sales performance, customer behavior, product demand, geographical revenue distribution, seller performance, payment preferences and operational efficiency.

## 2. Key Performance Indicators

| Business Metric | Result |
|---|---:|
| Total Merchandise Revenue | R$13,221,498.11 |
| Total Orders | 99,441 |
| Delivered Orders | 96,478 |
| Unique Customers | 96,096 |
| Average Order Value | R$137.04 |
| Total Units Sold | Approximately 110,000 |
| Total Freight | Approximately R$2.20 million |
| Total Payments | Approximately R$16.01 million |
| Delivery Completion Rate | 97.02% |
| On-Time Delivery Rate | 93.23% |
| Average Delivery Time | 12.54 days |
| Average Review Score | 4.09/5 |
| Canceled Orders | 625 |
| Delivered Customers | 93,358 |
| One-Time Customers | 90,557 |
| Repeat Customers | 2,801 |
| Repeat Customer Rate | 3.00% |

## 3. Sales Performance Insights

The marketplace generated R$13.22 million in merchandise revenue from delivered orders, with an average order value of R$137.04.

Monthly sales demonstrate substantial growth during the observed period.

### Recommendations

- Introduce product bundles and cross-selling strategies.
- Analyze seasonal purchasing patterns.
- Improve inventory planning for high-demand periods.
- Monitor monthly revenue growth.

## 4. Product Category Performance

| Product Category | Merchandise Revenue |
|---|---:|
| Health & Beauty | R$1,233,131.72 |
| Watches & Gifts | R$1,166,176.98 |
| Bed, Bath & Table | R$1,023,434.76 |
| Sports & Leisure | R$954,852.55 |
| Computers & Accessories | R$888,724.61 |

Health & Beauty is the highest-revenue product category.

### Recommendations

- Prioritize inventory availability for high-performing categories.
- Develop targeted category-specific promotions.
- Evaluate product profitability before expanding inventory investment.

## 5. Geographical Performance

| State | Merchandise Revenue |
|---|---:|
| São Paulo | R$5,067,633.16 |
| Rio de Janeiro | R$1,759,651.13 |
| Minas Gerais | R$1,552,481.83 |
| Rio Grande do Sul | R$728,897.47 |
| Paraná | R$666,063.51 |

São Paulo contributes approximately 38.33% of total delivered merchandise revenue, indicating significant geographical concentration.

### Recommendations

- Strengthen logistics and inventory availability in São Paulo.
- Evaluate expansion opportunities in underserved regions.
- Develop region-specific marketing campaigns.

## 6. Customer Retention Analysis

Only 3.00% of customers with delivered orders made repeat purchases during the observed period.

Out of 93,358 delivered-order customers, 90,557 purchased only once and 2,801 purchased multiple times.

### Recommendations

- Introduce customer loyalty programs.
- Offer second-purchase incentives.
- Develop personalized marketing campaigns.
- Use customer segmentation to target retention initiatives.

## 7. RFM Customer Segmentation

Customers were segmented using Recency, Frequency and Monetary analysis.

Observed customer segments include:

- New Customers
- Need Attention
- Lost Customers
- Potential Loyalists

RFM analysis supports customer prioritization and targeted marketing strategies.

### Recommendations

- New Customers: Encourage second purchases.
- Need Attention: Deliver personalized engagement campaigns.
- Lost Customers: Test customer reactivation offers.
- Potential Loyalists: Encourage frequent purchases through loyalty benefits.

## 8. Operational Performance

The business achieved a delivery completion rate of 97.02%, an on-time delivery rate of 93.23%, and an average delivery time of 12.54 days.

The average customer review score was 4.09 out of 5.

### Recommendations

- Identify the causes of delayed deliveries.
- Monitor seller and logistics performance.
- Analyze the relationship between delivery delays and customer ratings.
- Improve estimated delivery accuracy.

## 9. Payment Method Analysis

Credit cards account for approximately 78.3% of total recorded payment value, followed by Boleto, vouchers and debit cards.

### Recommendations

- Maintain a reliable credit card payment experience.
- Support alternative payment methods.
- Investigate payment failures and checkout abandonment where additional data is available.

## 10. Data Validation

Seventeen business KPIs were cross-checked between MySQL and Power BI.

Dashboard slicers, visual interactions and report functionality were tested.

## 11. Limitations

- The dataset represents historical transactions rather than current business performance.
- Merchandise revenue excludes freight and includes delivered orders only.
- Payment totals cover recorded payments across order statuses and are not equivalent to merchandise revenue.
- Product cost information is unavailable; therefore, net profit cannot be calculated reliably.
- RFM charts represent a historical customer snapshot and are independent of the dashboard date and state slicers.
- Early low-volume months are excluded from the monthly revenue growth chart to improve readability.
- Business recommendations are hypotheses that require further testing.

## 12. Conclusion

The analysis identifies customer retention, geographical concentration, product performance and delivery efficiency as important areas for business improvement.

The integrated analytics solution demonstrates how raw e-commerce data can be transformed into structured reports, interactive dashboards and actionable business recommendations.