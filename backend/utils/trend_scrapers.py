"""
Trend Data Collection Utilities
Google Search scraping and Pinterest manual scraping for fashion trends
"""
import asyncio
import re
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import time
from urllib.parse import quote_plus, urljoin
from io import BytesIO

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GoogleFashionScraper:
    """Scrape fashion trend data from Google Search results"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }

    async def search_fashion_trends(self, query: str = "fashion trends 2025") -> List[Dict[str, Any]]:
        """
        Search Google for fashion trends and extract keywords

        Args:
            query: Search query string

        Returns:
            List of trend data dictionaries
        """
        try:
            search_url = f"https://www.google.com/search?q={quote_plus(query)}"

            response = requests.get(
                search_url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            trends = []

            # Extract from search snippets
            search_results = soup.find_all('div', class_='g')

            for result in search_results[:10]:  # Top 10 results
                try:
                    # Get title
                    title_elem = result.find('h3')
                    title = title_elem.text if title_elem else ""

                    # Get snippet
                    snippet_elem = result.find(
                        'div', class_=['VwiC3b', 'lyLwlc'])
                    snippet = snippet_elem.text if snippet_elem else ""

                    # Get link
                    link_elem = result.find('a')
                    link = link_elem['href'] if link_elem and 'href' in link_elem.attrs else ""

                    if title or snippet:
                        trends.append({
                            'title': title,
                            'snippet': snippet,
                            'link': link,
                            'source': 'google_search'
                        })

                except Exception as e:
                    logger.debug(f"Error parsing search result: {e}")
                    continue

            logger.info(f"Extracted {len(trends)} trends from Google Search")
            return trends

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching Google Search results: {e}")
            return []
        except Exception as e:
            logger.error(f"Error in Google Search scraping: {e}")
            return []

    async def extract_fashion_keywords(self, trends_data: List[Dict[str, Any]]) -> List[str]:
        """
        Extract fashion-related keywords from search results

        Args:
            trends_data: List of trend dictionaries

        Returns:
            List of extracted keywords
        """
        keywords = set()

        # Fashion-related keywords patterns
        fashion_patterns = [
            r'\b(?:wide[- ]?leg|skinny|straight[- ]?leg|flared|bootcut|cargo)\s+(?:jeans|pants|trousers)\b',
            r'\b(?:oversized|fitted|cropped|longline|tailored)\s+(?:blazer|jacket|coat)\b',
            r'\b(?:maxi|mini|midi|pencil|pleated|a-line)\s+(?:skirt|dress)\b',
            r'\b(?:platform|chunky|kitten|stiletto|block)\s+(?:heels|shoes|boots)\b',
            r'\b(?:minimalist|maximalist|bohemian|preppy|gothic|streetwear|vintage)\s+(?:style|aesthetic|fashion)\b',
            r'\b(?:earth|neutral|pastel|bright|neon|jewel)\s+(?:tones|colors|palette)\b',
            r'\b(?:leather|denim|silk|cotton|wool|cashmere|linen)\s+(?:jacket|pants|dress|top)\b',
            r'\b(?:quiet luxury|gorpcore|coastal grandmother|cottagecore|dark academia|office siren|mob wife)\b',
        ]

        for trend in trends_data:
            text = f"{trend.get('title', '')} {trend.get('snippet', '')}".lower(
            )

            # Extract using patterns
            for pattern in fashion_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                keywords.update(matches)

            # Extract common fashion terms
            fashion_terms = [
                'wide leg', 'oversized', 'cargo pants', 'platform shoes', 'blazer',
                'minimalist', 'earth tones', 'barrel jeans', 'maxi skirt', 'trench coat',
                'chunky knit', 'leather jacket', 'statement sleeve', 'utility wear',
                'satin', 'velvet', 'corduroy', 'mesh', 'sheer', 'metallic',
                'monochrome', 'color blocking', 'pattern mixing', 'layering',
                'sustainable fashion', 'vintage', 'retro', 'y2k', '90s fashion'
            ]

            for term in fashion_terms:
                if term.lower() in text:
                    keywords.add(term.title())

        keyword_list = list(keywords)[:20]  # Limit to 20 keywords
        logger.info(f"Extracted {len(keyword_list)} fashion keywords")
        return keyword_list

    async def get_trending_fashion_queries(self) -> List[str]:
        """
        Get multiple trending fashion queries

        Returns:
            List of trending fashion keywords
        """
        queries = [
            "fashion trends 2025",
            "trending clothes 2025",
            "what's in style right now",
            "latest fashion trends women",
            "street style trends 2025",
            "fashion week trends"
        ]

        all_keywords = set()

        for query in queries:
            logger.info(f"Searching for: {query}")
            trends = await self.search_fashion_trends(query)
            keywords = await self.extract_fashion_keywords(trends)
            all_keywords.update(keywords)

            # Rate limiting to avoid getting blocked
            await asyncio.sleep(2)

        return list(all_keywords)


class PinterestManualScraper:
    """Manual scraping of Pinterest for fashion trend images"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Referer': 'https://www.pinterest.com/'
        }
        self.session = requests.Session()

    async def get_pinterest_rss_trends(self) -> List[Dict[str, str]]:
        """
        Get trending pins from Pinterest RSS feeds (if available)

        Returns:
            List of pin data with image URLs
        """
        try:
            # Pinterest RSS feeds for trending topics
            # Note: Pinterest has limited RSS access, may need API in production
            rss_urls = [
                "https://www.pinterest.com/ideas/fashion/919319969088/",  # Fashion ideas
                "https://www.pinterest.com/ideas/style/899851386673/",    # Style ideas
            ]

            pins = []

            for url in rss_urls:
                try:
                    response = requests.get(
                        url, headers=self.headers, timeout=10)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')

                        # Extract image URLs from Pinterest page
                        img_tags = soup.find_all(
                            'img', {'src': re.compile(r'i\.pinimg\.com')})

                        for img in img_tags[:10]:  # Limit to 10 images per feed
                            img_url = img.get('src', '')
                            alt_text = img.get('alt', '')

                            if img_url and 'pinimg.com' in img_url:
                                # Get higher resolution image URL
                                img_url = img_url.replace(
                                    '/236x/', '/736x/')  # Request larger size

                                pins.append({
                                    'url': img_url,
                                    'description': alt_text,
                                    'source': 'pinterest'
                                })

                        await asyncio.sleep(1)  # Rate limiting

                except Exception as e:
                    logger.debug(f"Error fetching Pinterest feed {url}: {e}")
                    continue

            logger.info(f"Found {len(pins)} pins from Pinterest")
            return pins

        except Exception as e:
            logger.error(f"Error getting Pinterest RSS trends: {e}")
            return []

    async def search_pinterest(self, query: str = "fashion trends 2025") -> List[Dict[str, str]]:
        """
        Search Pinterest for fashion trends

        Args:
            query: Search query

        Returns:
            List of pin data
        """
        try:
            search_url = f"https://www.pinterest.com/search/pins/?q={quote_plus(query)}"

            response = requests.get(
                search_url, headers=self.headers, timeout=10)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                pins = []

                # Pinterest uses dynamic loading, so static scraping is limited
                # Extract any visible image URLs
                img_tags = soup.find_all(
                    'img', {'src': re.compile(r'i\.pinimg\.com')})

                for img in img_tags[:15]:
                    img_url = img.get('src', '')
                    alt_text = img.get('alt', '')

                    if img_url and 'pinimg.com' in img_url:
                        img_url = img_url.replace('/236x/', '/736x/')

                        pins.append({
                            'url': img_url,
                            'description': alt_text,
                            'source': 'pinterest_search'
                        })

                logger.info(f"Found {len(pins)} pins from search: {query}")
                return pins
            else:
                logger.warning(
                    f"Pinterest search returned status {response.status_code}")
                return []

        except Exception as e:
            logger.error(f"Error searching Pinterest: {e}")
            return []

    async def download_pinterest_images(self, pins: List[Dict[str, str]], max_images: int = 10) -> List[bytes]:
        """
        Download images from Pinterest pins

        Args:
            pins: List of pin data with URLs
            max_images: Maximum number of images to download

        Returns:
            List of image bytes
        """
        images = []

        for pin in pins[:max_images]:
            try:
                img_url = pin.get('url', '')
                if not img_url:
                    continue

                response = requests.get(
                    img_url, headers=self.headers, timeout=10)

                if response.status_code == 200 and response.content:
                    images.append(response.content)
                    logger.info(f"Downloaded image from: {img_url[:50]}...")

                await asyncio.sleep(0.5)  # Rate limiting

            except Exception as e:
                logger.debug(f"Error downloading image: {e}")
                continue

        logger.info(f"Successfully downloaded {len(images)} images")
        return images

    async def get_trending_images(self, max_images: int = 10) -> List[bytes]:
        """
        Get trending fashion images from Pinterest

        Args:
            max_images: Maximum number of images to download

        Returns:
            List of image bytes
        """
        all_pins = []

        # Try RSS feeds first
        rss_pins = await self.get_pinterest_rss_trends()
        all_pins.extend(rss_pins)

        # Search for trending topics
        search_queries = [
            "fashion trends 2025",
            "trending outfits",
            "street style fashion",
            "latest fashion",
            "fashion inspiration"
        ]

        # Limit to 2 searches to avoid rate limiting
        for query in search_queries[:2]:
            pins = await self.search_pinterest(query)
            all_pins.extend(pins)
            await asyncio.sleep(2)

        # Download images
        images = await self.download_pinterest_images(all_pins, max_images)
        return images


class FashionRetailerScraper:
    """Scrape trending sections from fashion retailer websites"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        }

    async def scrape_zara_trends(self) -> List[str]:
        """Scrape trending keywords from Zara"""
        try:
            url = "https://www.zara.com/us/"
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                trends = []
                # Look for "trending" or "new" sections
                trending_sections = soup.find_all(['h2', 'h3', 'span'],
                                                  string=re.compile(r'trending|new|latest', re.IGNORECASE))

                for section in trending_sections:
                    text = section.text.strip()
                    if text and len(text) < 50:
                        trends.append(text)

                logger.info(f"Scraped {len(trends)} trends from Zara")
                return trends[:10]

            return []

        except Exception as e:
            logger.error(f"Error scraping Zara: {e}")
            return []

    async def scrape_hm_trends(self) -> List[str]:
        """Scrape trending keywords from H&M"""
        try:
            url = "https://www2.hm.com/en_us/index.html"
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                trends = []
                # Look for category or trending names
                categories = soup.find_all(['a', 'span'],
                                           string=re.compile(r'trend|style|collection', re.IGNORECASE))

                for cat in categories:
                    text = cat.text.strip()
                    if text and len(text) < 50 and text not in trends:
                        trends.append(text)

                logger.info(f"Scraped {len(trends)} trends from H&M")
                return trends[:10]

            return []

        except Exception as e:
            logger.error(f"Error scraping H&M: {e}")
            return []

    async def get_all_retailer_trends(self) -> List[str]:
        """Get trends from all retailers"""
        all_trends = []

        zara_trends = await self.scrape_zara_trends()
        all_trends.extend(zara_trends)
        await asyncio.sleep(1)

        hm_trends = await self.scrape_hm_trends()
        all_trends.extend(hm_trends)

        # Deduplicate
        unique_trends = list(set(all_trends))
        logger.info(f"Total unique retailer trends: {len(unique_trends)}")
        return unique_trends


# Convenience functions
async def collect_all_trend_data() -> Dict[str, Any]:
    """
    Collect trend data from all sources

    Returns:
        Dictionary with keywords and images
    """
    logger.info("Starting comprehensive trend data collection...")

    # Initialize scrapers
    google_scraper = GoogleFashionScraper()
    pinterest_scraper = PinterestManualScraper()
    retailer_scraper = FashionRetailerScraper()

    # Collect data in parallel
    google_keywords_task = google_scraper.get_trending_fashion_queries()
    pinterest_images_task = pinterest_scraper.get_trending_images(
        max_images=10)
    retailer_trends_task = retailer_scraper.get_all_retailer_trends()

    # Wait for all tasks
    google_keywords, pinterest_images, retailer_trends = await asyncio.gather(
        google_keywords_task,
        pinterest_images_task,
        retailer_trends_task,
        return_exceptions=True
    )

    # Handle exceptions
    if isinstance(google_keywords, Exception):
        logger.error(f"Google scraping failed: {google_keywords}")
        google_keywords = []

    if isinstance(pinterest_images, Exception):
        logger.error(f"Pinterest scraping failed: {pinterest_images}")
        pinterest_images = []

    if isinstance(retailer_trends, Exception):
        logger.error(f"Retailer scraping failed: {retailer_trends}")
        retailer_trends = []

    # Combine all keywords
    all_keywords = list(set(google_keywords + retailer_trends))

    result = {
        'keywords': all_keywords,
        'images': pinterest_images,
        'sources': {
            'google_keywords': len(google_keywords),
            'pinterest_images': len(pinterest_images),
            'retailer_trends': len(retailer_trends)
        },
        'timestamp': datetime.utcnow().isoformat()
    }

    logger.info(
        f"Trend collection complete: {len(all_keywords)} keywords, {len(pinterest_images)} images")
    return result


# Main execution function
async def main():
    """Test the scrapers"""
    result = await collect_all_trend_data()

    print("\n=== TREND DATA COLLECTION RESULTS ===")
    print(f"\nTotal Keywords: {len(result['keywords'])}")
    print(f"Keywords: {result['keywords'][:10]}")
    print(f"\nTotal Images: {len(result['images'])}")
    print(f"\nSources:")
    for source, count in result['sources'].items():
        print(f"  - {source}: {count}")


if __name__ == "__main__":
    asyncio.run(main())
