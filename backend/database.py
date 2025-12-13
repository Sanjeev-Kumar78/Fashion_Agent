"""
MongoDB database connection and initialization
Includes GridFS support for image storage
"""
from pymongo import MongoClient, ASCENDING
from pymongo.errors import CollectionInvalid
import gridfs
from config import config
import logging
import certifi

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Database:
    """MongoDB database handler"""

    def __init__(self):
        self.client = None
        self.db = None
        self.gridfs = None

    def connect(self):
        """Establish connection to MongoDB"""
        try:
            # MongoDB connection with relaxed SSL (works better in Docker)
            # Allow invalid certificates to bypass SSL handshake issues
            self.client = MongoClient(
                config.MONGODB_URI,
                tls=True,
                tlsAllowInvalidCertificates=True,  # Changed to True for Docker compatibility
                serverSelectionTimeoutMS=30000,
                connectTimeoutMS=30000,
                socketTimeoutMS=30000
            )
            self.db = self.client[config.MONGODB_DB_NAME]

            # Test the connection
            self.client.admin.command('ping')

            # Initialize GridFS for image storage
            self.gridfs = gridfs.GridFS(self.db)

            logger.info(
                f"Connected to MongoDB database: {config.MONGODB_DB_NAME}")
            logger.info("GridFS initialized for image storage")
            return self.db
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {str(e)}")
            raise
            raise

    def initialize_collections(self):
        """Create collections and indexes"""
        if self.db is None:
            self.connect()

        # Create User Closet collection with indexes
        try:
            self.db.create_collection(config.COLLECTION_USER_CLOSET)
        except CollectionInvalid:
            logger.info(
                f"Collection {config.COLLECTION_USER_CLOSET} already exists")

        # Create indexes for User Closet
        user_closet = self.db[config.COLLECTION_USER_CLOSET]
        user_closet.create_index([("user_id", ASCENDING)])
        user_closet.create_index([("meta.type", ASCENDING)])
        user_closet.create_index([("meta.occasion", ASCENDING)])
        user_closet.create_index([("current_trend_score", ASCENDING)])

        # Create vector search index (Atlas Search Index)
        # Note: This needs to be created via Atlas UI or Atlas CLI
        # Keeping this as a reference for manual setup
        logger.info("""
        To enable Vector Search, create an Atlas Search Index with:
        {
          "mappings": {
            "dynamic": false,
            "fields": {
              "embedding": {
                "type": "knnVector",
                "dimensions": %d,
                "similarity": "cosine"
              }
            }
          }
        }
        """ % config.VECTOR_DIMENSIONS)

        # Create Global Trends collection
        try:
            self.db.create_collection(config.COLLECTION_GLOBAL_TRENDS)
        except CollectionInvalid:
            logger.info(
                f"Collection {config.COLLECTION_GLOBAL_TRENDS} already exists")

        global_trends = self.db[config.COLLECTION_GLOBAL_TRENDS]
        global_trends.create_index([("created_at", ASCENDING)])
        global_trends.create_index(
            [("week_identifier", ASCENDING)], unique=True)

        # Create Users collection
        try:
            self.db.create_collection(config.COLLECTION_USERS)
        except CollectionInvalid:
            logger.info(f"Collection {config.COLLECTION_USERS} already exists")

        users = self.db[config.COLLECTION_USERS]
        users.create_index([("email", ASCENDING)], unique=True)

        logger.info("Database initialization complete")

        # Verify resources after initialization
        self.verify_resources()

    def verify_resources(self):
        """Verify all required resources are available"""
        if self.db is None:
            logger.warning("Database not connected - skipping verification")
            return

        logger.info("Verifying MongoDB resources...")

        try:
            # Check collections exist
            existing_collections = self.db.list_collection_names()
            required_collections = [
                config.COLLECTION_USER_CLOSET,
                config.COLLECTION_GLOBAL_TRENDS,
                config.COLLECTION_USERS
            ]

            for collection_name in required_collections:
                if collection_name in existing_collections:
                    logger.info(f"✓ Collection '{collection_name}' exists")

                    # Check indexes for this collection
                    collection = self.db[collection_name]
                    indexes = list(collection.list_indexes())
                    logger.info(f"  - {len(indexes)} indexes found")
                else:
                    logger.warning(f"✗ Collection '{collection_name}' missing")

            # Check GridFS collections
            gridfs_collections = ['fs.files', 'fs.chunks']
            for gridfs_col in gridfs_collections:
                if gridfs_col in existing_collections:
                    logger.info(f"✓ GridFS collection '{gridfs_col}' exists")
                else:
                    logger.info(
                        f"  GridFS collection '{gridfs_col}' will be created on first upload")

            # Check GridFS functionality
            if self.gridfs is not None:
                logger.info("✓ GridFS is initialized")
            else:
                logger.warning("✗ GridFS not initialized")

            # Check for Atlas Search indexes (vector search)
            # Note: Atlas Search indexes cannot be listed via standard pymongo
            # They must be created and managed via Atlas UI or Admin API
            logger.warning("""
⚠ VECTOR SEARCH INDEX SETUP REQUIRED:
To enable semantic search functionality, you need to create an Atlas Search Index manually:

1. Go to MongoDB Atlas → Your Cluster → Search tab
2. Click "Create Search Index"
3. Select "JSON Editor"
4. Use the following configuration:
   {
     "name": "vector_index",
     "type": "vectorSearch",
     "definition": {
       "fields": [
         {
           "type": "vector",
           "path": "embedding",
           "numDimensions": %d,
           "similarity": "cosine"
         }
       ]
     }
   }
5. Select database: %s, collection: %s

⚠ Without this index, semantic search features will not work properly.
            """ % (config.VECTOR_DIMENSIONS, config.MONGODB_DB_NAME, config.COLLECTION_USER_CLOSET))

            logger.info("Resource verification complete")

        except Exception as e:
            logger.error(f"Error during resource verification: {str(e)}")
            # Don't raise - verification is informational only

    def get_collection(self, collection_name: str):
        """Get a collection by name"""
        if self.db is None:
            self.connect()
        return self.db[collection_name]

    def close(self):
        """Close database connection"""
        if self.client:
            self.client.close()
            logger.info("Database connection closed")


# Global database instance
db_instance = Database()
