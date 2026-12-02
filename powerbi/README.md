# Power BI model guide

Run `python src/analyze.py` to generate the CSV tables in `powerbi/data/`.

## Recommended model

- `fact_orders[customer_id]` -> `dim_customers[customer_id]` (many-to-one).
- Create a date-only key from `fact_orders[order_date]` and relate it to `dim_date[date]`.
- `fact_order_lines` contains product/category/channel-level sales detail. Use it for product and channel analysis.
- Keep `fact_orders` at one row per order to avoid double-counting order-level KPIs.

## Suggested DAX measures

```dax
Total Revenue = SUM(fact_order_lines[sales])
Total Profit = SUM(fact_order_lines[profit])
Total Cost = SUM(fact_order_lines[cost])
Units Sold = SUM(fact_order_lines[quantity])
Orders = DISTINCTCOUNT(fact_orders[order_id])
Customers = DISTINCTCOUNT(fact_orders[customer_id])
Average Order Value = DIVIDE([Total Revenue], [Orders])
Profit Margin % = DIVIDE([Total Profit], [Total Revenue])
```

## Dashboard pages

1. **Executive Overview:** revenue, profit, margin, orders, customers and monthly trend.
2. **Product Performance:** category revenue, units, profit margin and top products.
3. **Regional Performance:** sales and profit by region.
4. **Channel Analysis:** online, marketplace and retail-store comparison.
5. **Customer Insights:** repeat purchase rate, RFM segment distribution and cohort retention.

The repository contains Power BI-ready tables and this build guide, not a completed binary `.pbix` report.
