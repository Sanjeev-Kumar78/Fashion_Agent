"""
GridFS Service for MongoDB image storage
Handles image storage, retrieval, and deletion using MongoDB GridFS
"""
import io
import logging
from typing import Optional, Dict, Any
from datetime import datetime
import gridfs
from bson import ObjectId
from PIL import Image

from config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GridFSService:
    """Service for managing images in MongoDB GridFS"""

    def __init__(self, db):
        """
        Initialize GridFS service

        Args:
            db: MongoDB database instance
        """
        self.db = db
        self.fs = gridfs.GridFS(db)
        logger.info("GridFS service initialized")

    async def store_image(
        self,
        image_data: bytes,
        filename: str,
        user_id: str,
        item_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Store an image in GridFS

        Args:
            image_data: Raw image bytes
            filename: Original filename
            user_id: User identifier
            item_id: Item identifier
            metadata: Additional metadata to store

        Returns:
            GridFS file_id as string
        """
        try:
            # Compress and resize image
            image = Image.open(io.BytesIO(image_data))

            # Resize if larger than max size
            if image.size[0] > config.IMAGE_MAX_SIZE[0] or image.size[1] > config.IMAGE_MAX_SIZE[1]:
                image.thumbnail(config.IMAGE_MAX_SIZE,
                                Image.Resampling.LANCZOS)
                logger.info(
                    f"Resized image from original size to {image.size}")

            # Convert to RGB if necessary (for JPEG compatibility)
            if image.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                if image.mode == 'P':
                    image = image.convert('RGBA')
                background.paste(image, mask=image.split()
                                 [-1] if len(image.split()) > 3 else None)
                image = background

            # Save to bytes with compression
            output = io.BytesIO()
            image.save(output, format='JPEG',
                       quality=config.IMAGE_QUALITY, optimize=True)
            compressed_data = output.getvalue()

            # Prepare metadata
            file_metadata = {
                'user_id': user_id,
                'item_id': item_id,
                'original_filename': filename,
                'content_type': 'image/jpeg',
                'uploaded_at': datetime.utcnow(),
                'size_bytes': len(compressed_data),
                'dimensions': {
                    'width': image.size[0],
                    'height': image.size[1]
                }
            }

            # Add custom metadata if provided
            if metadata:
                file_metadata.update(metadata)

            # Store in GridFS
            file_id = self.fs.put(
                compressed_data,
                filename=f"{user_id}_{item_id}_{filename}",
                content_type='image/jpeg',
                metadata=file_metadata
            )

            logger.info(
                f"Stored image in GridFS: file_id={file_id}, size={len(compressed_data)} bytes")
            return str(file_id)

        except Exception as e:
            logger.error(f"Error storing image in GridFS: {str(e)}")
            raise

    async def retrieve_image(self, file_id: str) -> Optional[bytes]:
        """
        Retrieve an image from GridFS

        Args:
            file_id: GridFS file identifier

        Returns:
            Image bytes or None if not found
        """
        try:
            obj_id = ObjectId(file_id)
            grid_out = self.fs.get(obj_id)
            image_data = grid_out.read()
            logger.info(
                f"Retrieved image from GridFS: file_id={file_id}, size={len(image_data)} bytes")
            return image_data

        except gridfs.errors.NoFile:
            logger.warning(f"Image not found in GridFS: file_id={file_id}")
            return None
        except Exception as e:
            logger.error(f"Error retrieving image from GridFS: {str(e)}")
            raise

    async def get_image_metadata(self, file_id: str) -> Optional[Dict[str, Any]]:
        """
        Get metadata for an image

        Args:
            file_id: GridFS file identifier

        Returns:
            Metadata dictionary or None if not found
        """
        try:
            obj_id = ObjectId(file_id)
            grid_out = self.fs.get(obj_id)

            metadata = {
                'file_id': str(grid_out._id),
                'filename': grid_out.filename,
                'content_type': grid_out.content_type,
                'length': grid_out.length,
                'upload_date': grid_out.upload_date,
                'metadata': grid_out.metadata
            }

            return metadata

        except gridfs.errors.NoFile:
            logger.warning(f"Image metadata not found: file_id={file_id}")
            return None
        except Exception as e:
            logger.error(f"Error getting image metadata: {str(e)}")
            raise

    async def delete_image(self, file_id: str) -> bool:
        """
        Delete an image from GridFS

        Args:
            file_id: GridFS file identifier

        Returns:
            True if deleted, False if not found
        """
        try:
            obj_id = ObjectId(file_id)
            self.fs.delete(obj_id)
            logger.info(f"Deleted image from GridFS: file_id={file_id}")
            return True

        except gridfs.errors.NoFile:
            logger.warning(f"Image not found for deletion: file_id={file_id}")
            return False
        except Exception as e:
            logger.error(f"Error deleting image from GridFS: {str(e)}")
            raise

    async def delete_user_images(self, user_id: str) -> int:
        """
        Delete all images for a user

        Args:
            user_id: User identifier

        Returns:
            Number of images deleted
        """
        try:
            count = 0
            # Find all files for this user
            for grid_file in self.fs.find({'metadata.user_id': user_id}):
                self.fs.delete(grid_file._id)
                count += 1

            logger.info(f"Deleted {count} images for user: {user_id}")
            return count

        except Exception as e:
            logger.error(f"Error deleting user images: {str(e)}")
            raise

    async def delete_item_image(self, user_id: str, item_id: str) -> bool:
        """
        Delete image for a specific closet item

        Args:
            user_id: User identifier
            item_id: Item identifier

        Returns:
            True if deleted, False if not found
        """
        try:
            # Find file by user_id and item_id
            grid_file = self.fs.find_one({
                'metadata.user_id': user_id,
                'metadata.item_id': item_id
            })

            if grid_file:
                self.fs.delete(grid_file._id)
                logger.info(
                    f"Deleted item image: user={user_id}, item={item_id}")
                return True
            else:
                logger.warning(
                    f"Item image not found: user={user_id}, item={item_id}")
                return False

        except Exception as e:
            logger.error(f"Error deleting item image: {str(e)}")
            raise

    def get_image_url(self, file_id: str, base_url: str = "") -> str:
        """
        Generate URL for retrieving an image

        Args:
            file_id: GridFS file identifier
            base_url: Base URL for the API (optional)

        Returns:
            URL string for image retrieval
        """
        return f"{base_url}/api/images/{file_id}"

    async def get_storage_stats(self) -> Dict[str, Any]:
        """
        Get storage statistics

        Returns:
            Dictionary with storage stats
        """
        try:
            # Count files and total size
            total_files = 0
            total_size = 0

            for grid_file in self.fs.find():
                total_files += 1
                total_size += grid_file.length

            stats = {
                'total_files': total_files,
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2)
            }

            logger.info(f"GridFS storage stats: {stats}")
            return stats

        except Exception as e:
            logger.error(f"Error getting storage stats: {str(e)}")
            raise
