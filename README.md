# Olist Retail Sales & Customer Insights

![Olist Executive Sales & Operations Dashboard](images/dashboard_v2_page1_executive.png)

End-to-end retail data cleaning, Star Schema modeling, and executive dashboard project built on the **Brazilian E-Commerce Public Dataset by Olist** (Kaggle). The project focuses on order-level GMV performance, fulfillment SLA reliability, category revenue drivers, and geographic concentration.

---

## Project Overview
- **Goal:** Transform 9 raw relational CSV tables into a clean, analytics-ready dataset and build an executive BI dashboard to uncover actionable sales and operations insights.
- **Analysis Window (Dashboard):** January 2017 – August 2018 (full consecutive months for accurate trend analysis).
- **Cleaned Master File:** `data/olist_retail_cleaned_master.csv` (**112,650** order-item rows × **26** columns, ~36.2 MB).
- **Full Dataset Range:** September 2016 – October 2018 (**99,441** unique orders | **96,096** unique customers).

---

## Key Metrics & Insights (Jan 2017 – Aug 2018)
| Metric | Value | Note |
| :--- | :--- | :--- |
| **Total GMV (BRL)** | **R$ 15.79M** | Order-level items price + freight |
| **Total Orders** | **99,091** | 96,478 delivered overall |
| **Average Order Value (AOV)** | **R$ 159** | Items + shipping per order |
| **Average Review Score** | **4.09 / 5** | Based on latest review per order |
| **Late Delivery Rate** | **8.1%** | Delivered after estimated date |

### Key Findings
- **Fulfillment SLA Directly Impacts Satisfaction:** On-time deliveries average **4.29 / 5** (87,910 orders), whereas late deliveries drop sharply to **2.57 / 5** (7,658 orders) — a **~1.72-point** penalty.
- **Sales Seasonality:** Monthly GMV shows steady growth across 2017 with a pronounced peak in **November 2017** (Black Friday surge), followed by stable R$ 1.0M–1.2M monthly performance in 2018.
- **Top Revenue Categories:** *Health & Beauty*, *Watches & Gifts*, *Bed Bath & Table*, *Sports & Leisure*, and *Computers & Accessories* lead total item sales.
- **Geographic Concentration:** **São Paulo (SP)** alone accounts for over **42%** of total orders (~41.6K), followed by **RJ** (12.8K) and **MG** (11.6K).
- **Payment Preferences:** **Credit Card** dominates checkout share (**78.3%**), followed by **Boleto** (**17.9%**).

---

## Data Cleaning & Engineering Summary
1. **Deduplication & Standardization:** Removed duplicate keys across orders, items, products, customers, and sellers; standardized city/state formatting.
2. **Category Translation:** Merged `product_category_name_translation.csv` to create clean English category labels (`category_english`), imputing missing categories as `Unknown`.
3. **Feature Engineering:** Created `total_item_value`, `purchase_date`, `purchase_year_month`, `delivery_days`, `delivery_delay_days`, and `is_late_delivery` SLA flags.
4. **Preventing Double-Counting:** Aggregated order-level payment summaries (`payment_total`, `payment_installments`, `payment_type`) and retained only the latest review per `order_id`.

---

## Repository Structure
```text
olist-retail-sales-customer-insights/
├── data/
│   └── olist_retail_cleaned_master.csv
├── images/
│   └── dashboard_v2_page1_executive.png
└── README.md
