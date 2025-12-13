"""
Initialize Trend Data
Run this script to collect initial fashion trend data from Google Search and Pinterest
"""
from services.trend_watcher import trend_watcher
from utils.trend_scrapers import collect_all_trend_data
import asyncio
import sys
import logging
from datetime import datetime

# Add parent directory to path
sys.path.append('.')


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def initialize_trend_data():
    """
    Collect and store initial trend data
    """
    print("\n" + "="*70)
    print("FASHION TREND DATA INITIALIZATION")
    print("="*70)
    print("\nThis script will:")
    print("1. Scrape Google Search for trending fashion keywords")
    print("2. Scrape Pinterest for trending fashion images")
    print("3. Scrape fashion retailer websites (Zara, H&M)")
    print("4. Analyze data using Google Gemini AI")
    print("5. Store results in MongoDB")
    print("\n" + "="*70 + "\n")

    try:
        # Step 1: Collect data from all sources
        print("\n📊 STEP 1: Collecting trend data from multiple sources...")
        print("-" * 70)

        trend_data = await collect_all_trend_data()

        print(f"\n✅ Data Collection Complete!")
        print(
            f"   - Google Keywords: {trend_data['sources']['google_keywords']}")
        print(
            f"   - Pinterest Images: {trend_data['sources']['pinterest_images']}")
        print(
            f"   - Retailer Trends: {trend_data['sources']['retailer_trends']}")
        print(f"   - Total Unique Keywords: {len(trend_data['keywords'])}")

        if trend_data['keywords']:
            print(f"\n📝 Sample Keywords:")
            for i, keyword in enumerate(trend_data['keywords'][:10], 1):
                print(f"   {i}. {keyword}")

        # Step 2: Run the trend watcher job
        print("\n\n🤖 STEP 2: Analyzing trends with Google Gemini AI...")
        print("-" * 70)

        result = await trend_watcher.run_trend_watcher_job()

        if result['status'] == 'success':
            print(f"\n✅ Trend Analysis Complete!")
            print(f"   - Trend ID: {result['trend_id']}")
            print(f"   - Trend Variables: {result['variables_count']}")
            print(f"   - Keywords Analyzed: {result['keywords_count']}")
            print(f"   - Timestamp: {result['timestamp']}")
        else:
            print(f"\n❌ Trend Analysis Failed!")
            print(f"   - Error: {result.get('error', 'Unknown error')}")

        # Step 3: Display current trends
        print("\n\n📈 STEP 3: Retrieving stored trends...")
        print("-" * 70)

        current_trends = await trend_watcher.get_current_trends()

        if current_trends:
            print(f"\n✅ Current Trends Retrieved!")
            print(f"   - Week: {current_trends.get('week_identifier', 'N/A')}")
            print(f"   - Created: {current_trends.get('created_at', 'N/A')}")
            print(
                f"   - Sources: {', '.join(current_trends.get('sources', []))}")

            trend_vars = current_trends.get('trend_variables', [])
            if trend_vars:
                print(f"\n📊 Trend Variables ({len(trend_vars)}):")
                for i, tv in enumerate(trend_vars[:10], 1):
                    print(
                        f"   {i}. {tv.get('value', 'N/A')} ({tv.get('variable_type', 'N/A')}) - {tv.get('confidence', 0):.2f}")

            summary = current_trends.get('overall_summary', '')
            if summary:
                print(f"\n📝 Summary:")
                print(f"   {summary[:200]}...")
        else:
            print("\n⚠️  No trends found in database")

        # Success summary
        print("\n\n" + "="*70)
        print("✅ INITIALIZATION COMPLETE!")
        print("="*70)
        print("\nYour fashion trend database has been initialized with:")
        print(f"- {len(trend_data['keywords'])} trending keywords")
        print(f"- {len(trend_data['images'])} fashion images")
        print(f"- AI-generated trend analysis")
        print(f"- Vector embeddings for similarity search")
        print("\nYou can now:")
        print("1. Start the backend: uv run uvicorn app:app --reload")
        print("2. View trends: GET http://localhost:8000/api/trends/current")
        print("3. Update trend scores: POST http://localhost:8000/api/trends/score/update")
        print("4. Get trending items: GET http://localhost:8000/api/closet/trending?user_id=<user_id>")
        print("\n" + "="*70 + "\n")

        return True

    except Exception as e:
        print(f"\n\n❌ ERROR: {str(e)}")
        logger.error(f"Initialization failed: {str(e)}", exc_info=True)
        print("\nTroubleshooting:")
        print("1. Make sure MongoDB is running")
        print("2. Check your .env file has GOOGLE_API_KEY set")
        print("3. Verify internet connection for web scraping")
        print("4. Check logs above for specific errors")
        return False


async def test_scrapers_only():
    """
    Test scrapers without storing data (for debugging)
    """
    print("\n" + "="*70)
    print("TESTING TREND SCRAPERS (No Database Storage)")
    print("="*70 + "\n")

    try:
        trend_data = await collect_all_trend_data()

        print("\n📊 Scraping Results:")
        print(
            f"   - Google Keywords: {trend_data['sources']['google_keywords']}")
        print(
            f"   - Pinterest Images: {trend_data['sources']['pinterest_images']}")
        print(
            f"   - Retailer Trends: {trend_data['sources']['retailer_trends']}")

        if trend_data['keywords']:
            print(f"\n📝 Keywords Found ({len(trend_data['keywords'])}):")
            for keyword in trend_data['keywords'][:15]:
                print(f"   - {keyword}")

        print(f"\n📷 Images Downloaded: {len(trend_data['images'])} images")

        print("\n✅ Scraping test complete!")

    except Exception as e:
        print(f"\n❌ Scraping test failed: {str(e)}")
        logger.error(f"Test failed: {str(e)}", exc_info=True)


def print_usage():
    """Print usage information"""
    print("\nUsage:")
    print("  python initialize_trends.py           - Initialize trend data (full process)")
    print("  python initialize_trends.py --test    - Test scrapers only (no database)")
    print("  python initialize_trends.py --help    - Show this help message")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--test":
            asyncio.run(test_scrapers_only())
        elif sys.argv[1] == "--help":
            print_usage()
        else:
            print(f"Unknown option: {sys.argv[1]}")
            print_usage()
    else:
        success = asyncio.run(initialize_trend_data())
        sys.exit(0 if success else 1)
