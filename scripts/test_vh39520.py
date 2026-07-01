"""Test the vh39520 account identifier."""
import snowflake.connector
import os
from dotenv import load_dotenv

load_dotenv()

print("Testing Snowflake connection with vh39520...")
print("=" * 60)

accounts_to_test = [
    "vh39520.ap-southeast-7.aws",
    "vh39520",
]

for account in accounts_to_test:
    print(f"\nTrying: {account}")
    try:
        conn = snowflake.connector.connect(
            account=account,
            user=os.getenv("SNOWFLAKE_USER"),
            password=os.getenv("SNOWFLAKE_PASSWORD"),
            login_timeout=20
        )

        cursor = conn.cursor()
        cursor.execute("SELECT CURRENT_USER(), CURRENT_ACCOUNT(), CURRENT_VERSION()")
        result = cursor.fetchone()

        print(f"  [SUCCESS] Connected!")
        print(f"  User: {result[0]}")
        print(f"  Account: {result[1]}")
        print(f"  Version: {result[2]}")

        # Test warehouse
        print(f"\n  Testing warehouse access...")
        try:
            cursor.execute("USE WAREHOUSE COMPUTE_WH")
            print(f"  [OK] Warehouse COMPUTE_WH is active")
        except Exception as we:
            print(f"  [WARN] Warehouse issue: {we}")
            print(f"  [INFO] Creating warehouse...")
            cursor.execute("""
                CREATE WAREHOUSE IF NOT EXISTS COMPUTE_WH
                WITH WAREHOUSE_SIZE = 'XSMALL'
                AUTO_SUSPEND = 300
                AUTO_RESUME = TRUE
            """)
            cursor.execute("USE WAREHOUSE COMPUTE_WH")
            print(f"  [OK] Warehouse created and activated")

        # List databases
        print(f"\n  Listing databases...")
        cursor.execute("SHOW DATABASES")
        dbs = cursor.fetchall()
        print(f"  Found {len(dbs)} databases")
        for db in dbs:
            print(f"    - {db[1]}")

        cursor.close()
        conn.close()

        print("\n" + "=" * 60)
        print(f"SUCCESS! Use this account identifier: {account}")
        print("=" * 60)
        break

    except Exception as e:
        print(f"  [ERROR] {str(e)[:200]}")

print("\nNow you can run:")
print("  python scripts/generate_procurement_data.py --env dev")
