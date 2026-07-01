"""
Help find correct Snowflake account identifier by testing different formats.
"""
import snowflake.connector
from dotenv import load_dotenv
import os

load_dotenv()

def test_account_format(account_id):
    """Test a specific account identifier format."""
    try:
        print(f"\nTrying: {account_id}")
        conn = snowflake.connector.connect(
            account=account_id,
            user=os.getenv("SNOWFLAKE_USER"),
            password=os.getenv("SNOWFLAKE_PASSWORD"),
            login_timeout=10
        )
        print(f"  [SUCCESS] Connected with: {account_id}")
        conn.close()
        return True
    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg:
            print(f"  [404] Account not found")
        elif "Incorrect username or password" in error_msg:
            print(f"  [AUTH] Account exists but credentials wrong")
        else:
            print(f"  [ERROR] {error_msg[:100]}")
        return False

def main():
    print("=" * 60)
    print("SNOWFLAKE ACCOUNT IDENTIFIER FINDER")
    print("=" * 60)

    username = os.getenv("SNOWFLAKE_USER")
    print(f"\nUsername: {username}")

    # Test different formats
    base_account = "TLKARTHIK89"

    print("\n" + "=" * 60)
    print("Testing different account formats...")
    print("=" * 60)

    # Possible formats to try
    formats_to_try = [
        # Just username (sometimes Snowflake uses this)
        base_account,
        base_account.lower(),

        # With different AWS regions
        f"{base_account}.us-east-1.aws",
        f"{base_account}.us-west-2.aws",
        f"{base_account}.ap-south-1.aws",
        f"{base_account}.ap-southeast-1.aws",
        f"{base_account}.ap-southeast-2.aws",
        f"{base_account}.ap-southeast-3.aws",

        # Lowercase versions
        f"{base_account.lower()}.us-east-1.aws",
        f"{base_account.lower()}.ap-south-1.aws",
        f"{base_account.lower()}.ap-southeast-1.aws",
        f"{base_account.lower()}.ap-southeast-2.aws",
    ]

    for account_format in formats_to_try:
        if test_account_format(account_format):
            print("\n" + "=" * 60)
            print(f"FOUND IT! Your account identifier is:")
            print(f"  {account_format}")
            print("=" * 60)
            return account_format

    print("\n" + "=" * 60)
    print("Could not find a working account identifier.")
    print("\nPlease:")
    print("1. Login to https://app.snowflake.com/")
    print("2. Copy the URL from your browser")
    print("3. Share that URL here")
    print("=" * 60)

    return None

if __name__ == "__main__":
    main()
