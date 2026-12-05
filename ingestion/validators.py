import pandas as pd
import logging

logger = logging.getLogger(__name__)

PRIMARY_KEYS = {
    "olist_orders_dataset": ["order_id"],
    "olist_customers_dataset": ["customer_id"],
    "olist_order_items_dataset": ["order_id", "order_item_id"],
    "olist_products_dataset": ["product_id"],
    "olist_sellers_dataset": ["seller_id"],
    "product_category_name_translation": ["product_category_name"],
}

def validate_dataframe(df: pd.DataFrame, table_name: str) -> pd.DataFrame:
    if df.empty:
        raise ValueError(f"[{table_name}] CSV file is empty!")

    df.columns = [c.strip().lower() for c in df.columns]

    initial_rows = len(df)
    df = df.drop_duplicates()
    if initial_rows - len(df) > 0:
        logger.warning(f"[{table_name}] Dropped {initial_rows - len(df)} duplicate rows.")

    if table_name in PRIMARY_KEYS:
        pk_cols = PRIMARY_KEYS[table_name]
        if df[pk_cols].isnull().any(axis=1).sum() > 0:
            raise ValueError(f"[{table_name}] NULL primary keys found in {pk_cols}!")
        df = df.drop_duplicates(subset=pk_cols, keep="first")

    logger.info(f"[{table_name}] Validation passed. Clean rows: {len(df)}")
    return df