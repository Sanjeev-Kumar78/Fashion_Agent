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

    async def get_latest_trend_embedding(self) -> Optional[Dict[str, Any]]:
        """
        Get the most recent trend document with embedding

        Returns:
            Trend document with embedding
        """
        try:
            trend_doc = self.trends_collection.find_one(
                {},
                sort=[("created_at", -1)]
            )

            if trend_doc and 'embedding' in trend_doc:
                logger.info(
                    f"Retrieved latest trend: {trend_doc.get('week_identifier')}")
                return trend_doc

            logger.warning("No trend document found with embedding")
            return None

        except Exception as e:
            logger.error(f"Error getting latest trend embedding: {str(e)}")
            return None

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

        Args:
            user_id: User identifier

        Returns:
            Update statistics
        """
        try:
            # Get latest trend
            trend_doc = await self.get_latest_trend_embedding()

            if not trend_doc:
                logger.warning("No trend data available for scoring")
                return {
                    "status": "no_trends",
                    "updated_count": 0
                }

            trend_embedding = trend_doc['embedding']

            # Get all user items
            user_items = list(self.closet_collection.find(
                {"user_id": user_id},
                {"item_id": 1, "embedding": 1}
            ))

            if not user_items:
                logger.info(f"No items found for user {user_id}")
                return {
                    "status": "no_items",
                    "updated_count": 0
                }

            # Calculate and update scores
            updated_count = 0
            high_score_items = []

            for item in user_items:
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

                # Track high-scoring items (trending items)
                if trend_score > 0.7:
                    high_score_items.append({
                        "item_id": item['item_id'],
                        "score": trend_score
                    })

            logger.info(
                f"Updated {updated_count} items for user {user_id}. {len(high_score_items)} high-scoring items.")

            return {
                "status": "success",
                "user_id": user_id,
                "updated_count": updated_count,
                "high_score_items": high_score_items,
                "trend_week": trend_doc['week_identifier'],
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
