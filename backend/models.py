"""
MongoDB Schema Models for the CAFE system
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ItemMetadata(BaseModel):
    """Metadata for a closet item"""
    type: str = Field(...,
                      description="Category: Top, Bottom, Outerwear, Shoes, Accessories")
    color: str = Field(..., description="Primary color of the item")
    material: Optional[str] = Field(
        None, description="Material: Cotton, Wool, Denim, etc.")
    pattern: Optional[str] = Field(
        None, description="Pattern: Solid, Striped, Floral, etc.")
    fit: Optional[str] = Field(
        None, description="Fit: Slim, Regular, Oversized, etc.")
    occasion: Optional[List[str]] = Field(
        default_factory=list, description="Occasions: Casual, Formal, Sport, etc.")
    style: Optional[str] = Field(
        None, description="Style aesthetic: Minimalist, Streetwear, etc.")
    brand: Optional[str] = Field(None, description="Brand name")
    season: Optional[List[str]] = Field(
        default_factory=list, description="Seasons: Spring, Summer, Fall, Winter")


class UsageStats(BaseModel):
    """Usage statistics for a closet item"""
    times_worn: int = Field(default=0, description="Number of times worn")
    last_worn: Optional[datetime] = Field(None, description="Last worn date")
    user_rating: Optional[int] = Field(
        None, ge=1, le=5, description="User rating 1-5")
    favorite: bool = Field(
        default=False, description="Is this a favorite item")


class ClosetItem(BaseModel):
    """A single item in the user's digital closet"""
    item_id: str = Field(..., description="Unique item identifier")
    user_id: str = Field(..., description="User identifier")
    image_url: str = Field(...,
                           description="S3 or storage URL of the item image")
    thumbnail_url: Optional[str] = Field(
        None, description="Thumbnail URL for faster loading")
    meta: ItemMetadata
    embedding: List[float] = Field(...,
                                   description="Vector embedding for semantic search")
    usage_stats: UsageStats = Field(default_factory=UsageStats)
    current_trend_score: float = Field(
        default=0.0, ge=0.0, le=1.0, description="Current trend affinity score")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "item_id": "item_001",
                "user_id": "user_x",
                "image_url": "s3://bucket/user_x/item_001.jpg",
                "meta": {
                    "type": "Trousers",
                    "color": "Olive Green",
                    "fit": "Cargo",
                    "material": "Cotton",
                    "occasion": ["Casual", "Outdoor"]
                },
                "embedding": [0.12, -0.45],
                "usage_stats": {
                    "times_worn": 15,
                    "last_worn": "2023-10-10T00:00:00",
                    "user_rating": 4,
                    "favorite": True
                },
                "current_trend_score": 0.8
            }
        }


class TrendVariable(BaseModel):
    """A fashion trend variable"""
    variable_type: str = Field(
        ..., description="Type: Color, Silhouette, Aesthetic, Material, Pattern")
    value: str = Field(...,
                       description="The trend value: 'Cherry Red', 'Wide Leg', 'Y2K', etc.")
    confidence: float = Field(..., ge=0.0, le=1.0,
                              description="Confidence score from AI analysis")
    description: Optional[str] = Field(
        None, description="Detailed description")
    gender: Optional[str] = Field(
        None, description="Target gender: 'male', 'female', 'unisex', 'all'")


class GlobalTrend(BaseModel):
    """Global fashion trends document"""
    trend_id: str = Field(..., description="Unique trend identifier")
    week_identifier: str = Field(...,
                                 description="Week identifier: 'week_42_2023'")
    sources: List[str] = Field(...,
                               description="Data sources: Pinterest, Vogue, etc.")
    keywords: List[str] = Field(..., description="Trending keywords")
    trend_variables: List[TrendVariable] = Field(
        ..., description="Extracted trend variables")
    embedding: List[float] = Field(...,
                                   description="Vector embedding of trend description")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = Field(
        None, description="Expiration date for this trend")

    class Config:
        json_schema_extra = {
            "example": {
                "trend_id": "trend_week_42_2023",
                "week_identifier": "week_42_2023",
                "sources": ["Pinterest", "Vogue", "Instagram"],
                "keywords": ["Cargo", "Utility", "Earth Tones", "Wide Leg"],
                "trend_variables": [
                    {
                        "variable_type": "Silhouette",
                        "value": "Wide Leg",
                        "confidence": 0.92
                    },
                    {
                        "variable_type": "Color",
                        "value": "Earth Tones",
                        "confidence": 0.88
                    }
                ],
                "embedding": [0.15, -0.41]
            }
        }


class User(BaseModel):
    """User profile"""
    user_id: str = Field(..., description="Unique user identifier")
    email: str = Field(..., description="User email")
    name: Optional[str] = Field(None, description="User name")
    preferences: Dict[str, Any] = Field(
        default_factory=dict, description="User style preferences")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_active: datetime = Field(default_factory=datetime.utcnow)


class OutfitRecommendation(BaseModel):
    """Outfit recommendation response"""
    occasion: str
    items: List[ClosetItem]
    styling_advice: str = Field(..., description="AI-generated styling advice")
    trend_context: Optional[str] = Field(
        None, description="How this outfit relates to current trends")
    confidence_score: float = Field(..., ge=0.0,
                                    le=1.0, description="Recommendation confidence")
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Authentication Models
class UserRegister(BaseModel):
    """User registration request"""
    email: str = Field(..., description="User email address")
    password: str = Field(..., min_length=6,
                          description="User password (min 6 characters)")
    name: str = Field(..., description="User full name")


class UserLogin(BaseModel):
    """User login request"""
    email: str = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class UserResponse(BaseModel):
    """User response (without sensitive data)"""
    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    name: str = Field(..., description="User name")


class AuthResponse(BaseModel):
    """Authentication response with token"""
    user: UserResponse
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
