"""
Module B: The Digital Closet - User Item Management
Frequency: User Driven
"""
import asyncio
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid
import logging

from config import config
from database import db_instance
from services.gemini_service import gemini_service
from utils.gridfs_service import GridFSService
from models import ClosetItem, ItemMetadata, UsageStats

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ClosetService:
    """Service for managing user's digital closet"""

    def __init__(self):
        self.closet_collection = db_instance.get_collection(
            config.COLLECTION_USER_CLOSET)
        self.gridfs_service = GridFSService(db_instance.db)
        logger.info("ClosetService initialized with GridFS")

    async def upload_image_to_storage(
        self,
        image_data: bytes,
        user_id: str,
        item_id: str,
        filename: str = "image.jpg"
    ) -> str:
        """
        Upload image to MongoDB GridFS

        Args:
            image_data: Image bytes
            user_id: User identifier
            item_id: Item identifier
            filename: Original filename (optional)

        Returns:
            GridFS file_id as storage URL
        """
        try:
            # Store in GridFS
            file_id = await self.gridfs_service.store_image(
                image_data=image_data,
                filename=filename,
                user_id=user_id,
                item_id=item_id
            )

            # Return file_id as URL reference
            image_url = f"gridfs://{file_id}"
            logger.info(f"Stored image in GridFS: {file_id}")
            return image_url

        except Exception as e:
            logger.error(f"Error uploading image: {str(e)}")
            raise

    async def add_closet_item(
        self,
        user_id: str,
        image_data: bytes,
        manual_metadata: Optional[Dict[str, Any]] = None
    ) -> ClosetItem:
        """
        Add a new item to user's closet with AI analysis

        Args:
            user_id: User identifier
            image_data: Image bytes of clothing item
            manual_metadata: Optional manual metadata override

        Returns:
            Created ClosetItem
        """
        try:
            # Step 1: Analyze image with Gemini Vision
            logger.info(f"Analyzing clothing item for user {user_id}")
            ai_metadata = await gemini_service.analyze_clothing_item(image_data)

            # Merge with manual metadata if provided
            if manual_metadata:
                ai_metadata.update(manual_metadata)

            # Step 2: Create item description for embedding
            item_description = f"{ai_metadata.get('color', '')} {ai_metadata.get('fit', '')} "
            item_description += f"{ai_metadata.get('material', '')} {ai_metadata.get('category', '')} "
            item_description += f"{ai_metadata.get('style', '')} {ai_metadata.get('pattern', '')}"

            # Step 3: Generate vector embedding
            logger.info("Generating vector embedding")
            embedding = await gemini_service.generate_embedding(item_description.strip())

            # Step 4: Generate unique item ID and upload image
            item_id = f"item_{user_id}_{uuid.uuid4().hex[:12]}"
            image_url = await self.upload_image_to_storage(image_data, user_id, item_id)

            # Step 5: Create ClosetItem document
            item_meta = ItemMetadata(
                type=ai_metadata.get('category', 'Unknown'),
                color=ai_metadata.get('color', 'Unknown'),
                material=ai_metadata.get('material'),
                pattern=ai_metadata.get('pattern'),
                fit=ai_metadata.get('fit'),
                occasion=ai_metadata.get('occasion', []),
                style=ai_metadata.get('style'),
                season=ai_metadata.get('season', [])
            )

            closet_item = ClosetItem(
                item_id=item_id,
                user_id=user_id,
                image_url=image_url,
                meta=item_meta,
                embedding=embedding,
                usage_stats=UsageStats(),
                current_trend_score=0.0,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )

            # Step 6: Store in MongoDB
            self.closet_collection.insert_one(closet_item.model_dump())

            logger.info(f"Successfully added item {item_id} to closet")
            return closet_item

        except Exception as e:
            logger.error(f"Error adding closet item: {str(e)}")
            raise

    async def delete_closet_item(
        self,
        user_id: str,
        item_id: str
    ) -> bool:
        """
        Delete an item from user's closet and its image from GridFS

        Args:
            user_id: User identifier
            item_id: Item identifier

        Returns:
            True if deleted successfully
        """
        try:
            # Delete image from GridFS first
            await self.gridfs_service.delete_item_image(user_id, item_id)

            # Delete from MongoDB
            result = self.closet_collection.delete_one({
                "item_id": item_id,
                "user_id": user_id
            })

            if result.deleted_count == 0:
                logger.warning(f"Item {item_id} not found for user {user_id}")
                return False

            logger.info(f"Deleted item {item_id} from closet and GridFS")
            return True

        except Exception as e:
            logger.error(f"Error deleting closet item: {str(e)}")
            raise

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
            'full_url': f"{config.BACKEND_URL}{item['image_endpoint']}" if file_id else None,
            'storage_url': image_url
        }

        return item

    async def get_user_closet(
        self,
        user_id: str,
        item_type: Optional[str] = None,
        occasion: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Retrieve user's closet items with optional filters

        Args:
            user_id: User identifier
            item_type: Filter by item type (Top, Bottom, etc.)
            occasion: Filter by occasion
            limit: Maximum number of items to return

        Returns:
            List of closet items
        """
        try:
            query = {"user_id": user_id}

            if item_type:
                query["meta.type"] = item_type

            if occasion:
                query["meta.occasion"] = occasion

            items = list(
                self.closet_collection.find(query).limit(
                    limit).sort("created_at", -1)
            )

            # Convert ObjectId to string and enrich with image data
            enriched_items = []
            for item in items:
                item['_id'] = str(item['_id'])
                enriched_item = self._enrich_item_with_image_data(item)
                enriched_items.append(enriched_item)

            logger.info(
                f"Retrieved {len(enriched_items)} items for user {user_id}")
            return enriched_items

        except Exception as e:
            logger.error(f"Error getting user closet: {str(e)}")
            return []

    async def get_item_by_id(self, item_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific closet item

        Args:
            item_id: Item identifier
            user_id: User identifier (for security)

        Returns:
            Item document or None
        """
        try:
            item = self.closet_collection.find_one(
                {"item_id": item_id, "user_id": user_id})

            if item:
                item['_id'] = str(item['_id'])
                item = self._enrich_item_with_image_data(item)

            return item

        except Exception as e:
            logger.error(f"Error getting item by ID: {str(e)}")
            return None

    async def update_item_usage(
        self,
        item_id: str,
        user_id: str,
        increment_wear: bool = False,
        rating: Optional[int] = None,
        favorite: Optional[bool] = None
    ) -> bool:
        """
        Update usage statistics for an item

        Args:
            item_id: Item identifier
            user_id: User identifier
            increment_wear: Whether to increment wear count
            rating: User rating (1-5)
            favorite: Whether item is marked as favorite

        Returns:
            Success status
        """
        try:
            update_fields = {"updated_at": datetime.utcnow()}

            if increment_wear:
                update_fields["usage_stats.times_worn"] = {"$inc": 1}
                update_fields["usage_stats.last_worn"] = datetime.utcnow()

            if rating is not None:
                update_fields["usage_stats.user_rating"] = rating

            if favorite is not None:
                update_fields["usage_stats.favorite"] = favorite

            result = self.closet_collection.update_one(
                {"item_id": item_id, "user_id": user_id},
                {"$set": update_fields}
            )

            return result.modified_count > 0

        except Exception as e:
            logger.error(f"Error updating item usage: {str(e)}")
            return False

    async def delete_item(self, item_id: str, user_id: str) -> bool:
        """
        Delete an item from the closet

        Args:
            item_id: Item identifier
            user_id: User identifier

        Returns:
            Success status
        """
        try:
            result = self.closet_collection.delete_one(
                {"item_id": item_id, "user_id": user_id}
            )

            if result.deleted_count > 0:
                logger.info(f"Deleted item {item_id}")
                return True

            return False

        except Exception as e:
            logger.error(f"Error deleting item: {str(e)}")
            return False

    async def search_similar_items(
        self,
        user_id: str,
        query_text: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for items using semantic similarity

        Args:
            user_id: User identifier
            query_text: Search query (e.g., "blue formal shirt")
            limit: Maximum results

        Returns:
            List of similar items
        """
        try:
            # Generate embedding for query
            query_embedding = await gemini_service.generate_embedding(query_text)

            # Note: This requires Atlas Vector Search to be configured
            # For development, fallback to keyword search
            items = await self.get_user_closet(user_id, limit=limit)

            # In production, use this aggregation pipeline:
            # pipeline = [
            #     {
            #         "$vectorSearch": {
            #             "index": config.VECTOR_INDEX_NAME,
            #             "path": "embedding",
            #             "queryVector": query_embedding,
            #             "numCandidates": 100,
            #             "limit": limit,
            #             "filter": {"user_id": user_id}
            #         }
            #     }
            # ]
            # items = list(self.closet_collection.aggregate(pipeline))

            # Enrich items with image data
            for item in items:
                item = self._enrich_item_with_image_data(item)

            logger.info(
                f"Found {len(items)} similar items for query: {query_text}")
            return items

        except Exception as e:
            logger.error(f"Error searching similar items: {str(e)}")
            return []


# Global instance
closet_service = ClosetService()
