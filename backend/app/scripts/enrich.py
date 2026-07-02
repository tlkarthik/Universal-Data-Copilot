"""
Schema Enrichment Script
Run this to enrich all tables in Snowflake with statistics and AI-generated descriptions.
"""

import asyncio
import sys
import json
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.services.enrichment import enrichment_service
from app.core.config import settings

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def main():
    """Run complete schema enrichment."""

    print("=" * 70)
    print("[ENRICHMENT] METADATA ENRICHMENT - Universal Data Copilot")
    print("=" * 70)
    print()
    print("This will:")
    print("  1. Fetch all tables from Snowflake INFORMATION_SCHEMA")
    print("  2. Auto-enrich columns (samples, cardinality, null %)")
    print("  3. AI-enrich with GPT-4o (descriptions, synonyms)")
    print("  4. Save enriched metadata to JSON file")
    print()
    print(f"Database: {settings.snowflake_database}")
    print(f"Schema: {settings.snowflake_schema}")
    print()
    print("Estimated time: 5-10 minutes (depending on table count)")
    print("Estimated cost: ~$0.20-0.30 (GPT-4o API calls)")
    print()

    response = input("Proceed? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("[FAIL] Cancelled")
        sys.exit(0)

    print()
    print("[START] Starting enrichment...")
    print()

    try:
        # Run enrichment
        result = await enrichment_service.enrich_full_schema(mode="full")

        print()
        print("=" * 70)
        print("[OK] ENRICHMENT COMPLETE")
        print("=" * 70)
        print(f"   Tables enriched: {result['tables_enriched']}")
        print(f"   Columns enriched: {result['columns_enriched']}")
        print(f"   Relationships: {result['relationships_found']}")
        print(f"   Cost: ${result['cost_usd']:.2f}")
        print(f"   Duration: {result['duration_seconds']//60}m {result['duration_seconds']%60}s")
        print()

        # Save to file
        output_file = Path(__file__).parent.parent.parent / "enriched_metadata.json"
        with open(output_file, 'w') as f:
            json.dump(result['enriched_metadata'], f, indent=2, default=str)

        print(f"[SAVED] Enriched metadata saved to: {output_file}")
        print()
        print("[NEXT] Next steps:")
        print("   1. Review enriched_metadata.json")
        print("   2. Test with dynamic schema agent")
        print("   3. Run accuracy comparison test")
        print()

    except Exception as e:
        logger.error(f"Enrichment failed: {e}", exc_info=True)
        print()
        print(f"[FAIL] Enrichment failed: {e}")
        print()
        print("Check logs for details.")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
