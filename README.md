# Retail Sales Analytics

A reproducible retail analytics project using **Python, Pandas, NumPy, SQL and data visualization**. The project analyses 800 retail transaction lines across 2025 to understand revenue, profitability, customer purchasing behaviour, product performance and sales channels.

## Business questions

- How are revenue and profit changing month by month?
- Which categories, products and regions contribute most to sales?
- Which sales channel generates the strongest revenue and margin?
- How many customers make repeat purchases?
- Which customers are high value, loyal or at risk?
- How does customer activity change after the first purchase?

## Project snapshot

| KPI | Result |
|---|---:|
| Transaction rows analysed | 800 |
| Distinct orders | 411 |
| Unique customers | 199 |
| Total revenue | 1,216,532.50 |
| Total profit | 343,505.44 |
| Overall profit margin | 28.24% |
| Average order value | 2,959.93 |
| Repeat customers | 116 (58.29%) |
| Units sold | 1,379 |

*Values are calculated from the supplied dataset. Currency is not specified in the source file, so amounts are shown without a currency symbol.*

## Technology stack

- **Python:** pandas, NumPy, Matplotlib
- **SQL:** aggregations, CTEs, window functions and customer analysis
- **Power BI:** exported fact and dimension tables with a model guide
- **Data:** `retail_sales.csv` (800 rows, Jan–Dec 2025)

## Repository structure

```text
retail-sales-analytics/
├── data/                         # Optional location for source CSV
├── powerbi/
│   ├── data/                     # Generated Power BI tables
│   └── README.md                 # Model relationships and DAX ideas
├── reports/
│   ├── figures/                  # Analysis charts
│   ├── summary_metrics.json
│   ├── kpi_summary.csv
│   ├── monthly_performance.csv
│   ├── category_performance.csv
│   ├── regional_performance.csv
│   ├── channel_performance.csv
│   ├── product_performance.csv
│   ├── rfm_customer_segments.csv
│   └── cohort_retention.csv
├── src/
│   └── analyze.py
├── analysis_queries.sql
├── retail_sales.csv
├── requirements.txt
└── README.md
```

## Exploratory analysis

### Monthly revenue and profit

![Monthly revenue and profit](reports/figures/monthly_revenue_profit.svg)

### Category performance

![Revenue by category](reports/figures/category_revenue.svg)

Beauty & Personal Care is the leading category by revenue in this dataset, with 347,512.50 in sales and 101,903.94 in profit.

### Regional performance

![Revenue by region](reports/figures/regional_revenue.svg)

### Sales channel comparison

![Revenue by sales channel](reports/figures/channel_revenue.svg)

### Top products

![Top products by revenue](reports/figures/top_products_revenue.svg)

## Customer analytics

The RFM model scores customers using:
- **Recency:** days since their latest order.
- **Frequency:** number of distinct orders.
- **Monetary:** total sales value.

It groups customers into Champions, Loyal customers, Potential loyalists, At risk and Others.

![RFM customer segments](reports/figures/rfm_segments.svg)

Cohort analysis groups customers by their first purchase month and tracks their subsequent monthly activity.

![Cohort retention heatmap](reports/figures/cohort_retention_heatmap.svg)

## SQL analysis

`analysis_queries.sql` includes 10 queries covering executive KPIs, monthly trends, category ranking, regional and channel performance, product profitability, top customers, repeat purchase rate and RFM-style customer metrics.

## Run locally

1. Clone the repository.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Keep `retail_sales.csv` in the repository root (or place it inside `data/`).
4. Run:

   ```bash
   python src/analyze.py
   ```

The script validates the input columns, aggregates order-level measures correctly, and regenerates CSV reports, charts and Power BI-ready tables.

## Power BI

See [powerbi/README.md](powerbi/README.md) for the suggested star schema, relationships, DAX measures and report pages. The repository contains Power BI-ready CSV exports and a model guide; it does not currently include a finished `.pbix` file.

## Data notes and limitations

- The dataset contains 800 line-item rows, 411 distinct orders and 199 customers.
- Revenue, cost and profit are summed from the provided line items.
- Average order value uses total revenue divided by distinct orders, not average line-item sales.
- Region and sales channel are taken from the first line for each order in the order-level fact export; line-level analysis retains every original row.
- Currency and whether the data is synthetic are not specified in the supplied CSV. No currency symbol or claim about real-world representativeness is made.
