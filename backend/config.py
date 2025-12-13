"""
Configuration settings for the Context-Aware Fashion Engine (CAFE)
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration"""

    # Server Settings
    PORT = int(os.getenv("PORT", "8000"))
    HOST = os.getenv("HOST", "localhost")
    # Backend URL for constructing full image URLs
    # In production (Railway), this should be set to your Railway app URL
    # In Docker, this should be set to the service name or exposed URL
    BACKEND_URL = os.getenv(
        "BACKEND_URL", f"http://{os.getenv('HOST', 'localhost')}:{os.getenv('PORT', '8000')}")
    # CORS allowed origins (comma-separated list)
    CORS_ORIGINS = os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://localhost:3000,http://localhost:5174")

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

    # Trend Analysis Settings (used in trend_watcher and gemini_service)
    MAX_TREND_KEYWORDS = int(os.getenv("MAX_TREND_KEYWORDS", "20"))
    TOP_TREND_VARIABLES = int(os.getenv("TOP_TREND_VARIABLES", "10"))

    # Authentication Settings
    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY", "your-secret-key-change-in-production")
    JWT_ALGORITHM = "HS256"  # Hardcoded in auth_service.py


config = Config()
