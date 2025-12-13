"""
MongoDB Setup Verification Script
Checks all required resources and provides setup instructions
"""
import sys
from pymongo import MongoClient
from config import config
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def check_mongodb_connection():
    """Check if MongoDB is accessible"""
    try:
        client = MongoClient(config.MONGODB_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        logger.info("✓ MongoDB connection successful")
        return client
    except Exception as e:
        logger.error(f"✗ MongoDB connection failed: {str(e)}")
        logger.info("\nTroubleshooting:")
        logger.info("1. Check if MongoDB is running: mongod --version")
        logger.info("2. Verify connection string in .env: MONGODB_URI")
        logger.info("3. For Atlas: Check network access whitelist")
        return None


def check_collections(client):
    """Check if required collections exist"""
    logger.info("\n--- Checking Collections ---")
    db = client[config.MONGODB_DB_NAME]
    existing = db.list_collection_names()

    required = [
        config.COLLECTION_USER_CLOSET,
        config.COLLECTION_GLOBAL_TRENDS,
        config.COLLECTION_USERS
    ]

    all_exist = True
    for collection in required:
        if collection in existing:
            count = db[collection].count_documents({})
            logger.info(f"✓ {collection}: {count} documents")
        else:
            logger.warning(
                f"✗ {collection}: Not found (will be created on first use)")
            all_exist = False

    return all_exist


def check_indexes(client):
    """Check if required indexes exist"""
    logger.info("\n--- Checking Indexes ---")
    db = client[config.MONGODB_DB_NAME]

    # Check user_closet indexes
    closet = db[config.COLLECTION_USER_CLOSET]
    if config.COLLECTION_USER_CLOSET in db.list_collection_names():
        indexes = list(closet.list_indexes())
        logger.info(f"user_closet indexes: {len(indexes)}")
        for idx in indexes:
            logger.info(
                f"  - {idx['name']}: {list(idx.get('key', {}).keys())}")
    else:
        logger.warning("user_closet collection doesn't exist yet")

    # Check global_trends indexes
    trends = db[config.COLLECTION_GLOBAL_TRENDS]
    if config.COLLECTION_GLOBAL_TRENDS in db.list_collection_names():
        indexes = list(trends.list_indexes())
        logger.info(f"global_trends indexes: {len(indexes)}")
        for idx in indexes:
            logger.info(
                f"  - {idx['name']}: {list(idx.get('key', {}).keys())}")
    else:
        logger.warning("global_trends collection doesn't exist yet")


def check_gridfs(client):
    """Check GridFS setup"""
    logger.info("\n--- Checking GridFS ---")
    db = client[config.MONGODB_DB_NAME]
    existing = db.list_collection_names()

    gridfs_collections = ['fs.files', 'fs.chunks']
    has_gridfs = False

    for col in gridfs_collections:
        if col in existing:
            count = db[col].count_documents({})
            logger.info(f"✓ {col}: {count} documents")
            has_gridfs = True
        else:
            logger.info(f"  {col}: Will be created on first upload")

    if has_gridfs:
        # Show storage stats
        total_size = sum(doc.get('length', 0) for doc in db['fs.files'].find())
        logger.info(
            f"  Total GridFS storage: {total_size / (1024*1024):.2f} MB")


def check_vector_index(client):
    """Check for Atlas Search vector index (informational only)"""
    logger.info("\n--- Vector Search Index Status ---")
    logger.warning("⚠ Atlas Search indexes CANNOT be checked via pymongo")
    logger.info("To verify the vector index exists:")
    logger.info("1. Go to MongoDB Atlas Dashboard")
    logger.info("2. Navigate to your cluster → Search tab")
    logger.info(
        "3. Look for index named 'vector_index' on collection 'user_closet'")
    logger.info(
        "\nIf the vector index doesn't exist, semantic search will NOT work.")
    logger.info("See BACKEND_ROUTES_SUMMARY.md for setup instructions.")


def print_setup_instructions():
    """Print complete setup instructions"""
    logger.info("\n" + "="*60)
    logger.info("SETUP INSTRUCTIONS FOR ATLAS SEARCH VECTOR INDEX")
    logger.info("="*60)
    print(f"""
This index is REQUIRED for semantic search functionality to work.

Step-by-Step Setup:

1. Log in to MongoDB Atlas (https://cloud.mongodb.com)

2. Navigate to:
   Your Cluster → Search → Create Search Index

3. Choose "JSON Editor"

4. Select:
   - Database: {config.MONGODB_DB_NAME}
   - Collection: {config.COLLECTION_USER_CLOSET}

5. Paste this configuration:

{{
  "name": "vector_index",
  "type": "vectorSearch",
  "definition": {{
    "fields": [
      {{
        "type": "vector",
        "path": "embedding",
        "numDimensions": {config.VECTOR_DIMENSIONS},
        "similarity": "cosine"
      }}
    ]
  }}
}}

6. Click "Create Search Index"

7. Wait 1-2 minutes for index to build

8. Verify: Index status should show "Active"

Without this index, these features will NOT work:
- Semantic closet search (/api/closet/search)
- Alternative item recommendations
- Vector similarity comparisons
""")


def main():
    """Run all verification checks"""
    print("\n" + "="*60)
    print("MONGODB RESOURCE VERIFICATION")
    print("="*60 + "\n")

    # Step 1: Check connection
    client = check_mongodb_connection()
    if not client:
        logger.error("\n❌ Cannot proceed without MongoDB connection")
        sys.exit(1)

    # Step 2: Check collections
    collections_exist = check_collections(client)

    # Step 3: Check indexes
    check_indexes(client)

    # Step 4: Check GridFS
    check_gridfs(client)

    # Step 5: Vector index (informational)
    check_vector_index(client)

    # Step 6: Setup instructions
    print_setup_instructions()

    # Summary
    print("="*60)
    print("VERIFICATION COMPLETE")
    print("="*60)

    if collections_exist:
        logger.info("✓ All collections exist")
    else:
        logger.warning("⚠ Some collections missing (will be auto-created)")

    logger.info("\nNext Steps:")
    logger.info(
        "1. If using MongoDB Atlas, create the vector search index (see above)")
    logger.info("2. Start the backend: uv run uvicorn app:app --reload")
    logger.info("3. Test health endpoint: curl http://localhost:8000/health")
    logger.info("4. View API docs: http://localhost:8000/docs")

    client.close()


if __name__ == "__main__":
    main()
