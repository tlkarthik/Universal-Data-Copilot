"""
Test Snowflake connection and diagnose issues.
"""
import os
import sys
from dotenv import load_dotenv
import snowflake.connector

# Load environment variables
load_dotenv()

def test_connection():
    """Test Snowflake connection step by step."""

    print("=" * 60)
    print("SNOWFLAKE CONNECTION TEST")
    print("=" * 60)

    # Check environment variables
    print("\n1. Checking environment variables...")
    account = os.getenv("SNOWFLAKE_ACCOUNT")
    user = os.getenv("SNOWFLAKE_USER")
    password = os.getenv("SNOWFLAKE_PASSWORD")
    warehouse = os.getenv("SNOWFLAKE_WAREHOUSE")
    role = os.getenv("SNOWFLAKE_ROLE")

    print(f"   Account: {account}")
    print(f"   User: {user}")
    print(f"   Password: {'*' * len(password) if password else 'NOT SET'}")
    print(f"   Warehouse: {warehouse}")
    print(f"   Role: {role}")

    if not all([account, user, password]):
        print("\n❌ ERROR: Missing required credentials!")
        return False

    print("   [OK] Credentials found")

    # Test connection
    print("\n2. Testing Snowflake connection...")
    try:
        conn = snowflake.connector.connect(
            account=account,
            user=user,
            password=password,
            role=role,
        )
        print("   [OK] Connected successfully!")

        # Check current user
        print("\n3. Checking current user and role...")
        cursor = conn.cursor()
        cursor.execute("SELECT CURRENT_USER(), CURRENT_ROLE(), CURRENT_VERSION()")
        result = cursor.fetchone()
        print(f"   User: {result[0]}")
        print(f"   Role: {result[1]}")
        print(f"   Snowflake Version: {result[2]}")

        # List databases
        print("\n4. Listing existing databases...")
        cursor.execute("SHOW DATABASES")
        databases = cursor.fetchall()
        if databases:
            print(f"   Found {len(databases)} database(s):")
            for db in databases:
                print(f"   - {db[1]}")  # db[1] is the database name
        else:
            print("   No databases found (this is normal for new accounts)")

        # Check if warehouse exists
        print("\n5. Checking warehouse...")
        try:
            cursor.execute(f"USE WAREHOUSE {warehouse}")
            print(f"   ✓ Warehouse '{warehouse}' is active")
        except Exception as e:
            print(f"   ⚠ Warehouse '{warehouse}' not found: {e}")
            print(f"   Creating warehouse...")
            cursor.execute(f"""
                CREATE WAREHOUSE IF NOT EXISTS {warehouse}
                WITH WAREHOUSE_SIZE = 'XSMALL'
                AUTO_SUSPEND = 300
                AUTO_RESUME = TRUE
            """)
            print(f"   ✓ Warehouse '{warehouse}' created")

        # Test database creation
        print("\n6. Testing database creation...")
        db_name = os.getenv("SNOWFLAKE_DATABASE", "PROCUREMENT_DB")
        try:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
            print(f"   ✓ Database '{db_name}' created/verified")

            cursor.execute(f"USE DATABASE {db_name}")
            print(f"   ✓ Using database '{db_name}'")

            # Create schema
            schema_name = os.getenv("SNOWFLAKE_SCHEMA", "PROCUREMENT")
            cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {schema_name}")
            print(f"   ✓ Schema '{schema_name}' created/verified")

            cursor.execute(f"USE SCHEMA {schema_name}")
            print(f"   ✓ Using schema '{schema_name}'")

            # List tables
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            if tables:
                print(f"\n   Existing tables in {db_name}.{schema_name}:")
                for table in tables:
                    print(f"   - {table[1]}")
            else:
                print(f"\n   No tables in {db_name}.{schema_name} (ready for data generation)")

        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False

        cursor.close()
        conn.close()

        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print(f"\nYou can now run:")
        print(f"  python scripts/generate_procurement_data.py --env dev")
        print("\n" + "=" * 60)

        return True

    except snowflake.connector.errors.DatabaseError as e:
        print(f"\n❌ Database Error: {e}")
        print("\nPossible issues:")
        print("  - Incorrect account identifier")
        print("  - Wrong username/password")
        print("  - Account locked or suspended")
        print("  - Network/firewall blocking connection")
        return False
    except Exception as e:
        print(f"\n❌ Connection Error: {e}")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
