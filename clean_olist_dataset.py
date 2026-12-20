import argparse
from pathlib import Path
import numpy as np
import pandas as pd


def build_master_dataset(raw_dir: Path, output_path: Path, sample_size: int | None = None) -> None:
    orders = pd.read_csv(raw_dir / "olist_orders_dataset.csv")
    items = pd.read_csv(raw_dir / "olist_order_items_dataset.csv")
    payments = pd.read_csv(raw_dir / "olist_order_payments_dataset.csv")
    customers = pd.read_csv(raw_dir / "olist_customers_dataset.csv")
    products = pd.read_csv(raw_dir / "olist_products_dataset.csv")
    sellers = pd.read_csv(raw_dir / "olist_sellers_dataset.csv")
    reviews = pd.read_csv(raw_dir / "olist_order_reviews_dataset.csv")
    trans = pd.read_csv(raw_dir / "product_category_name_translation.csv")

    # Clean dimensions
    customers_c = customers.drop_duplicates(subset=["customer_id"]).copy()
    customers_c["customer_city"] = customers_c["customer_city"].str.strip().str.title()
    customers_c["customer_state"] = customers_c["customer_state"].str.strip().str.upper()

    sellers_c = sellers.drop_duplicates(subset=["seller_id"]).copy()
    sellers_c["seller_city"] = sellers_c["seller_city"].str.strip().str.title()
    sellers_c["seller_state"] = sellers_c["seller_state"].str.strip().str.upper()

    products_c = products.drop_duplicates(subset=["product_id"]).merge(
        trans, on="product_category_name", how="left"
    )
    products_c["category_english"] = (
        products_c["product_category_name_english"]
        .fillna(products_c["product_category_name"])
        .fillna("Unknown")
        .str.replace("_", " ")
        .str.title()
    )

    # Clean orders & engineer SLA columns
    orders_c = orders.drop_duplicates(subset=["order_id"]).copy()
    date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in date_cols:
        orders_c[col] = pd.to_datetime(orders_c[col], errors="coerce")

    orders_c["purchase_date"] = orders_c["order_purchase_timestamp"].dt.date
    orders_c["purchase_year_month"] = orders_c["order_purchase_timestamp"].dt.strftime("%Y-%m")
    orders_c["delivery_days"] = (
        (orders_c["order_delivered_customer_date"] - orders_c["order_purchase_timestamp"]).dt.total_seconds()
        / 86400.0
    ).round(2)
    orders_c["delivery_delay_days"] = (
        (orders_c["order_delivered_customer_date"] - orders_c["order_estimated_delivery_date"]).dt.total_seconds()
        / 86400.0
    ).round(2)
    orders_c["is_late_delivery"] = np.where(
        orders_c["order_delivered_customer_date"].notna() & orders_c["order_estimated_delivery_date"].notna(),
        (orders_c["order_delivered_customer_date"] > orders_c["order_estimated_delivery_date"]).astype(int),
        np.nan,
    )

    # Aggregate payments at order level to prevent item-level duplication
    pay_agg = payments.groupby("order_id", as_index=False).agg(
        payment_total=("payment_value", "sum"),
        payment_installments=("payment_installments", "max"),
        payment_type=("payment_type", lambda s: s.mode().iloc[0] if len(s.mode()) else "unknown"),
    )

    # Keep latest review per order
    rev_c = reviews.copy()
    rev_c["review_creation_date"] = pd.to_datetime(rev_c["review_creation_date"], errors="coerce")
    rev_c = (
        rev_c.sort_values("review_creation_date")
        .drop_duplicates(subset=["order_id"], keep="last")[["order_id", "review_score"]]
    )

    items_c = items.drop_duplicates(subset=["order_id", "order_item_id"]).copy()
    items_c["total_item_value"] = (items_c["price"] + items_c["freight_value"]).round(2)

    master = (
        items_c.merge(
            orders_c[
                [
                    "order_id",
                    "customer_id",
                    "order_status",
                    "order_purchase_timestamp",
                    "purchase_date",
                    "purchase_year_month",
                    "delivery_days",
                    "delivery_delay_days",
                    "is_late_delivery",
                ]
            ],
            on="order_id",
            how="left",
        )
        .merge(
            customers_c[["customer_id", "customer_unique_id", "customer_city", "customer_state"]],
            on="customer_id",
            how="left",
        )
        .merge(products_c[["product_id", "category_english"]], on="product_id", how="left")
        .merge(sellers_c[["seller_id", "seller_city", "seller_state"]], on="seller_id", how="left")
        .merge(pay_agg, on="order_id", how="left")
        .merge(rev_c, on="order_id", how="left")
    )
    master["category_english"] = master["category_english"].fillna("Unknown")

    if sample_size is not None and sample_size < len(master):
        master = master.sample(n=sample_size, random_state=42)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    master.to_csv(output_path, index=False)
    print(f"Saved {output_path} ({len(master):,} rows x {master.shape[1]} cols)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clean and merge Olist datasets.")
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--output", type=Path, default=Path("data/olist_retail_cleaned_master.csv"))
    parser.add_argument("--sample", type=int, default=None)
    args = parser.parse_args()
    build_master_dataset(args.raw_dir, args.output, args.sample)
