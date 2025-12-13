"""
Phase 3: The Recommendation Engine - "The Blender"
Combines user preferences, trend affinity, and usage patterns
"""
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging
from collections import defaultdict

from config import config
from database import db_instance
from services.gemini_service import gemini_service
from services.trend_watcher import trend_watcher

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RecommendationEngine:
    """Service for generating outfit recommendations"""

    def __init__(self):
        self.closet_collection = db_instance.get_collection(
            config.COLLECTION_USER_CLOSET)
        self.trends_collection = db_instance.get_collection(
            config.COLLECTION_GLOBAL_TRENDS)

    def calculate_last_worn_decay(self, last_worn: Optional[datetime]) -> float:
        """
        Calculate decay score based on when item was last worn
        Items worn recently get lower scores (to encourage variety)

        Args:
            last_worn: Last worn date

        Returns:
            Decay score (0-1), higher = longer since last worn
        """
        if not last_worn:
            return 1.0  # Never worn = highest score

        days_since_worn = (datetime.utcnow() - last_worn).days

        # Decay function: score increases with days
        # Never worn = 1.0, worn today = 0.0, worn 30+ days ago = 1.0
        if days_since_worn >= 30:
            return 1.0

        return days_since_worn / 30.0

    def calculate_user_preference_score(
        self,
        times_worn: int,
        user_rating: Optional[int],
        is_favorite: bool
    ) -> float:
        """
        Calculate user preference score based on usage patterns

        Args:
            times_worn: Number of times item was worn
            user_rating: User rating (1-5)
            is_favorite: Whether item is marked as favorite

        Returns:
            Preference score (0-1)
        """
        score = 0.0

        # Usage frequency component (max 0.4)
        # Normalize wear count (assume 50 wears = max)
        wear_score = min(times_worn / 50.0, 1.0) * 0.4
        score += wear_score

        # User rating component (max 0.4)
        if user_rating:
            rating_score = (user_rating / 5.0) * 0.4
            score += rating_score

        # Favorite bonus (0.2)
        if is_favorite:
            score += 0.2

        # Ensure score is between 0 and 1
        return min(max(score, 0.0), 1.0)

    def calculate_weighted_score(
        self,
        user_preference: float,
        trend_affinity: float,
        last_worn_decay: float
    ) -> float:
        """
        Calculate final weighted score using the formula:
        Score = (UserPreference × 0.7) + (TrendAffinity × 0.2) + (LastWornDecay × 0.1)

        Args:
            user_preference: User preference score (0-1)
            trend_affinity: Trend affinity score (0-1)
            last_worn_decay: Last worn decay score (0-1)

        Returns:
            Final weighted score (0-1)
        """
        score = (
            user_preference * config.WEIGHT_USER_PREFERENCE +
            trend_affinity * config.WEIGHT_TREND_AFFINITY +
            last_worn_decay * config.WEIGHT_LAST_WORN_DECAY
        )

        return score

    async def get_ranked_items_by_category(
        self,
        user_id: str,
        category: str,
        occasion: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get ranked items for a specific category using weighted scoring

        Args:
            user_id: User identifier
            category: Item category (Top, Bottom, etc.)
            occasion: Optional occasion filter
            limit: Maximum items to return

        Returns:
            Ranked list of items with scores
        """
        try:
            # Build query
            query = {
                "user_id": user_id,
                "meta.type": category
            }

            if occasion:
                query["meta.occasion"] = occasion

            # Get items
            items = list(self.closet_collection.find(query))

            if not items:
                return []

            # Calculate scores for each item
            scored_items = []

            for item in items:
                usage_stats = item.get('usage_stats', {})

                # Calculate component scores
                user_pref = self.calculate_user_preference_score(
                    times_worn=usage_stats.get('times_worn', 0),
                    user_rating=usage_stats.get('user_rating'),
                    is_favorite=usage_stats.get('favorite', False)
                )

                trend_aff = item.get('current_trend_score', 0.0)

                last_worn_dec = self.calculate_last_worn_decay(
                    usage_stats.get('last_worn')
                )

                # Calculate final weighted score
                final_score = self.calculate_weighted_score(
                    user_pref,
                    trend_aff,
                    last_worn_dec
                )

                # Add score to item
                item['recommendation_score'] = final_score
                item['score_components'] = {
                    'user_preference': user_pref,
                    'trend_affinity': trend_aff,
                    'last_worn_decay': last_worn_dec
                }
                item['_id'] = str(item['_id'])

                scored_items.append(item)

            # Sort by score (descending)
            scored_items.sort(
                key=lambda x: x['recommendation_score'], reverse=True)

            return scored_items[:limit]

        except Exception as e:
            logger.error(f"Error ranking items: {str(e)}")
            return []

    def _enrich_item_with_image_data(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enrich item with file_id and image endpoint URL

        Args:
            item: Item dictionary

        Returns:
            Item with added file_id and image_endpoint
        """
        image_url = item.get('image_url', '')

        # Extract file_id from gridfs://file_id format
        file_id = None
        if image_url.startswith('gridfs://'):
            file_id = image_url.replace('gridfs://', '')

        # Add file_id and image endpoint
        item['file_id'] = file_id
        item['image_endpoint'] = f"/api/images/{file_id}" if file_id else None

        # Create image_data object for frontend
        item['image_data'] = {
            'file_id': file_id,
            'url': item['image_endpoint'],
            'full_url': f"http://localhost:{config.PORT}{item['image_endpoint']}" if file_id else None,
            'storage_url': image_url
        }

        return item

    async def generate_outfit_recommendation(
        self,
        user_id: str,
        occasion: str,
        categories: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate complete outfit recommendation for a specific occasion

        Args:
            user_id: User identifier
            occasion: Occasion (Brunch, Work, Party, etc.)
            categories: Optional list of categories to include

        Returns:
            Outfit recommendation with items and styling advice
        """
        try:
            logger.info(
                f"Generating outfit for user {user_id}, occasion: {occasion}")

            # Default categories for a complete outfit
            if not categories:
                categories = ["Top", "Bottom", "Outerwear", "Shoes"]

            # Get top-ranked items for each category
            outfit_items = []
            items_by_category = {}

            for category in categories:
                ranked_items = await self.get_ranked_items_by_category(
                    user_id=user_id,
                    category=category,
                    occasion=occasion,
                    limit=3  # Get top 3 options
                )

                if ranked_items:
                    # Select the top item and enrich with image data
                    top_item = ranked_items[0]
                    top_item = self._enrich_item_with_image_data(top_item)
                    outfit_items.append(top_item)
                    items_by_category[category] = top_item

            if not outfit_items:
                logger.warning(
                    f"No items found for user {user_id} and occasion {occasion}")
                return {
                    "status": "no_items",
                    "message": "No suitable items found in your closet for this occasion"
                }

            # Get current trend context
            trend_doc = await trend_watcher.get_current_trends()
            trend_context = None

            if trend_doc:
                trend_context = trend_doc.get('overall_summary', '')
                if not trend_context:
                    trend_vars = trend_doc.get('trend_variables', [])
                    if trend_vars:
                        trend_context = "Current trends: " + ", ".join([
                            tv.get('value', '') for tv in trend_vars[:3]
                        ])

            # Generate styling advice using Gemini
            styling_advice = await gemini_service.generate_outfit_styling(
                selected_items=outfit_items,
                occasion=occasion,
                trend_context=trend_context
            )

            # Calculate overall confidence score (average of item scores)
            avg_score = sum(item['recommendation_score']
                            for item in outfit_items) / len(outfit_items)

            recommendation = {
                "status": "success",
                "occasion": occasion,
                "items": outfit_items,
                "items_by_category": items_by_category,
                "styling_advice": styling_advice,
                "trend_context": trend_context,
                "confidence_score": avg_score,
                "created_at": datetime.utcnow().isoformat()
            }

            logger.info(
                f"Successfully generated outfit with {len(outfit_items)} items")
            return recommendation

        except Exception as e:
            logger.error(f"Error generating outfit recommendation: {str(e)}")
            return {
                "status": "error",
                "error": str(e)
            }

    async def get_alternative_items(
        self,
        user_id: str,
        current_item_id: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get alternative items to replace a specific item in an outfit

        Args:
            user_id: User identifier
            current_item_id: Current item to replace
            limit: Number of alternatives

        Returns:
            List of alternative items
        """
        try:
            # Get current item
            current_item = self.closet_collection.find_one({
                "item_id": current_item_id,
                "user_id": user_id
            })

            if not current_item:
                return []

            # Get items of same category
            category = current_item['meta']['type']
            alternatives = await self.get_ranked_items_by_category(
                user_id=user_id,
                category=category,
                limit=limit + 1  # +1 to exclude current item
            )

            # Filter out current item and enrich with image data
            alternatives = [
                self._enrich_item_with_image_data(item) for item in alternatives
                if item.get('item_id') != current_item_id
            ]

            return alternatives[:limit]

        except Exception as e:
            logger.error(f"Error getting alternative items: {str(e)}")
            return []

    async def get_outfit_history(
        self,
        user_id: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get history of recently worn outfits (items grouped by wear date)

        Args:
            user_id: User identifier
            limit: Maximum outfits to return

        Returns:
            List of outfit combinations
        """
        try:
            # Get recently worn items
            recent_items = list(
                self.closet_collection.find({
                    "user_id": user_id,
                    "usage_stats.last_worn": {"$exists": True}
                }).sort("usage_stats.last_worn", -1).limit(limit * 3)
            )

            if not recent_items:
                return []

            # Group items by date
            outfits_by_date = defaultdict(list)
            for item in recent_items:
                last_worn = item['usage_stats'].get('last_worn')
                if last_worn:
                    date_key = last_worn.date().isoformat()
                    item['_id'] = str(item['_id'])
                    # Enrich each item with image data
                    item = self._enrich_item_with_image_data(item)
                    outfits_by_date[date_key].append(item)

            # Convert to list and sort by date
            outfit_history = [
                {
                    "date": date,
                    "items": items,
                    "item_count": len(items)
                }
                for date, items in sorted(outfits_by_date.items(), reverse=True)
            ]

            return outfit_history[:limit]

        except Exception as e:
            logger.error(f"Error getting outfit history: {str(e)}")
            return []


# Global instance
recommendation_engine = RecommendationEngine()
