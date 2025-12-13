"""
Gemini AI Service for image analysis, embeddings, and text generation
Uses the new google-genai library (v1.55.0+)
"""
import json
import base64
from typing import List, Dict, Any, Optional
from google import genai
from google.genai import types
from PIL import Image
import io
import logging

from config import config
from models import TrendVariable

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GeminiService:
    """Service for interacting with Google Gemini API using new google-genai library"""

    def __init__(self):
        """Initialize Gemini service with API key"""
        if not config.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is not set in environment")

        # Initialize client with API key
        self.client = genai.Client(api_key=config.GOOGLE_API_KEY)
        self.vision_model = config.GEMINI_VISION_MODEL
        self.text_model = config.GEMINI_MODEL
        self.embedding_model = config.GEMINI_EMBEDDING_MODEL

        logger.info(
            f"Gemini service initialized with models: vision={self.vision_model}, text={self.text_model}, embedding={self.embedding_model}")

    async def analyze_clothing_item(self, image_data: bytes) -> Dict[str, Any]:
        """
        Analyze a clothing item image using Gemini Vision

        Args:
            image_data: Image bytes

        Returns:
            Dictionary with clothing metadata
        """
        try:
            # Convert bytes to PIL Image for processing
            image = Image.open(io.BytesIO(image_data))

            prompt = """Analyze this clothing item in detail. Return a JSON object with the following structure:
{
  "category": "Top/Bottom/Outerwear/Shoes/Accessories",
  "color": "Primary color name",
  "material": "Material type (e.g., Cotton, Wool, Denim, Leather, Synthetic)",
  "pattern": "Pattern type (e.g., Solid, Striped, Floral, Plaid, Graphic)",
  "fit": "Fit type (e.g., Slim, Regular, Oversized, Relaxed, Fitted)",
  "style": "Style aesthetic (e.g., Casual, Formal, Streetwear, Minimalist, Vintage)",
  "occasion": ["List of suitable occasions: Casual, Formal, Sport, Party, Work, etc."],
  "season": ["Suitable seasons: Spring, Summer, Fall, Winter"],
  "description": "Brief description of the item"
}

Be precise and detailed. Return ONLY the JSON object, no additional text."""

            # Create Part from bytes for image input
            image_part = types.Part.from_bytes(
                data=image_data,
                mime_type='image/jpeg'
            )

            # Generate content with vision model
            response = self.client.models.generate_content(
                model=self.vision_model,
                contents=[prompt, image_part],
                config=types.GenerateContentConfig(
                    temperature=0.2,  # Low temperature for more consistent JSON
                    response_mime_type='application/json'
                )
            )

            # Parse JSON response
            metadata = json.loads(response.text)
            logger.info(
                f"Successfully analyzed clothing item: {metadata.get('category')}")
            return metadata

        except Exception as e:
            logger.error(f"Error analyzing clothing item: {str(e)}")
            raise

    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate vector embedding for text using Gemini Embedding model

        Args:
            text: Text to embed

        Returns:
            Vector embedding as list of floats
        """
        try:
            response = self.client.models.embed_content(
                model=self.embedding_model,
                contents=text
            )

            # Extract embedding from response
            embedding = response.embeddings[0].values
            logger.info(
                f"Generated embedding with {len(embedding)} dimensions")
            return embedding

        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            raise

    async def analyze_fashion_trends(self, images: List[bytes], keywords: List[str]) -> Dict[str, Any]:
        """
        Analyze fashion trends from images and keywords

        Args:
            images: List of trend images as bytes
            keywords: List of trending keywords

        Returns:
            Dictionary with trend analysis
        """
        try:
            # Limit to 5 images to avoid token limits
            image_parts = []
            for img_data in images[:5]:
                image_part = types.Part.from_bytes(
                    data=img_data,
                    mime_type='image/jpeg'
                )
                image_parts.append(image_part)

            keyword_text = ", ".join(keywords[:20])  # Limit keywords

            prompt = f"""Analyze these fashion trend images and keywords: {keyword_text}

Extract the top {config.TOP_TREND_VARIABLES} dominant fashion variables currently trending.

Focus on these categories:
1. Color (e.g., 'Cherry Red', 'Sage Green', 'Butter Yellow')
2. Silhouette (e.g., 'Wide Leg', 'Oversized', 'Fitted', 'A-Line')
3. Aesthetic (e.g., 'Y2K', 'Quiet Luxury', 'Gorpcore', 'Dark Academia')
4. Material (e.g., 'Leather', 'Knit', 'Denim')
5. Pattern (e.g., 'Animal Print', 'Checks', 'Florals')

Return a JSON object with this structure:
{{
  "trend_variables": [
    {{
      "variable_type": "Color/Silhouette/Aesthetic/Material/Pattern",
      "value": "Specific trend value",
      "confidence": 0.0-1.0,
      "description": "Brief explanation"
    }}
  ],
  "overall_summary": "Brief summary of current fashion trends",
  "keywords": ["top", "trending", "keywords"]
}}

Return ONLY the JSON object."""

            # Combine prompt with image parts
            contents = [prompt] + image_parts

            response = self.client.models.generate_content(
                model=self.vision_model,
                contents=contents,
                config=types.GenerateContentConfig(
                    temperature=0.3,
                    response_mime_type='application/json'
                )
            )

            trend_data = json.loads(response.text)
            logger.info(
                f"Successfully analyzed fashion trends: {len(trend_data.get('trend_variables', []))} variables")
            return trend_data

        except Exception as e:
            logger.error(f"Error analyzing fashion trends: {str(e)}")
            raise

    async def analyze_indian_fashion_trends(
        self,
        context: str,
        shopping_trends: List[Dict[str, Any]],
        articles: List[Dict[str, Any]],
        keywords: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze Indian fashion market trends using text-based analysis

        Args:
            context: Formatted context with all trend data
            shopping_trends: Trending items from Indian e-commerce
            articles: Fashion articles from Indian sources
            keywords: Extracted fashion keywords

        Returns:
            Dictionary with Indian fashion trend analysis
        """
        try:
            prompt = f"""{context}

As an expert in Indian fashion market trends, analyze this data and extract the top {config.TOP_TREND_VARIABLES} dominant fashion trends.

Focus specifically on Indian fashion context:
1. **Ethnic Wear**: Traditional clothing trends (Anarkali, Kurta, Saree, Lehenga, etc.)
2. **Fusion Style**: Indo-Western combinations and contemporary adaptations
3. **Fabrics & Textiles**: Handloom, Khadi, Banarasi, Chanderi, regional textiles
4. **Embellishments**: Traditional embroidery, Mirror work, Zari, Chikankari, etc.
5. **Accessories**: Oxidized jewelry, Juttis, Kolhapuri sandals, ethnic accessories
6. **Occasions**: Wedding, Festive (Diwali/Eid), Casual, Office, Party wear
7. **Cultural Influences**: Regional styles, Bollywood influence, sustainable fashion movement
8. **Colors & Patterns**: Popular color palettes, traditional prints (Bandhani, Ikat, Block prints)

Return a JSON object with this structure:
{{
  "trend_variables": [
    {{
      "variable_type": "Ethnic Wear/Fusion Style/Fabric/Embellishment/Accessory/Occasion/Color/Pattern",
      "value": "Specific trend (e.g., 'Anarkali Suits', 'Indo-Western Fusion', 'Handloom Sarees')",
      "confidence": 0.7-0.95,
      "description": "Why this is trending in Indian market",
      "market": "Indian"
    }}
  ],
  "overall_summary": "Comprehensive summary of Indian fashion trends, including ethnic wear, fusion styles, and cultural influences",
  "keywords": ["top", "Indian", "fashion", "keywords"],
  "market": "Indian",
  "shopping_sources": ["Myntra", "AJIO", "Nykaa Fashion"],
  "article_sources": ["Vogue India", "Grazia", "Fashion News"]
}}

Return ONLY the JSON object."""

            response = self.client.models.generate_content(
                model=self.text_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.4,
                    response_mime_type='application/json',
                    max_output_tokens=2000
                )
            )

            trend_data = json.loads(response.text)

            # Ensure market is set
            trend_data['market'] = 'Indian'

            logger.info(
                f"Successfully analyzed Indian fashion trends: {len(trend_data.get('trend_variables', []))} variables"
            )
            return trend_data

        except Exception as e:
            logger.error(f"Error analyzing Indian fashion trends: {str(e)}")
            # Return empty structure on error
            return {
                "trend_variables": [],
                "overall_summary": "",
                "keywords": keywords[:config.MAX_TREND_KEYWORDS] if keywords else [],
                "market": "Indian"
            }

    async def generate_outfit_styling(
        self,
        selected_items: List[Dict[str, Any]],
        occasion: str,
        trend_context: Optional[str] = None
    ) -> str:
        """
        Generate styling advice for an outfit using selected closet items

        Args:
            selected_items: List of closet items with metadata
            occasion: The occasion for the outfit
            trend_context: Current trend context (optional)

        Returns:
            Styling advice text
        """
        try:
            # Format items for the prompt
            items_description = []
            for item in selected_items:
                meta = item.get('meta', {})
                desc = f"- {meta.get('type', 'Item')}: {meta.get('color', '')} {meta.get('fit', '')} {meta.get('material', '')}"
                items_description.append(desc)

            items_text = "\n".join(items_description)
            trend_text = f"\n\nCurrent trend context: {trend_context}" if trend_context else ""

            prompt = f"""You are an expert fashion stylist. The user wants an outfit for: {occasion}

Here are the selected items from their closet:
{items_text}
{trend_text}

**Rules:**
1. Create styling advice using ONLY the user's items listed above
2. Focus on how to combine these items effectively
3. If relevant, mention how the outfit subtly nods to current trends
4. Prioritize the user's comfort and personal style
5. Be encouraging and positive
6. Keep it concise (2-3 paragraphs)

Generate the styling advice:"""

            response = self.client.models.generate_content(
                model=self.text_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.7,  # Higher temperature for creative styling
                    max_output_tokens=500
                )
            )

            styling_advice = response.text.strip()
            logger.info(f"Generated styling advice for {occasion}")
            return styling_advice

        except Exception as e:
            logger.error(f"Error generating styling advice: {str(e)}")
            raise

    async def generate_trend_embedding(self, trend_summary: str) -> List[float]:
        """
        Generate embedding for trend summary

        Args:
            trend_summary: Text summary of trends

        Returns:
            Vector embedding
        """
        try:
            response = self.client.models.embed_content(
                model=self.embedding_model,
                contents=trend_summary
            )

            embedding = response.embeddings[0].values
            logger.info(
                f"Generated trend embedding with {len(embedding)} dimensions")
            return embedding

        except Exception as e:
            logger.error(f"Error generating trend embedding: {str(e)}")
            raise

    def list_available_models(self) -> List[str]:
        """
        List all available Gemini models

        Returns:
            List of model names
        """
        try:
            models = []
            for model in self.client.models.list():
                models.append(model.name)
            logger.info(f"Found {len(models)} available models")
            return models
        except Exception as e:
            logger.error(f"Error listing models: {str(e)}")
            return []

    def close(self):
        """Close the client connection"""
        try:
            self.client.close()
            logger.info("Gemini client closed")
        except Exception as e:
            logger.error(f"Error closing client: {str(e)}")


# Global service instance
gemini_service = GeminiService()
