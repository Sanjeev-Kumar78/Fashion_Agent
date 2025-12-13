"""
Module C: The Trend Score Update Logic
Frequency: Triggered after Module A updates
"""
import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging
import numpy as np

from config import config
from database import db_instance
from services.gemini_service import gemini_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrendScoreService:
    """Service for calculating and updating trend affinity scores"""

    def __init__(self):
        self.closet_collection = db_instance.get_collection(
            config.COLLECTION_USER_CLOSET)
        self.trends_collection = db_instance.get_collection(
            config.COLLECTION_GLOBAL_TRENDS)

    def calculate_cosine_similarity(
        self,
        vec1: List[float],
        vec2: List[float]
    ) -> float:
        """
        Calculate cosine similarity between two vectors

        Args:
            vec1: First vector
            vec2: Second vector

        Returns:
            Similarity score between 0 and 1
        """
        try:
            # Convert to numpy arrays
            v1 = np.array(vec1)
            v2 = np.array(vec2)

            # Calculate cosine similarity
            dot_product = np.dot(v1, v2)
            norm_v1 = np.linalg.norm(v1)
            norm_v2 = np.linalg.norm(v2)

            if norm_v1 == 0 or norm_v2 == 0:
                return 0.0

            similarity = dot_product / (norm_v1 * norm_v2)

            # Normalize to 0-1 range (cosine similarity is -1 to 1)
            normalized_similarity = (similarity + 1) / 2

            return float(normalized_similarity)

        except Exception as e:
            logger.error(f"Error calculating cosine similarity: {str(e)}")
            return 0.0

    async def get_latest_trend_embedding(self, gender: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Get the most recent trend document with embedding, optionally filtered by gender

        Args:
            gender: Optional gender filter ('male', 'female', 'unisex', 'all')

        Returns:
            Trend document with embedding
        """
        try:
            query = {}
            if gender and gender != "all":
                query["gender"] = {"$in": [gender, "all"]}

            trend_doc = self.trends_collection.find_one(
                query,
                sort=[("created_at", -1)]
            )

            if trend_doc and 'embedding' in trend_doc:
                logger.info(
                    f"Retrieved latest trend: {trend_doc.get('week_identifier')} (gender: {trend_doc.get('gender', 'all')})")
                return trend_doc

            logger.warning(
                f"No trend document found with embedding for gender: {gender}")
            return None

        except Exception as e:
            logger.error(f"Error getting latest trend embedding: {str(e)}")
            return None

    async def detect_closet_gender_profile(self, user_id: str) -> str:
        """
        Analyze user's closet to detect predominant gender style

        Args:
            user_id: User identifier

        Returns:
            Detected gender profile ('male', 'female', 'unisex', 'all')
        """
        try:
            user_items = list(self.closet_collection.find(
                {"user_id": user_id},
                {"meta.type": 1, "meta.style": 1, "meta.fit": 1}
            ))

            if not user_items:
                return "all"

            # Analyze item characteristics
            male_indicators = 0
            female_indicators = 0

            male_keywords = ["suit", "tie", "tuxedo",
                             "blazer", "oxford", "loafer", "cargo", "bomber"]
            female_keywords = ["dress", "skirt", "heel", "blouse",
                               "handbag", "clutch", "stiletto", "lehenga", "saree"]

            for item in user_items:
                item_type = item.get("meta", {}).get("type", "").lower()
                item_style = item.get("meta", {}).get("style", "").lower()
                item_fit = item.get("meta", {}).get("fit", "").lower()

                combined_text = f"{item_type} {item_style} {item_fit}"

                if any(kw in combined_text for kw in male_keywords):
                    male_indicators += 1
                if any(kw in combined_text for kw in female_keywords):
                    female_indicators += 1

            # Determine profile
            total_indicators = male_indicators + female_indicators
            if total_indicators == 0:
                return "all"

            male_ratio = male_indicators / total_indicators
            female_ratio = female_indicators / total_indicators

            # If mixed or unclear, return 'all' to get both trends
            if abs(male_ratio - female_ratio) < 0.3:
                return "all"
            elif male_ratio > 0.6:
                return "male"
            elif female_ratio > 0.6:
                return "female"
            else:
                return "all"

        except Exception as e:
            logger.error(f"Error detecting closet gender profile: {str(e)}")
            return "all"

    async def get_multi_gender_trends(self) -> List[Dict[str, Any]]:
        """
        Get trends for both male and female categories

        Returns:
            List of trend documents with embeddings for different genders
        """
        try:
            trends = []

            # Get male trends
            male_trend = self.trends_collection.find_one(
                {"gender": {"$in": ["male", "all"]}},
                sort=[("created_at", -1)]
            )
            if male_trend and 'embedding' in male_trend:
                male_trend['target_gender'] = 'male'
                trends.append(male_trend)

            # Get female trends
            female_trend = self.trends_collection.find_one(
                {"gender": {"$in": ["female", "all"]}},
                sort=[("created_at", -1)]
            )
            if female_trend and 'embedding' in female_trend:
                female_trend['target_gender'] = 'female'
                trends.append(female_trend)

            # Get unisex trends
            unisex_trend = self.trends_collection.find_one(
                {"gender": "unisex"},
                sort=[("created_at", -1)]
            )
            if unisex_trend and 'embedding' in unisex_trend:
                unisex_trend['target_gender'] = 'unisex'
                trends.append(unisex_trend)

            logger.info(
                f"Retrieved {len(trends)} trend categories for matching")
            return trends

        except Exception as e:
            logger.error(f"Error getting multi-gender trends: {str(e)}")
            return []

    async def calculate_item_trend_score(
        self,
        item_embedding: List[float],
        trend_embedding: List[float]
    ) -> float:
        """
        Calculate trend affinity score for a single item

        Args:
            item_embedding: Item's vector embedding
            trend_embedding: Current trend vector embedding

        Returns:
            Trend affinity score (0-1)
        """
        return self.calculate_cosine_similarity(item_embedding, trend_embedding)

    async def update_all_user_items(self, user_id: str) -> Dict[str, Any]:
        """
        Update trend scores for all items of a specific user
        Intelligently matches trends based on closet gender characteristics

        Args:
            user_id: User identifier

        Returns:
            Update statistics
        """
        try:
            logger.info(f"Starting smart trend update for user {user_id}")

            # Detect user's closet gender profile
            closet_gender = await self.detect_closet_gender_profile(user_id)
            logger.info(f"Detected closet gender profile: {closet_gender}")

            # Get all user items
            user_items = list(self.closet_collection.find(
                {"user_id": user_id},
                {"item_id": 1, "embedding": 1, "meta": 1}
            ))

            if not user_items:
                logger.info(f"No items found for user {user_id}")
                return {
                    "status": "no_items",
                    "updated_count": 0
                }

            # Get trends for detected gender (or both if 'all')
            if closet_gender == "all":
                # Get multiple gender trends for smart matching
                trends = await self.get_multi_gender_trends()
                if not trends:
                    logger.warning("No trend data available for scoring")
                    return {
                        "status": "no_trends",
                        "updated_count": 0
                    }
            else:
                # Get specific gender trend
                trend_doc = await self.get_latest_trend_embedding(closet_gender)
                if not trend_doc:
                    logger.warning(
                        f"No trend data available for gender: {closet_gender}")
                    return {
                        "status": "no_trends",
                        "updated_count": 0
                    }
                trends = [trend_doc]

            # Calculate and update scores
            updated_count = 0
            high_score_items = []

            for item in user_items:
                if 'embedding' not in item:
                    continue

                # Calculate best trend score across all available trends
                best_score = 0.0
                best_trend_gender = "unknown"

                for trend in trends:
                    trend_embedding = trend['embedding']
                    score = await self.calculate_item_trend_score(
                        item['embedding'],
                        trend_embedding
                    )
                    if score > best_score:
                        best_score = score
                        best_trend_gender = trend.get(
                            'target_gender', trend.get('gender', 'all'))

                # Update in database
                result = self.closet_collection.update_one(
                    {"item_id": item['item_id']},
                    {
                        "$set": {
                            "current_trend_score": best_score,
                            "matched_trend_gender": best_trend_gender,
                            "last_trend_update": datetime.utcnow(),
                        }
                    }
                )

                if result.modified_count > 0:
                    updated_count += 1

                    # Track high-scoring items
                    if best_score >= 0.7:
                        high_score_items.append({
                            "item_id": item['item_id'],
                            "trend_score": best_score,
                            "matched_gender": best_trend_gender
                        })

            trend_info = f"{closet_gender} (matched across {len(trends)} trend categories)"
            logger.info(
                f"Updated {updated_count} items for user {user_id}. {len(high_score_items)} high-scoring items. Closet profile: {trend_info}")

            return {
                "status": "success",
                "user_id": user_id,
                "updated_count": updated_count,
                "closet_gender_profile": closet_gender,
                "trends_used": len(trends),
                "high_score_items": high_score_items,
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error(f"Error updating user items: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "updated_count": 0
            }

    async def update_all_items_global(self, batch_size: int = 100) -> Dict[str, Any]:
        """
        Update trend scores for ALL items in the database (global update)
        This runs after Module A completes

        Args:
            batch_size: Number of items to process in each batch

        Returns:
            Update statistics
        """
        try:
            logger.info("Starting global trend score update...")

            # Get latest trend
            trend_doc = await self.get_latest_trend_embedding()

            if not trend_doc:
                logger.warning("No trend data available for global scoring")
                return {
                    "status": "no_trends",
                    "total_updated": 0
                }

            trend_embedding = trend_doc['embedding']

            # Count total items
            total_items = self.closet_collection.count_documents({})
            logger.info(f"Processing {total_items} total items")

            # Process in batches
            processed_count = 0
            updated_count = 0
            skip = 0

            while skip < total_items:
                # Get batch of items
                items_batch = list(self.closet_collection.find(
                    {},
                    {"item_id": 1, "embedding": 1, "user_id": 1}
                ).skip(skip).limit(batch_size))

                if not items_batch:
                    break

                # Update scores for batch
                for item in items_batch:
                    if 'embedding' not in item:
                        continue

                    # Calculate trend score
                    trend_score = await self.calculate_item_trend_score(
                        item['embedding'],
                        trend_embedding
                    )

                    # Update in database
                    result = self.closet_collection.update_one(
                        {"item_id": item['item_id']},
                        {
                            "$set": {
                                "current_trend_score": trend_score,
                                "last_trend_update": datetime.utcnow(),
                                "trend_source": trend_doc['week_identifier']
                            }
                        }
                    )

                    if result.modified_count > 0:
                        updated_count += 1

                    processed_count += 1

                skip += batch_size
                logger.info(f"Processed {processed_count}/{total_items} items")

            logger.info(
                f"Global trend score update complete. Updated {updated_count} items.")

            return {
                "status": "success",
                "total_items": total_items,
                "processed_count": processed_count,
                "updated_count": updated_count,
                "trend_week": trend_doc['week_identifier'],
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error(f"Error in global trend score update: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "total_updated": 0
            }

    async def get_trending_items(
        self,
        user_id: str,
        min_score: float = 0.6,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get user's items that are currently trending

        Args:
            user_id: User identifier
            min_score: Minimum trend score threshold
            limit: Maximum number of items to return

        Returns:
            List of trending items
        """
        try:
            trending_items = list(
                self.closet_collection.find(
                    {
                        "user_id": user_id,
                        "current_trend_score": {"$gte": min_score}
                    }
                ).sort("current_trend_score", -1).limit(limit)
            )

            # Convert ObjectId to string
            for item in trending_items:
                item['_id'] = str(item['_id'])

            logger.info(
                f"Found {len(trending_items)} trending items for user {user_id}")
            return trending_items

        except Exception as e:
            logger.error(f"Error getting trending items: {str(e)}")
            return []


# Global instance
trend_score_service = TrendScoreService()
