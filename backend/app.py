"""
Context-Aware Fashion Engine (CAFE) - FastAPI Backend
A sophisticated fashion recommendation system combining AI analysis with trend awareness
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, Query, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from typing import List, Optional
import logging
from contextlib import asynccontextmanager

from config import config
from database import db_instance
from services.closet_service import closet_service
from services.trend_watcher import trend_watcher
from services.trend_score_service import trend_score_service
from services.recommendation_engine import recommendation_engine
from services.auth_service import auth_service
from utils.gridfs_service import GridFSService
# from scheduler import task_scheduler
from models import (
    ClosetItem,
    OutfitRecommendation,
    UserRegister,
    UserLogin,
    AuthResponse
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting CAFE Backend...")
    db_instance.connect()
    db_instance.initialize_collections()
    logger.info("Database initialized")

    # # Start task scheduler
    # task_scheduler.setup_jobs()
    # task_scheduler.start()
    # logger.info("Task scheduler started")

    yield

    # Shutdown
    logger.info("Shutting down CAFE Backend...")
    # task_scheduler.shutdown()
    db_instance.close()


app = FastAPI(
    title="Context-Aware Fashion Engine (CAFE)",
    description="AI-powered fashion recommendation system with trend awareness",
    version="2.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend
allowed_origins = config.CORS_ORIGINS.split(",") if isinstance(
    config.CORS_ORIGINS, str) else config.CORS_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Authentication Dependency
# ============================================================================

async def get_current_user(authorization: Optional[str] = Header(None)):
    """Dependency to get current authenticated user from JWT token"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        # Extract token from "Bearer <token>"
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(
                status_code=401, detail="Invalid authentication scheme")

        user = auth_service.get_current_user(token)
        if not user:
            raise HTTPException(
                status_code=401, detail="Invalid or expired token")

        return user
    except ValueError:
        raise HTTPException(
            status_code=401, detail="Invalid authorization header")


# ============================================================================
# Authentication Routes
# ============================================================================

@app.post("/api/auth/register", response_model=AuthResponse)
async def register(user_data: UserRegister):
    """
    Register a new user

    Args:
        user_data: User registration data (email, password, name)

    Returns:
        AuthResponse with user data and JWT token
    """
    try:
        result = auth_service.register_user(
            email=user_data.email,
            password=user_data.password,
            name=user_data.name
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail="Registration failed")


@app.post("/api/auth/login", response_model=AuthResponse)
async def login(credentials: UserLogin):
    """
    Login user and get JWT token

    Args:
        credentials: User login credentials (email, password)

    Returns:
        AuthResponse with user data and JWT token
    """
    try:
        result = auth_service.login_user(
            email=credentials.email,
            password=credentials.password
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail="Login failed")


@app.get("/api/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    """
    Get current authenticated user

    Returns:
        Current user data
    """
    return {"user": current_user}


# ============================================================================
# Health Check & Info Routes
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to CAFE - Context-Aware Fashion Engine",
        "version": "2.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        db_instance.get_collection(config.COLLECTION_USER_CLOSET).find_one()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}


@app.get("/api/images/{file_id}")
async def get_image(file_id: str):
    """
    Retrieve an image from GridFS by file_id

    Args:
        file_id: GridFS file identifier

    Returns:
        Image bytes with proper content-type
    """
    try:
        gridfs_service = GridFSService(db_instance.db)
        image_data = await gridfs_service.retrieve_image(file_id)

        if image_data is None:
            raise HTTPException(status_code=404, detail="Image not found")

        return Response(content=image_data, media_type="image/jpeg")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving image: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Module B: Digital Closet Routes
# ============================================================================

@app.post("/api/closet/items", response_model=dict)
async def add_closet_item(
    user_id: str = Query(..., description="User identifier"),
    file: UploadFile = File(..., description="Clothing item image")
):
    """
    Upload a new clothing item to the digital closet
    AI will automatically analyze and tag the item
    """
    try:
        # Read image data
        image_data = await file.read()

        if len(image_data) > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(
                status_code=400, detail="Image file too large (max 10MB)")

        # Add item to closet
        closet_item = await closet_service.add_closet_item(user_id, image_data)

        return {
            "status": "success",
            "message": "Item added to closet",
            "item": closet_item.model_dump()
        }

    except Exception as e:
        logger.error(f"Error adding closet item: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/closet/items")
async def get_closet_items(
    user_id: str = Query(..., description="User identifier"),
    item_type: Optional[str] = Query(None, description="Filter by type"),
    occasion: Optional[str] = Query(None, description="Filter by occasion"),
    limit: int = Query(100, ge=1, le=500)
):
    """Get all items in user's closet with optional filters"""
    try:
        items = await closet_service.get_user_closet(
            user_id=user_id,
            item_type=item_type,
            occasion=occasion,
            limit=limit
        )

        return {
            "status": "success",
            "count": len(items),
            "items": items
        }

    except Exception as e:
        logger.error(f"Error getting closet items: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/closet/items/{item_id}")
async def get_closet_item(
    item_id: str,
    user_id: str = Query(..., description="User identifier")
):
    """Get a specific closet item"""
    try:
        item = await closet_service.get_item_by_id(item_id, user_id)

        if not item:
            raise HTTPException(status_code=404, detail="Item not found")

        return {
            "status": "success",
            "item": item
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting closet item: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/closet/items/{item_id}")
async def update_item_usage(
    item_id: str,
    user_id: str = Query(..., description="User identifier"),
    increment_wear: bool = Query(False),
    rating: Optional[int] = Query(None, ge=1, le=5),
    favorite: Optional[bool] = Query(None)
):
    """Update item usage statistics"""
    try:
        success = await closet_service.update_item_usage(
            item_id=item_id,
            user_id=user_id,
            increment_wear=increment_wear,
            rating=rating,
            favorite=favorite
        )

        if not success:
            raise HTTPException(
                status_code=404, detail="Item not found or not updated")

        return {
            "status": "success",
            "message": "Item updated"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating item: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/closet/items/{item_id}")
async def delete_closet_item(
    item_id: str,
    user_id: str = Query(..., description="User identifier")
):
    """Delete an item from the closet"""
    try:
        success = await closet_service.delete_item(item_id, user_id)

        if not success:
            raise HTTPException(status_code=404, detail="Item not found")

        return {
            "status": "success",
            "message": "Item deleted"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting item: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/closet/search")
async def search_closet_items(
    user_id: str = Query(..., description="User identifier"),
    query: str = Query(..., description="Search query"),
    limit: int = Query(10, ge=1, le=50)
):
    """Search closet items using semantic search"""
    try:
        items = await closet_service.search_similar_items(
            user_id=user_id,
            query_text=query,
            limit=limit
        )

        return {
            "status": "success",
            "query": query,
            "count": len(items),
            "items": items
        }

    except Exception as e:
        logger.error(f"Error searching items: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Module A: Trend Watcher Routes
# ============================================================================

@app.post("/api/trends/update")
async def trigger_trend_update(
    gender: Optional[str] = Query(
        "all", description="Filter trends by gender: 'male', 'female', 'unisex', 'all'")
):
    """
    Manually trigger trend watcher job (normally runs on schedule)
    This collects, analyzes, and stores current fashion trends
    Gender-specific trends provide better personalized recommendations
    """
    try:
        result = await trend_watcher.run_trend_watcher_job(gender=gender)
        return result

    except Exception as e:
        logger.error(f"Error running trend watcher: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/trends/current")
async def get_current_trends(
    gender: Optional[str] = Query(
        None, description="Filter trends by gender: 'male', 'female', 'unisex', 'all'")
):
    """Get the most recent trend analysis, optionally filtered by gender"""
    try:
        trends = await trend_watcher.get_current_trends(gender=gender)

        if not trends:
            raise HTTPException(status_code=404, detail="No trends available")

        return {
            "status": "success",
            "trends": trends
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting current trends: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Module C: Trend Score Update Routes
# ============================================================================

@app.post("/api/trends/score/update")
async def update_trend_scores(
    user_id: Optional[str] = Query(
        None, description="User ID (leave empty for global update)")
):
    """
    Update trend affinity scores for items
    If user_id provided: updates only that user's items
    If no user_id: updates ALL items globally
    """
    try:
        if user_id:
            result = await trend_score_service.update_all_user_items(user_id)
        else:
            result = await trend_score_service.update_all_items_global()

        return result

    except Exception as e:
        logger.error(f"Error updating trend scores: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/closet/trending")
async def get_trending_items(
    user_id: str = Query(..., description="User identifier"),
    min_score: float = Query(0.6, ge=0.0, le=1.0),
    limit: int = Query(20, ge=1, le=100)
):
    """Get user's items that are currently trending"""
    try:
        items = await trend_score_service.get_trending_items(
            user_id=user_id,
            min_score=min_score,
            limit=limit
        )

        return {
            "status": "success",
            "count": len(items),
            "items": items
        }

    except Exception as e:
        logger.error(f"Error getting trending items: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Phase 3: Recommendation Engine Routes
# ============================================================================

@app.post("/api/recommendations/outfit")
async def get_outfit_recommendation(
    user_id: str = Query(..., description="User identifier"),
    occasion: str = Query(...,
                          description="Occasion (e.g., Brunch, Work, Party)"),
    categories: Optional[List[str]] = Query(
        None, description="Item categories to include")
):
    """
    Generate a complete outfit recommendation for a specific occasion
    This is the main CAFE feature!
    """
    try:
        recommendation = await recommendation_engine.generate_outfit_recommendation(
            user_id=user_id,
            occasion=occasion,
            categories=categories
        )

        return recommendation

    except Exception as e:
        logger.error(f"Error generating recommendation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/recommendations/alternatives/{item_id}")
async def get_alternative_items(
    item_id: str,
    user_id: str = Query(..., description="User identifier"),
    limit: int = Query(5, ge=1, le=20)
):
    """Get alternative items to swap in an outfit"""
    try:
        alternatives = await recommendation_engine.get_alternative_items(
            user_id=user_id,
            current_item_id=item_id,
            limit=limit
        )

        return {
            "status": "success",
            "item_id": item_id,
            "alternatives": alternatives
        }

    except Exception as e:
        logger.error(f"Error getting alternatives: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/recommendations/history")
async def get_outfit_history(
    user_id: str = Query(..., description="User identifier"),
    limit: int = Query(20, ge=1, le=50)
):
    """Get history of recently worn outfits"""
    try:
        history = await recommendation_engine.get_outfit_history(
            user_id=user_id,
            limit=limit
        )

        return {
            "status": "success",
            "count": len(history),
            "history": history
        }

    except Exception as e:
        logger.error(f"Error getting outfit history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Statistics & Analytics Routes
# ============================================================================

@app.get("/api/stats/closet")
async def get_closet_stats(user_id: str = Query(..., description="User identifier")):
    """Get statistics about user's closet"""
    try:
        collection = db_instance.get_collection(config.COLLECTION_USER_CLOSET)

        # Total items
        total_items = collection.count_documents({"user_id": user_id})

        # Items by category
        pipeline = [
            {"$match": {"user_id": user_id}},
            {"$group": {"_id": "$meta.type", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        items_by_category = list(collection.aggregate(pipeline))

        # Most worn items
        most_worn = list(
            collection.find({"user_id": user_id})
            .sort("usage_stats.times_worn", -1)
            .limit(5)
        )

        for item in most_worn:
            item['_id'] = str(item['_id'])

        # Favorite items
        favorites = collection.count_documents({
            "user_id": user_id,
            "usage_stats.favorite": True
        })

        return {
            "status": "success",
            "total_items": total_items,
            "items_by_category": items_by_category,
            "most_worn": most_worn,
            "favorites_count": favorites
        }

    except Exception as e:
        logger.error(f"Error getting closet stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
