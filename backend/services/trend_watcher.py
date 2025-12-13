"""
Module A: The Trend Watcher - Public Data Ingestion and Analysis
Frequency: Weekly/Monthly Background Job
"""
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any
import uuid
import logging
import requests
from bs4 import BeautifulSoup

from config import config
from database import db_instance
from services.gemini_service import gemini_service
from models import GlobalTrend, TrendVariable
from utils.trend_scrapers import (
    GoogleFashionScraper,
    PinterestManualScraper,
    FashionRetailerScraper,
    collect_all_trend_data
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrendWatcher:
    """Service for monitoring and analyzing fashion trends from public sources"""

    def __init__(self):
        self.trends_collection = db_instance.get_collection(
            config.COLLECTION_GLOBAL_TRENDS)
        self.google_scraper = GoogleFashionScraper()

    async def collect_google_trends_data(self) -> List[str]:
        """
        Collect trending fashion keywords from Google Search

        Returns:
            List of trending keywords
        """
        try:
            logger.info("Collecting fashion trends from Google Search...")
            trending_keywords = await self.google_scraper.get_trending_fashion_queries()

            if not trending_keywords:
                # Fallback to default keywords if scraping fails
                logger.warning(
                    "Google scraping returned no results, using fallback keywords")
                trending_keywords = [
                    "Wide Leg Jeans",
                    "Oversized Blazer",
                    "Cargo Pants",
                    "Platform Shoes",
                    "Minimalist Style",
                    "Earth Tones",
                    "Utility Wear",
                    "Barrel Jeans",
                    "Quiet Luxury",
                    "Maxi Skirts"
                ]

            logger.info(
                f"Collected {len(trending_keywords)} trending keywords from Google")
            return trending_keywords

        except Exception as e:
            logger.error(f"Error collecting Google trends data: {str(e)}")
            # Return fallback keywords
            return [
                "Wide Leg Jeans", "Oversized Blazer", "Cargo Pants",
                "Platform Shoes", "Minimalist Style"
            ]
        except Exception as e:
            logger.error(f"Error collecting Google Trends data: {str(e)}")
            return []

    async def scrape_pinterest_trends(self) -> List[bytes]:
        """
        Scrape trending fashion images from Pinterest

        Returns:
            List of image bytes
        """
        try:
            logger.info("Scraping Pinterest for trending fashion images...")
            images = await self.pinterest_scraper.get_trending_images(max_images=10)

            if images:
                logger.info(
                    f"Successfully scraped {len(images)} images from Pinterest")
            else:
                logger.warning("Pinterest scraping returned no images")

            return images

        except Exception as e:
            logger.error(f"Error scraping Pinterest trends: {str(e)}")
            return []

    async def scrape_fashion_retailer_trends(self) -> List[str]:
        """
        Scrape trending sections from major fashion retailers

        Returns:
            List of trending product keywords/descriptions
        """
        try:
            logger.info("Scraping fashion retailer websites...")
            retailer_trends = await self.retailer_scraper.get_all_retailer_trends()

            if not retailer_trends:
                # Fallback keywords if scraping fails
                logger.warning(
                    "Retailer scraping returned no results, using fallback")
                retailer_trends = [
                    "Relaxed Fit Denim",
                    "Statement Coats",
                    "Chunky Knits",
                    "Leather Accents",
                    "Neutral Palettes"
                ]

            logger.info(
                f"Collected {len(retailer_trends)} trends from fashion retailers")
            return retailer_trends

        except Exception as e:
            logger.error(f"Error scraping retailer trends: {str(e)}")
            return ["Relaxed Fit Denim", "Statement Coats", "Chunky Knits"]

    async def analyze_trends_with_gemini(
        self,
        trend_images: List[bytes],
        keywords: List[str]
    ) -> Dict[str, Any]:
        """
        Use Gemini to analyze collected trend data

        Args:
            trend_images: List of trend images
            keywords: List of trending keywords

        Returns:
            Analyzed trend data
        """
        try:
            if not trend_images and not keywords:
                logger.warning("No trend data to analyze")
                return {"trend_variables": [], "overall_summary": "", "keywords": []}

            # If no images, create a text-only analysis
            if not trend_images:
                # Use Gemini for text-based trend analysis
                keyword_text = ", ".join(keywords)
                trend_data = {
                    "trend_variables": [],
                    "overall_summary": f"Trending keywords: {keyword_text}",
                    "keywords": keywords[:config.MAX_TREND_KEYWORDS]
                }

                # Generate trend variables from keywords using pattern matching
                # In production, you'd use Gemini's text model here
                color_keywords = ["earth tones",
                                  "neutral", "sage", "butter", "cherry"]
                silhouette_keywords = [
                    "wide leg", "oversized", "fitted", "relaxed", "barrel"]
                aesthetic_keywords = ["quiet luxury",
                                      "minimalist", "utility", "gorpcore"]

                for keyword in keywords[:config.TOP_TREND_VARIABLES]:
                    keyword_lower = keyword.lower()
                    variable_type = "Aesthetic"

                    if any(color in keyword_lower for color in color_keywords):
                        variable_type = "Color"
                    elif any(sil in keyword_lower for sil in silhouette_keywords):
                        variable_type = "Silhouette"
                    elif any(aes in keyword_lower for aes in aesthetic_keywords):
                        variable_type = "Aesthetic"

                    trend_data["trend_variables"].append({
                        "variable_type": variable_type,
                        "value": keyword,
                        "confidence": 0.75,
                        "description": f"Trending: {keyword}"
                    })
            else:
                # Use Gemini Vision for image + text analysis
                trend_data = await gemini_service.analyze_fashion_trends(trend_images, keywords)

            return trend_data

        except Exception as e:
            logger.error(f"Error analyzing trends with Gemini: {str(e)}")
            return {"trend_variables": [], "overall_summary": "", "keywords": []}

    async def store_trend_document(
        self,
        trend_data: Dict[str, Any],
        sources: List[str]
    ) -> str:
        """
        Store analyzed trends in MongoDB with vector embedding

        Args:
            trend_data: Analyzed trend data from Gemini
            sources: List of data sources

        Returns:
            Trend document ID
        """
        try:
            # Generate week identifier
            now = datetime.utcnow()
            week_num = now.isocalendar()[1]
            year = now.year
            week_identifier = f"week_{week_num}_{year}"

            # Create trend summary for embedding
            trend_summary = f"{trend_data.get('overall_summary', '')} "
            trend_summary += " ".join([
                f"{tv.get('value', '')} {tv.get('description', '')}"
                for tv in trend_data.get('trend_variables', [])
            ])

            # Generate embedding
            embedding = await gemini_service.generate_trend_embedding(trend_summary)

            # Create trend document
            trend_id = f"trend_{week_identifier}_{uuid.uuid4().hex[:8]}"

            trend_doc = {
                "trend_id": trend_id,
                "week_identifier": week_identifier,
                "sources": sources,
                "keywords": trend_data.get('keywords', []),
                "trend_variables": trend_data.get('trend_variables', []),
                "overall_summary": trend_data.get('overall_summary', ''),
                "embedding": embedding,
                "created_at": now,
                # Trends expire after 30 days
                "expires_at": now + timedelta(days=30)
            }

            # Upsert (update or insert)
            self.trends_collection.update_one(
                {"week_identifier": week_identifier},
                {"$set": trend_doc},
                upsert=True
            )

            logger.info(f"Stored trend document: {trend_id}")
            return trend_id

        except Exception as e:
            logger.error(f"Error storing trend document: {str(e)}")
            raise

    async def run_trend_watcher_job(self) -> Dict[str, Any]:
        """
        Main job: Collect, analyze, and store fashion trends

        Returns:
            Job result with trend document ID
        """
        try:
            logger.info("Starting Trend Watcher job...")

            # Step 1: Data Collection
            logger.info("Step 1: Collecting trend data from multiple sources")
            google_keywords = await self.collect_google_trends_data()
            pinterest_images = await self.scrape_pinterest_trends()
            retailer_trends = await self.scrape_fashion_retailer_trends()

            # Combine all keywords
            all_keywords = list(set(google_keywords + retailer_trends))

            logger.info(
                f"Collected {len(all_keywords)} unique keywords and {len(pinterest_images)} images")

            # Step 2: Gemini Analysis
            logger.info("Step 2: Analyzing trends with Gemini")
            trend_data = await self.analyze_trends_with_gemini(pinterest_images, all_keywords)

            # Step 3: Store in MongoDB
            logger.info("Step 3: Storing trend document in MongoDB")
            sources = ["Google Trends", "Pinterest", "Fashion Retailers"]
            trend_id = await self.store_trend_document(trend_data, sources)

            result = {
                "status": "success",
                "trend_id": trend_id,
                "variables_count": len(trend_data.get('trend_variables', [])),
                "keywords_count": len(all_keywords),
                "timestamp": datetime.utcnow().isoformat()
            }

            logger.info(
                f"Trend Watcher job completed successfully: {trend_id}")
            return result

        except Exception as e:
            logger.error(f"Trend Watcher job failed: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }

    async def get_current_trends(self) -> Dict[str, Any]:
        """
        Get the most recent trend document

        Returns:
            Current trends document
        """
        try:
            trend_doc = self.trends_collection.find_one(
                {},
                sort=[("created_at", -1)]
            )

            if trend_doc:
                trend_doc['_id'] = str(trend_doc['_id'])
                return trend_doc

            return None

        except Exception as e:
            logger.error(f"Error getting current trends: {str(e)}")
            return None


# Global instance
trend_watcher = TrendWatcher()
