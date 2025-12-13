# Trend Data Collection Guide

## Overview

The Fashion Agent collects real-time fashion trend data from multiple sources:

- **Google Search**: Trending fashion keywords and topics
- **Pinterest**: Visual trend images (manual scraping)
- **Fashion Retailers**: Zara, H&M trending sections

This data is analyzed by Google Gemini AI and stored in MongoDB for the recommendation engine.

---

## Quick Start

### 1. Initialize Trend Data (First Time)

```bash
cd backend
uv run python initialize_trends.py
```

This will:

1. ✅ Scrape Google Search for trending keywords
2. ✅ Scrape Pinterest for fashion images
3. ✅ Scrape retailer websites (Zara, H&M)
4. ✅ Analyze with Gemini AI
5. ✅ Store in MongoDB with embeddings

**Expected output:**

```
📊 STEP 1: Collecting trend data from multiple sources...
✅ Data Collection Complete!
   - Google Keywords: 15
   - Pinterest Images: 8
   - Retailer Trends: 12
   - Total Unique Keywords: 27

🤖 STEP 2: Analyzing trends with Google Gemini AI...
✅ Trend Analysis Complete!
   - Trend ID: trend_week_50_2025_abc123
   - Trend Variables: 10
   - Keywords Analyzed: 27

✅ INITIALIZATION COMPLETE!
```

---

## Data Collection Sources

### 1. Google Search Scraper

**What it does:**

- Searches Google for fashion-related queries
- Extracts trending keywords from search results
- Pattern-matches fashion terms (e.g., "wide leg jeans", "oversized blazer")

**Queries searched:**

- "fashion trends 2025"
- "trending clothes 2025"
- "what's in style right now"
- "latest fashion trends women"
- "street style trends 2025"
- "fashion week trends"

**Example output:**

```python
[
    "Wide Leg Jeans",
    "Oversized Blazer",
    "Cargo Pants",
    "Platform Shoes",
    "Minimalist Style",
    "Earth Tones",
    "Quiet Luxury",
    "Barrel Jeans",
    "Maxi Skirts",
    ...
]
```

**Implementation:** `backend/utils/trend_scrapers.py::GoogleFashionScraper`

---

### 2. Pinterest Manual Scraper

**What it does:**

- Scrapes Pinterest for trending fashion images
- Downloads images from trending pins
- Supports RSS feeds and search queries

**Search queries:**

- "fashion trends 2025"
- "trending outfits"
- "street style fashion"
- "latest fashion"
- "fashion inspiration"

**Features:**

- Requests higher resolution images (736x)
- Rate limiting to avoid blocks
- Handles errors gracefully
- Downloads up to 10 images

**Example output:**

```python
[
    b'\xff\xd8\xff\xe0...',  # JPEG image bytes
    b'\xff\xd8\xff\xe0...',  # JPEG image bytes
    ...
]
```

**Implementation:** `backend/utils/trend_scrapers.py::PinterestManualScraper`

---

### 3. Fashion Retailer Scraper

**What it does:**

- Scrapes trending sections from major retailers
- Extracts product keywords and descriptions

**Supported retailers:**

- **Zara** (https://www.zara.com)
- **H&M** (https://www2.hm.com)

**Example output:**

```python
[
    "Relaxed Fit Denim",
    "Statement Coats",
    "Chunky Knits",
    "Leather Accents",
    "Neutral Palettes",
    ...
]
```

**Implementation:** `backend/utils/trend_scrapers.py::FashionRetailerScraper`

---

## How It Works

### Data Collection Flow

```
┌─────────────────────────────────────────────────────────────┐
│ 1. DATA COLLECTION (Parallel)                               │
├─────────────────────────────────────────────────────────────┤
│   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│   │ Google       │  │ Pinterest    │  │ Retailers    │     │
│   │ Search       │  │ Scraping     │  │ Scraping     │     │
│   └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│          │                 │                 │              │
│     Keywords           Images           Keywords            │
└──────────┴─────────────────┴─────────────────┴──────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. DATA AGGREGATION                                          │
├─────────────────────────────────────────────────────────────┤
│  - Combine all keywords (deduplicated)                      │
│  - Collect all images                                        │
│  - Total: 20-30 keywords, 5-10 images                       │
└──────────────────────────────────────┬──────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. AI ANALYSIS (Google Gemini)                              │
├─────────────────────────────────────────────────────────────┤
│  - Multi-modal analysis (images + text)                     │
│  - Extract trend variables:                                 │
│    * Colors (e.g., "Earth Tones", "Pastels")               │
│    * Silhouettes (e.g., "Wide Leg", "Oversized")           │
│    * Aesthetics (e.g., "Quiet Luxury", "Gorpcore")         │
│  - Generate trend summary                                    │
│  - Create trend embedding (768 dimensions)                  │
└──────────────────────────────────────┬──────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. STORAGE (MongoDB)                                         │
├─────────────────────────────────────────────────────────────┤
│  Collection: global_trends                                   │
│  {                                                           │
│    "week_identifier": "week_50_2025",                       │
│    "keywords": [...],                                        │
│    "trend_variables": [...],                                 │
│    "overall_summary": "...",                                 │
│    "embedding": [768 dimensions],                            │
│    "sources": ["Google", "Pinterest", "Retailers"]          │
│  }                                                           │
└─────────────────────────────────────────────────────────────┘
```

---

## Usage Examples

### Initialize Trends (First Time)

```bash
cd backend
uv run python initialize_trends.py
```

### Test Scrapers Only (No Database)

```bash
uv run python initialize_trends.py --test
```

This is useful for:

- Testing scraping logic
- Checking if websites are accessible
- Debugging without affecting database

### Update Trends via API

```bash
# Start backend
uv run uvicorn app:app --reload

# Trigger trend update
curl -X POST http://localhost:8000/api/trends/update
```

### Get Current Trends

```bash
curl http://localhost:8000/api/trends/current
```

**Response:**

```json
{
  "trend_id": "trend_week_50_2025_abc123",
  "week_identifier": "week_50_2025",
  "keywords": [
    "Wide Leg Jeans",
    "Oversized Blazer",
    ...
  ],
  "trend_variables": [
    {
      "variable_type": "Silhouette",
      "value": "Wide Leg",
      "confidence": 0.85,
      "description": "Wide-leg silhouettes are trending..."
    },
    ...
  ],
  "overall_summary": "Current fashion trends emphasize...",
  "sources": ["Google Search", "Pinterest", "Fashion Retailers"],
  "created_at": "2025-12-13T10:30:00Z"
}
```

---

## Scraper Configuration

### Rate Limiting

All scrapers implement rate limiting to avoid getting blocked:

```python
# Between requests
await asyncio.sleep(1-2)  # 1-2 seconds

# Between searches
await asyncio.sleep(2-3)  # 2-3 seconds
```

### User Agents

Scrapers use realistic browser user agents:

```python
'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...'
```

### Timeouts

All requests have timeouts to prevent hanging:

```python
requests.get(url, timeout=10)  # 10 second timeout
```

---

## Error Handling & Fallbacks

### Graceful Degradation

If scraping fails, the system uses fallback data:

```python
# If Google scraping fails
fallback_keywords = [
    "Wide Leg Jeans",
    "Oversized Blazer",
    "Cargo Pants",
    ...
]

# If Pinterest scraping fails
images = []  # Continue without images

# If retailers fail
fallback_trends = [
    "Relaxed Fit Denim",
    "Statement Coats",
    ...
]
```

### Error Logging

All errors are logged with details:

```python
logger.error(f"Error scraping Pinterest: {e}")
logger.warning("Pinterest scraping returned no images")
```

---

## Scheduling Automatic Updates

### Option 1: APScheduler (Recommended)

Add to `app.py`:

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler

scheduler = AsyncIOScheduler()

# Run every Sunday at midnight
scheduler.add_job(
    trend_watcher.run_trend_watcher_job,
    'cron',
    day_of_week='sun',
    hour=0,
    minute=0
)

scheduler.start()
```

### Option 2: Cron Job

Create `update_trends.sh`:

```bash
#!/bin/bash
cd /path/to/Fashion_Agent/backend
uv run python initialize_trends.py
```

Add to crontab:

```bash
# Run every Sunday at midnight
0 0 * * 0 /path/to/update_trends.sh
```

### Option 3: Manual API Call

```bash
# Via curl
curl -X POST http://localhost:8000/api/trends/update

# Via Python
import requests
response = requests.post('http://localhost:8000/api/trends/update')
```

---

## Troubleshooting

### Issue: "No keywords collected from Google"

**Causes:**

- Rate limiting / IP blocked
- Google changed HTML structure
- Network issues

**Solutions:**

1. Check internet connection
2. Try again after 1-2 hours (rate limit reset)
3. Use fallback keywords (automatically enabled)
4. Consider using Google Trends API with pytrends

### Issue: "Pinterest scraping returned no images"

**Causes:**

- Pinterest blocking automated requests
- Changed HTML structure
- Rate limiting

**Solutions:**

1. Pinterest scraping is optional (system works without images)
2. Use Pinterest API (requires developer account)
3. Manually download images and place in `backend/trend_images/`
4. Use stock photo APIs (Unsplash, Pexels)

### Issue: "Retailer scraping failed"

**Causes:**

- Website blocking scrapers
- Changed HTML structure
- Cloudflare protection

**Solutions:**

1. Retailer scraping is supplementary
2. Use official APIs if available
3. Focus on Google Search (most reliable)
4. Add more fallback keywords

### Issue: "Gemini API quota exceeded"

**Causes:**

- Too many requests
- API quota limit reached

**Solutions:**

1. Check Google AI Studio quota: https://aistudio.google.com/
2. Wait for quota reset (usually daily)
3. Upgrade to paid tier if needed
4. Reduce frequency of trend updates

---

## Data Quality Tips

### 1. Diverse Sources

- Combine multiple sources for better coverage
- Google Search: keywords
- Pinterest: visual trends
- Retailers: commercial trends

### 2. Regular Updates

- Update weekly for current trends
- Monthly for seasonal changes
- Quarterly for major fashion shifts

### 3. Quality over Quantity

- 10-15 high-quality keywords > 50 generic terms
- 5-10 representative images > 100 random images

### 4. Validation

- Check trend variables make sense
- Verify keywords are fashion-related
- Review AI-generated summaries

---

## Advanced: Custom Scrapers

### Add a New Source

1. Create scraper class in `utils/trend_scrapers.py`:

```python
class CustomFashionScraper:
    async def scrape_trends(self) -> List[str]:
        # Your scraping logic
        return keywords
```

2. Add to `collect_all_trend_data()`:

```python
custom_scraper = CustomFashionScraper()
custom_trends = await custom_scraper.scrape_trends()
all_keywords.extend(custom_trends)
```

3. Update `trend_watcher.py` to use new scraper

### Add Pinterest API Support

Replace manual scraping with official API:

```python
from pinterest import Pinterest

class PinterestAPIScraper:
    def __init__(self, api_key: str):
        self.client = Pinterest(api_key=api_key)

    async def get_trending_pins(self) -> List[Dict]:
        # Use official API
        return pins
```

### Add Google Trends API

Use `pytrends` for official data:

```python
from pytrends.request import TrendReq

pytrends = TrendReq(hl='en-US', tz=360)
pytrends.build_payload(['fashion'], timeframe='now 7-d')
trending = pytrends.trending_searches(pn='united_states')
```

---

## API Endpoints

### POST /api/trends/update

Manually trigger trend collection and analysis

**Request:**

```bash
curl -X POST http://localhost:8000/api/trends/update
```

**Response:**

```json
{
  "status": "success",
  "trend_id": "trend_week_50_2025_abc123",
  "variables_count": 10,
  "keywords_count": 27,
  "timestamp": "2025-12-13T10:30:00Z"
}
```

### GET /api/trends/current

Get the most recent trend analysis

**Request:**

```bash
curl http://localhost:8000/api/trends/current
```

**Response:**

```json
{
  "trend_id": "...",
  "week_identifier": "week_50_2025",
  "keywords": [...],
  "trend_variables": [...],
  "overall_summary": "...",
  "sources": [...],
  "created_at": "..."
}
```

---

## Summary

✅ **Implemented Features:**

- Google Search scraping for trending keywords
- Pinterest manual scraping for fashion images
- Fashion retailer scraping (Zara, H&M)
- Parallel data collection for efficiency
- Error handling with fallbacks
- Rate limiting to avoid blocks
- Gemini AI analysis of trends
- MongoDB storage with embeddings

✅ **Ready to Use:**

```bash
# Initialize trends
cd backend
uv run python initialize_trends.py

# Start backend
uv run uvicorn app:app --reload

# View trends
curl http://localhost:8000/api/trends/current
```

✅ **Automatic Updates:**

- Weekly trend refresh recommended
- Can be scheduled via cron or APScheduler
- Manual API trigger available

📚 **Files Created:**

- `backend/utils/trend_scrapers.py` - Scraping implementations
- `backend/initialize_trends.py` - Initialization script
- `backend/services/trend_watcher.py` - Updated to use scrapers

Your trend data collection system is now fully functional! 🎉
