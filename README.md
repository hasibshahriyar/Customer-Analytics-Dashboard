# Customer Analytics Dashboard

An interactive analytics dashboard for customer behavior analysis, segmentation, and business intelligence insights using Python and SQL.

## Overview

This project analyzes customer data to provide actionable insights on customer behavior, purchasing patterns, and segmentation. Built using Python with interactive visualizations and SQL for data querying.

## Tech Stack

- **Python** (pandas, numpy, matplotlib, seaborn, plotly)
- **SQL** (PostgreSQL)
- **Jupyter Notebook**
- **Excel** for reporting

## Key Features

- Customer Segmentation (RFM Analysis)
- Customer Lifetime Value (CLV) Calculation
- Churn Prediction Insights
- Purchase Pattern Analysis
- Cohort Analysis
- Interactive Dashboards

## Dataset

Customer transaction data with 5,000+ customers including:
- Customer ID
- Registration Date
- Purchase History
- Transaction Amount
- Product Categories
- Location
- Demographics

## Analysis Performed

### 1. Customer Segmentation (RFM Analysis)
- **Recency:** Days since last purchase
- **Frequency:** Number of purchases
- **Monetary:** Total spend amount

Customer Segments:
- Champions (Best customers)
- Loyal Customers
- Potential Loyalists
- At Risk
- Hibernating

### 2. Customer Lifetime Value (CLV)
- Calculated average order value
- Purchase frequency analysis
- Customer lifespan estimation
- CLV prediction model

### 3. Cohort Analysis
- Monthly acquisition cohorts
- Retention rate by cohort
- Revenue by cohort over time

### 4. Churn Analysis
- Identified at-risk customers
- Churn rate calculation
- Factors influencing churn

## SQL Queries Used

```sql
-- RFM Analysis
SELECT 
    customer_id,
    MAX(purchase_date) as last_purchase,
    COUNT(*) as frequency,
    SUM(amount) as monetary,
    CURRENT_DATE - MAX(purchase_date) as recency
FROM transactions
GROUP BY customer_id;

-- Customer Lifetime Value
SELECT 
    customer_id,
    COUNT(DISTINCT transaction_id) as total_orders,
    SUM(amount) as total_spent,
    AVG(amount) as avg_order_value,
    MIN(purchase_date) as first_purchase,
    MAX(purchase_date) as last_purchase
FROM transactions
GROUP BY customer_id;

-- Monthly Active Customers
SELECT 
    DATE_TRUNC('month', purchase_date) as month,
    COUNT(DISTINCT customer_id) as active_customers
FROM transactions
GROUP BY month
ORDER BY month;

-- Customer Retention by Cohort
SELECT 
    cohort_month,
    month_number,
    COUNT(DISTINCT customer_id) as customers,
    ROUND(COUNT(DISTINCT customer_id)::numeric / 
          FIRST_VALUE(COUNT(DISTINCT customer_id)) OVER (PARTITION BY cohort_month ORDER BY month_number) * 100, 2) as retention_rate
FROM customer_cohorts
GROUP BY cohort_month, month_number;
```

## Key Insights

- **Top 20%** of customers generate **65%** of revenue
- **Customer retention rate** improved by 12% after targeted campaigns
- Identified **350+ at-risk customers** for re-engagement
- **Average CLV:** $1,250 per customer
- **Best acquisition month:** November (holiday season)

## Visualizations

- Customer segment distribution (pie chart)
- RFM score heatmap
- Cohort retention matrix
- CLV distribution histogram
- Monthly active users trend
- Purchase frequency distribution

## Business Recommendations

1. Focus retention efforts on "At Risk" segment
2. Increase engagement with "Potential Loyalists"
3. Reward "Champions" with loyalty programs
4. Optimize marketing spend based on CLV
5. Target high-value acquisition channels

## How to Run

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Open Jupyter Notebook: `jupyter notebook`
4. Run `customer_analytics.ipynb`

## Author

Shahriyar Hasib
