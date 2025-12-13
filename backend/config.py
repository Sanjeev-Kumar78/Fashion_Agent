"""
Configuration settings for the Context-Aware Fashion Engine (CAFE)
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration"""

    # MongoDB Settings
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "fashion_cafe")

    # Collections
    COLLECTION_USER_CLOSET = "user_closet"
    COLLECTION_GLOBAL_TRENDS = "global_trends"
    COLLECTION_USERS = "users"

    # Google Gemini AI Settings
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    GEMINI_VISION_MODEL = os.getenv(
        "GEMINI_VISION_MODEL", "gemini-2.5-flash")
    GEMINI_EMBEDDING_MODEL = os.getenv(
        "GEMINI_EMBEDDING_MODEL", "text-embedding-004")

    # Image Processing Settings
    IMAGE_MAX_SIZE = (1920, 1920)  # Max resolution for uploaded images
    THUMBNAIL_SIZE = (300, 300)  # Thumbnail resolution
    IMAGE_QUALITY = 85  # JPEG quality (0-100)

    # MongoDB Atlas Vector Search Settings
    VECTOR_DIMENSIONS = int(os.getenv("VECTOR_DIMENSIONS", "768"))
    VECTOR_INDEX_NAME = "vector_index"
    VECTOR_SIMILARITY_METRIC = "cosine"  # cosine, euclidean, dotProduct

    # Recommendation Engine Weights
    WEIGHT_USER_PREFERENCE = 0.50  # Personal style preference
    WEIGHT_TREND_AFFINITY = 0.30   # Current fashion trends
    WEIGHT_CONTEXT = 0.15          # Occasion/context appropriateness
    WEIGHT_LAST_WORN_DECAY = 0.05  # Variety in outfit selection

    # Trend Watcher Settings
    TREND_UPDATE_SCHEDULE = os.getenv("TREND_UPDATE_SCHEDULE", "weekly")
    TREND_UPDATE_DAY = os.getenv("TREND_UPDATE_DAY", "sunday")  # Day of week
    TREND_UPDATE_HOUR = int(os.getenv("TREND_UPDATE_HOUR", "0"))  # 0-23
    MAX_TREND_KEYWORDS = int(os.getenv("MAX_TREND_KEYWORDS", "20"))
    TOP_TREND_VARIABLES = int(os.getenv("TOP_TREND_VARIABLES", "10"))
    # Trend relevance decay
    TREND_DECAY_DAYS = int(os.getenv("TREND_DECAY_DAYS", "30"))

    # Closet Settings
    MAX_CLOSET_ITEMS = int(os.getenv("MAX_CLOSET_ITEMS", "500"))
    MIN_OUTFIT_ITEMS = int(os.getenv("MIN_OUTFIT_ITEMS", "2"))
    MAX_OUTFIT_ITEMS = int(os.getenv("MAX_OUTFIT_ITEMS", "6"))

    # Trend Sources (Pinterest API unavailable - commented out)
    GOOGLE_TRENDS_ENABLED = os.getenv(
        "GOOGLE_TRENDS_ENABLED", "true").lower() == "true"
    # PINTEREST_API_KEY = os.getenv("PINTEREST_API_KEY")  # Not available

    # Rate Limiting (for external API calls)
    RATE_LIMIT_REQUESTS_PER_MINUTE = int(
        os.getenv("RATE_LIMIT_REQUESTS_PER_MINUTE", "60"))
    RATE_LIMIT_BURST = int(os.getenv("RATE_LIMIT_BURST", "10"))

    # Authentication Settings
    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY", "your-secret-key-change-in-production")
    JWT_ALGORITHM = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))  # 7 days


config = Config()
