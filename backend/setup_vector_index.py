"""
Setup script for MongoDB Atlas Vector Search Index

This script provides instructions and helper code for setting up
the vector search index required for semantic search functionality.
"""
import logging
from database import db_instance
from config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def check_vector_index_exists():
    """
    Check if vector search index exists (informational only)

    Note: Atlas Search indexes cannot be listed via standard pymongo.
    This function provides instructions for manual setup.
    """
    logger.info("=" * 80)
    logger.info("VECTOR SEARCH INDEX SETUP")
    logger.info("=" * 80)

    # Connect to database
    db_instance.connect()

    # Get collection info
    collection = db_instance.get_collection(config.COLLECTION_USER_CLOSET)
    doc_count = collection.count_documents({})

    logger.info(f"\nDatabase: {config.MONGODB_DB_NAME}")
    logger.info(f"Collection: {config.COLLECTION_USER_CLOSET}")
    logger.info(f"Documents in collection: {doc_count}")
    logger.info(f"Vector dimensions: {config.VECTOR_DIMENSIONS}")

    logger.info("\n" + "=" * 80)
    logger.info("SETUP INSTRUCTIONS")
    logger.info("=" * 80)

    print("""
MongoDB Atlas Vector Search requires creating an Atlas Search Index.
Follow these steps:

1. Go to MongoDB Atlas (https://cloud.mongodb.com)
2. Navigate to your cluster
3. Click on "Search" tab (or "Atlas Search")
4. Click "Create Search Index"
5. Select "JSON Editor" configuration method
6. Use the following JSON configuration:

""")

    # Print the exact JSON configuration
    json_config = f"""{{
  "name": "{config.VECTOR_INDEX_NAME}",
  "type": "vectorSearch",
  "definition": {{
    "fields": [
      {{
        "type": "vector",
        "path": "embedding",
        "numDimensions": {config.VECTOR_DIMENSIONS},
        "similarity": "{config.VECTOR_SIMILARITY_METRIC}"
      }}
    ]
  }}
}}"""

    print(json_config)

    print(f"""
7. Select database: {config.MONGODB_DB_NAME}
8. Select collection: {config.COLLECTION_USER_CLOSET}
9. Click "Create Search Index"
10. Wait for the index to build (usually takes a few minutes)

ALTERNATIVE: Using MongoDB Atlas CLI
------------------------------------
If you have the Atlas CLI installed, you can run:

atlas clusters search indexes create \\
  --clusterName <YOUR_CLUSTER_NAME> \\
  --file vector_index_config.json

Where vector_index_config.json contains the JSON above.

VERIFICATION
------------
After creating the index:
1. Go to Atlas Search tab in your cluster
2. You should see "{config.VECTOR_INDEX_NAME}" listed
3. Status should be "Active"
4. Test semantic search in the Fashion Agent app

FEATURES REQUIRING VECTOR INDEX
--------------------------------
✓ Semantic search in My Closet
✓ Finding similar items
✓ Outfit recommendations (uses vector similarity)
✓ Trend matching with closet items

Without the vector index, these features will return empty results or errors.

""")

    logger.info("=" * 80)
    logger.info("CURRENT STATUS")
    logger.info("=" * 80)

    if doc_count > 0:
        logger.info(f"✓ {doc_count} items ready for vector search")
        logger.info("✓ Database connection working")
        logger.warning(
            "⚠ Vector index status cannot be verified programmatically")
        logger.warning("⚠ Please check Atlas UI to confirm index exists")
    else:
        logger.info("ℹ No items in closet yet")
        logger.info("ℹ Upload items first, then create vector index")

    # Check if any documents have embeddings
    sample_doc = collection.find_one({"embedding": {"$exists": True}})
    if sample_doc:
        embedding_length = len(sample_doc.get("embedding", []))
        logger.info(f"✓ Sample embedding found: {embedding_length} dimensions")
        if embedding_length != config.VECTOR_DIMENSIONS:
            logger.warning(
                f"⚠ Embedding dimension mismatch! Expected {config.VECTOR_DIMENSIONS}, got {embedding_length}")
    else:
        logger.info("ℹ No embeddings found in documents")

    logger.info("\n" + "=" * 80)
    db_instance.close()


def export_vector_index_config():
    """Export the vector index configuration to a JSON file"""
    import json

    config_dict = {
        "name": config.VECTOR_INDEX_NAME,
        "type": "vectorSearch",
        "definition": {
            "fields": [
                {
                    "type": "vector",
                    "path": "embedding",
                    "numDimensions": config.VECTOR_DIMENSIONS,
                    "similarity": config.VECTOR_SIMILARITY_METRIC
                }
            ]
        }
    }

    filename = "vector_index_config.json"
    with open(filename, "w") as f:
        json.dump(config_dict, f, indent=2)

    logger.info(f"✓ Vector index configuration exported to: {filename}")
    logger.info("  Use this file with MongoDB Atlas CLI or API")

    return filename


if __name__ == "__main__":
    print("\n")
    logger.info("Fashion Agent - Vector Search Index Setup")
    print("\n")

    try:
        # Check current status and show instructions
        check_vector_index_exists()

        # Export configuration file
        print("\n")
        config_file = export_vector_index_config()

        print("\n")
        logger.info("Setup instructions displayed above ↑")
        logger.info(f"Configuration file saved: {config_file}")

    except Exception as e:
        logger.error(f"Error during setup check: {e}")
        import traceback
        traceback.print_exc()
