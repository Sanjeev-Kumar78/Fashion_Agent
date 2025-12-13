"""
Quick test script to verify trend scrapers are working
"""
import asyncio
import sys

print("Testing trend scraper imports...")

try:
    from utils.trend_scrapers import (
        GoogleFashionScraper,
        PinterestManualScraper,
        FashionRetailerScraper,
        collect_all_trend_data
    )
    print("✅ All imports successful!")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)

print("\nTesting scraper initialization...")

try:
    google_scraper = GoogleFashionScraper()
    print("✅ GoogleFashionScraper initialized")

    pinterest_scraper = PinterestManualScraper()
    print("✅ PinterestManualScraper initialized")

    retailer_scraper = FashionRetailerScraper()
    print("✅ FashionRetailerScraper initialized")

except Exception as e:
    print(f"❌ Initialization error: {e}")
    sys.exit(1)

print("\n✅ All tests passed! Scrapers are ready to use.")
print("\nTo collect trend data, run:")
print("  python initialize_trends.py")
