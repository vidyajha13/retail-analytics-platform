import os
import logging
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text, URL
from dotenv import load_dotenv
from validators import validate_dataframe

os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("logs/ingestion.log"), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

load_dotenv()

db_url = URL.create(
    drivername="postgresql",
    username=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", 5432)),
    database=os.getenv("DB_NAME", "retail_db"),
)

def load_all_csvs():
    engine = create_engine(db_url)
    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw;"))
        logger.info("Verified 'raw' schema in PostgreSQL.")

    raw_dir = Path("data/raw/archive") if Path("data/raw/archive").exists() else Path("data/raw")
    csv_files = list(raw_dir.glob("*.csv"))

    for file_path in csv_files:
        table_name = file_path.stem.lower()
        logger.info(f"Loading {file_path.name} -> raw.{table_name}")
        try:
            df = pd.read_csv(file_path)
            clean_df = validate_dataframe(df, table_name)
            clean_df.to_sql(name=table_name, con=engine, schema="raw", if_exists="replace", index=False, chunksize=10000)
            logger.info(f"Loaded {len(clean_df)} rows into raw.{table_name}")
        except Exception as e:
            logger.error(f"Failed {file_path.name}: {e}")

if __name__ == "__main__":
    load_all_csvs()