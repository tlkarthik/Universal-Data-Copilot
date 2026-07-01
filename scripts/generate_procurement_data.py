"""
Generate realistic procurement sample data and load into Snowflake.

Usage:
    python scripts/generate_procurement_data.py --env dev
    python scripts/generate_procurement_data.py --env qa
"""
import argparse
import logging
from datetime import datetime, timedelta
import random
from typing import List, Dict
import pandas as pd
from faker import Faker
import snowflake.connector
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

fake = Faker()

# Constants from PRD
COUNTRIES = ["USA", "India", "UK", "Germany", "Canada", "Japan", "Australia", "Singapore", "Brazil", "Mexico"]
REGIONS = {"USA": "NAMER", "Canada": "NAMER", "Mexico": "LATAM", "Brazil": "LATAM",
           "UK": "EMEA", "Germany": "EMEA", "India": "APAC", "Japan": "APAC",
           "Singapore": "APAC", "Australia": "APAC"}
CATEGORIES = ["Hardware", "Electronics", "Office Supplies", "Software", "Services",
              "Logistics", "Manufacturing", "Packaging"]
PO_STATUSES = ["OPEN", "APPROVED", "REJECTED", "CANCELLED", "CLOSED", "PARTIALLY_RECEIVED"]
INVOICE_STATUSES = ["NEW", "APPROVED", "PAID", "OVERDUE", "DISPUTED"]
PAYMENT_TERMS = ["NET15", "NET30", "NET45", "NET60"]
CURRENCIES = ["USD", "EUR", "GBP", "INR", "JPY"]

# Dataset sizes
SIZES = {
    "dev": {
        "suppliers": 10_000,
        "items": 100_000,
        "employees": 5_000,
        "po_headers": 100_000,
        "po_lines_per_po": 10,  # avg
        "invoices": 50_000,
        "payments": 50_000,
        "contracts": 20_000,
    },
    "qa": {
        "suppliers": 100_000,
        "items": 1_000_000,
        "employees": 50_000,
        "po_headers": 5_000_000,
        "po_lines_per_po": 5,
        "invoices": 10_000_000,
        "payments": 10_000_000,
        "contracts": 200_000,
    }
}


def generate_suppliers(count: int) -> pd.DataFrame:
    """Generate supplier master data."""
    logger.info(f"Generating {count:,} suppliers...")

    data = []
    for i in range(1, count + 1):
        country = random.choice(COUNTRIES)
        data.append({
            "supplier_id": f"SUP{i:06d}",
            "supplier_name": fake.company(),
            "supplier_type": random.choice(["Preferred", "Standard", "Restricted"]),
            "country": country,
            "region": REGIONS[country],
            "city": fake.city(),
            "category": random.choice(CATEGORIES),
            "risk_score": round(random.uniform(0, 100), 2),
            "esg_score": round(random.uniform(0, 100), 2),
            "payment_terms": random.choice(PAYMENT_TERMS),
            "currency": random.choice(CURRENCIES),
            "status": "ACTIVE" if random.random() > 0.1 else "INACTIVE",
            "created_date": fake.date_between(start_date="-5y", end_date="today"),
        })

    return pd.DataFrame(data)


def generate_employees(count: int) -> pd.DataFrame:
    """Generate employee master data."""
    logger.info(f"Generating {count:,} employees...")

    data = []
    for i in range(1, count + 1):
        # For the first employee, use empty string instead of None
        manager = f"EMP{random.randint(1, max(1, i-1)):05d}" if i > 1 else ""

        data.append({
            "employee_id": f"EMP{i:05d}",
            "employee_name": fake.name(),
            "department": random.choice(["Procurement", "Finance", "Operations", "IT", "HR"]),
            "cost_center": f"CC{random.randint(1000, 9999)}",
            "manager_id": manager,
            "region": random.choice(list(set(REGIONS.values()))),
            "designation": random.choice(["Buyer", "Senior Buyer", "Procurement Manager", "Director"]),
            "status": "ACTIVE",
        })

    df = pd.DataFrame(data)
    # Replace empty strings with None for proper NULL handling in SQL
    df['manager_id'] = df['manager_id'].replace('', None)
    return df


def generate_items(count: int) -> pd.DataFrame:
    """Generate item master data."""
    logger.info(f"Generating {count:,} items...")

    data = []
    for i in range(1, count + 1):
        category = random.choice(CATEGORIES)
        data.append({
            "item_id": f"ITEM{i:07d}",
            "item_name": f"{fake.word().capitalize()} {fake.word().capitalize()}",
            "category": category,
            "subcategory": f"{category} - {fake.word().capitalize()}",
            "unit_price": round(random.uniform(10, 10000), 2),
            "manufacturer": fake.company(),
            "brand": fake.company(),
            "country_of_origin": random.choice(COUNTRIES),
            "status": "ACTIVE",
        })

    return pd.DataFrame(data)


def create_snowflake_tables(conn):
    """Create Snowflake schema and tables."""
    cursor = conn.cursor()

    # Create database and schema
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {os.getenv('SNOWFLAKE_DATABASE')}")
    cursor.execute(f"USE DATABASE {os.getenv('SNOWFLAKE_DATABASE')}")
    cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {os.getenv('SNOWFLAKE_SCHEMA')}")
    cursor.execute(f"USE SCHEMA {os.getenv('SNOWFLAKE_SCHEMA')}")

    # Drop existing tables
    tables = ["payment_fact", "invoice_line", "invoice_header", "goods_receipt",
              "po_line", "po_header", "contract_master", "item_master",
              "employee_master", "supplier_master"]

    for table in tables:
        cursor.execute(f"DROP TABLE IF EXISTS {table}")

    # Create tables based on PRD schema
    cursor.execute("""
        CREATE TABLE supplier_master (
            supplier_id VARCHAR(50) PRIMARY KEY,
            supplier_name VARCHAR(500),
            supplier_type VARCHAR(50),
            country VARCHAR(100),
            region VARCHAR(50),
            city VARCHAR(200),
            category VARCHAR(100),
            risk_score FLOAT,
            esg_score FLOAT,
            payment_terms VARCHAR(20),
            currency VARCHAR(10),
            status VARCHAR(20),
            created_date DATE
        )
    """)

    cursor.execute("""
        CREATE TABLE employee_master (
            employee_id VARCHAR(50) PRIMARY KEY,
            employee_name VARCHAR(500),
            department VARCHAR(100),
            cost_center VARCHAR(50),
            manager_id VARCHAR(50),
            region VARCHAR(50),
            designation VARCHAR(100),
            status VARCHAR(20)
        )
    """)

    cursor.execute("""
        CREATE TABLE item_master (
            item_id VARCHAR(50) PRIMARY KEY,
            item_name VARCHAR(500),
            category VARCHAR(100),
            subcategory VARCHAR(200),
            unit_price FLOAT,
            manufacturer VARCHAR(300),
            brand VARCHAR(200),
            country_of_origin VARCHAR(100),
            status VARCHAR(20)
        )
    """)

    logger.info("✓ Snowflake tables created")
    cursor.close()


def load_to_snowflake(df: pd.DataFrame, table_name: str, conn):
    """Load dataframe to Snowflake table using write_pandas."""
    logger.info(f"Loading {len(df):,} rows into {table_name}...")

    from snowflake.connector.pandas_tools import write_pandas

    cursor = conn.cursor()
    cursor.execute(f"USE DATABASE {os.getenv('SNOWFLAKE_DATABASE')}")
    cursor.execute(f"USE SCHEMA {os.getenv('SNOWFLAKE_SCHEMA')}")
    cursor.close()

    # Use Snowflake's write_pandas which handles NaN/None properly
    success, nchunks, nrows, _ = write_pandas(
        conn=conn,
        df=df,
        table_name=table_name.upper(),
        overwrite=False,  # Append data
        quote_identifiers=False
    )

    if success:
        logger.info(f"✓ Loaded {nrows} rows into {table_name}")
    else:
        logger.error(f"✗ Failed to load data into {table_name}")


def main():
    parser = argparse.ArgumentParser(description="Generate procurement sample data")
    parser.add_argument("--env", choices=["dev", "qa"], default="dev",
                       help="Environment: dev or qa")
    args = parser.parse_args()

    config = SIZES[args.env]
    logger.info(f"Generating {args.env.upper()} dataset...")

    # Connect to Snowflake
    logger.info("Connecting to Snowflake...")
    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        role=os.getenv("SNOWFLAKE_ROLE"),
    )
    logger.info("✓ Connected to Snowflake")

    # Create tables
    create_snowflake_tables(conn)

    # Generate and load master data
    suppliers_df = generate_suppliers(config["suppliers"])
    load_to_snowflake(suppliers_df, "supplier_master", conn)

    employees_df = generate_employees(config["employees"])
    load_to_snowflake(employees_df, "employee_master", conn)

    items_df = generate_items(config["items"])
    load_to_snowflake(items_df, "item_master", conn)

    logger.info("✅ Data generation complete!")
    logger.info(f"  Suppliers: {len(suppliers_df):,}")
    logger.info(f"  Employees: {len(employees_df):,}")
    logger.info(f"  Items: {len(items_df):,}")

    conn.close()


if __name__ == "__main__":
    main()
