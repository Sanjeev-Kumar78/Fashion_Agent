# 📚 CAFE API Quick Reference

## Base URL

```
http://localhost:8000
```

## Common Parameters

- `user_id`: User identifier (string, required for most endpoints)
- All responses return JSON

---

## 🏠 System Endpoints

### Health Check

```http
GET /health
```

**Response:**

```json
{
  "status": "healthy",
  "database": "connected"
}
```

---

## 👔 Closet Management

### 1. Upload Item

```http
POST /api/closet/items?user_id={user_id}
Content-Type: multipart/form-data

file: (binary)
```

**Example (PowerShell):**

```powershell
curl -X POST "http://localhost:8000/api/closet/items?user_id=demo_user" -F "file=@C:\path\to\shirt.jpg"
```

**Response:**

```json
{
  "status": "success",
  "message": "Item added to closet",
  "item": {
    "item_id": "item_demo_user_abc123",
    "meta": {
      "type": "Top",
      "color": "Navy Blue",
      "material": "Cotton",
      "fit": "Slim"
    },
    "current_trend_score": 0.0,
    "usage_stats": {
      "times_worn": 0,
      "favorite": false
    }
  }
}
```

### 2. Get All Items

```http
GET /api/closet/items?user_id={user_id}&item_type={type}&occasion={occasion}&limit={n}
```

**Parameters:**

- `item_type` (optional): Top, Bottom, Shoes, Outerwear, Accessories
- `occasion` (optional): Casual, Formal, Party, etc.
- `limit` (optional, default 100): Max items to return

**Example:**

```powershell
curl "http://localhost:8000/api/closet/items?user_id=demo_user&item_type=Top&limit=10"
```

**Response:**

```json
{
  "status": "success",
  "count": 10,
  "items": [...]
}
```

### 3. Get Single Item

```http
GET /api/closet/items/{item_id}?user_id={user_id}
```

### 4. Update Item Usage

```http
PATCH /api/closet/items/{item_id}?user_id={user_id}&increment_wear=true&rating=5&favorite=true
```

**Parameters:**

- `increment_wear` (optional): Increment wear count
- `rating` (optional, 1-5): User rating
- `favorite` (optional): Mark as favorite

### 5. Delete Item

```http
DELETE /api/closet/items/{item_id}?user_id={user_id}
```

### 6. Search Items

```http
GET /api/closet/search?user_id={user_id}&query={search_text}&limit={n}
```

**Example:**

```powershell
curl "http://localhost:8000/api/closet/search?user_id=demo_user&query=blue+formal+shirt"
```

### 7. Get Trending Items

```http
GET /api/closet/trending?user_id={user_id}&min_score=0.6&limit=20
```

**Parameters:**

- `min_score` (optional, 0-1): Minimum trend score threshold

### 8. Get Closet Statistics

```http
GET /api/stats/closet?user_id={user_id}
```

**Response:**

```json
{
  "status": "success",
  "total_items": 45,
  "items_by_category": [
    {"_id": "Top", "count": 15},
    {"_id": "Bottom", "count": 12},
    {"_id": "Shoes", "count": 8}
  ],
  "most_worn": [...],
  "favorites_count": 7
}
```

---

## 📈 Trend Management

### 1. Trigger Trend Update

```http
POST /api/trends/update
```

**What it does:**

- Collects trending keywords from Google Trends
- Scrapes fashion retailer data
- Analyzes with Gemini AI
- Generates trend embeddings
- Stores in `global_trends` collection

**Response:**

```json
{
  "status": "success",
  "trend_id": "trend_week_50_2023_abc123",
  "variables_count": 5,
  "keywords_count": 15,
  "timestamp": "2023-12-13T10:30:00Z"
}
```

### 2. Get Current Trends

```http
GET /api/trends/current
```

**Response:**

```json
{
  "status": "success",
  "trends": {
    "week_identifier": "week_50_2023",
    "sources": ["Google Trends", "Pinterest"],
    "keywords": ["Wide Leg", "Cargo", "Earth Tones"],
    "trend_variables": [
      {
        "variable_type": "Silhouette",
        "value": "Wide Leg",
        "confidence": 0.92
      }
    ],
    "overall_summary": "Relaxed fits and earth tones dominating"
  }
}
```

### 3. Update Trend Scores

```http
POST /api/trends/score/update?user_id={user_id}
```

**What it does:**

- Calculates cosine similarity between user items and current trends
- Updates `current_trend_score` for each item
- Returns items with high trend affinity

**Parameters:**

- Omit `user_id` to update ALL users (global update)
- Include `user_id` to update single user

**Response:**

```json
{
  "status": "success",
  "user_id": "demo_user",
  "updated_count": 25,
  "high_score_items": [
    {
      "item_id": "item_001",
      "score": 0.85
    }
  ],
  "trend_week": "week_50_2023"
}
```

---

## 🎨 Outfit Recommendations (⭐ Main Feature)

### 1. Generate Outfit

```http
POST /api/recommendations/outfit?user_id={user_id}&occasion={occasion}&categories={cat1}&categories={cat2}
```

**Parameters:**

- `occasion` (required): Brunch, Work, Party, Casual, Formal, Date Night, Gym, Travel, Wedding, Interview
- `categories` (optional): Top, Bottom, Shoes, Outerwear, Accessories

**Example:**

```powershell
curl -X POST "http://localhost:8000/api/recommendations/outfit?user_id=demo_user&occasion=Brunch"
```

**Response:**

```json
{
  "status": "success",
  "occasion": "Brunch",
  "items": [
    {
      "item_id": "item_001",
      "meta": {
        "type": "Top",
        "color": "White",
        "fit": "Regular"
      },
      "recommendation_score": 0.87,
      "score_components": {
        "user_preference": 0.8,
        "trend_affinity": 0.75,
        "last_worn_decay": 1.0
      }
    },
    {
      "item_id": "item_002",
      "meta": {
        "type": "Bottom",
        "color": "Navy Blue",
        "fit": "Slim"
      },
      "recommendation_score": 0.82
    }
  ],
  "styling_advice": "Here's a look for brunch. I've paired your White Regular Tee with your Navy Blue Slim Jeans. This creates a relaxed but polished look that's perfect for a casual brunch setting...",
  "trend_context": "Current trends: Wide Leg, Earth Tones, Relaxed Fits",
  "confidence_score": 0.85,
  "created_at": "2023-12-13T11:00:00Z"
}
```

### 2. Get Alternative Items

```http
GET /api/recommendations/alternatives/{item_id}?user_id={user_id}&limit=5
```

**What it does:**

- Finds alternative items of same category
- Ranked by recommendation score
- Useful for "try something else" feature

**Response:**

```json
{
  "status": "success",
  "item_id": "item_001",
  "alternatives": [...]
}
```

### 3. Get Outfit History

```http
GET /api/recommendations/history?user_id={user_id}&limit=20
```

**What it does:**

- Groups items by wear date
- Shows recently worn outfit combinations

**Response:**

```json
{
  "status": "success",
  "count": 10,
  "history": [
    {
      "date": "2023-12-12",
      "items": [...],
      "item_count": 3
    }
  ]
}
```

---

## 🔄 Typical Workflow

### Initial Setup

```powershell
# 1. Upload items to closet
curl -X POST "http://localhost:8000/api/closet/items?user_id=demo_user" -F "file=@shirt1.jpg"
curl -X POST "http://localhost:8000/api/closet/items?user_id=demo_user" -F "file=@pants1.jpg"
curl -X POST "http://localhost:8000/api/closet/items?user_id=demo_user" -F "file=@shoes1.jpg"

# 2. Run trend analysis (once)
curl -X POST "http://localhost:8000/api/trends/update"

# 3. Update trend scores for user
curl -X POST "http://localhost:8000/api/trends/score/update?user_id=demo_user"
```

### Daily Usage

```powershell
# Get outfit recommendation
curl -X POST "http://localhost:8000/api/recommendations/outfit?user_id=demo_user&occasion=Work"

# Mark items as worn
curl -X PATCH "http://localhost:8000/api/closet/items/item_001?user_id=demo_user&increment_wear=true"
```

### Weekly Maintenance

```powershell
# Update trends (Sunday 3 AM)
curl -X POST "http://localhost:8000/api/trends/update"

# Update all users' trend scores
curl -X POST "http://localhost:8000/api/trends/score/update"
```

---

## 🛠️ Testing with Postman

### Import Collection

Create `CAFE.postman_collection.json`:

```json
{
  "info": {
    "name": "CAFE API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "variable": [
    {
      "key": "base_url",
      "value": "http://localhost:8000"
    },
    {
      "key": "user_id",
      "value": "demo_user"
    }
  ]
}
```

Import into Postman and use `{{base_url}}` and `{{user_id}}` variables.

---

## 🔐 Error Responses

### 400 Bad Request

```json
{
  "detail": "Image file too large (max 10MB)"
}
```

### 404 Not Found

```json
{
  "detail": "Item not found"
}
```

### 500 Internal Server Error

```json
{
  "detail": "Error analyzing clothing item: ..."
}
```

---

## 📊 Response Times (Expected)

| Endpoint              | Average | Notes                              |
| --------------------- | ------- | ---------------------------------- |
| Upload Item           | 5-10s   | Gemini vision analysis + embedding |
| Get Items             | <100ms  | Direct MongoDB query               |
| Trend Update          | 30-60s  | Multiple API calls + AI analysis   |
| Score Update          | 2-5s    | Vector similarity calculation      |
| Outfit Recommendation | 3-8s    | Ranking + Gemini styling advice    |

---

## 💡 Pro Tips

1. **Batch uploads:** Upload multiple items before running trend updates
2. **Cache trends:** Current trends change weekly, cache for 24 hours
3. **Parallel requests:** Use async/await for multiple uploads
4. **Image optimization:** Compress images before upload (< 2MB ideal)
5. **Pagination:** Use `limit` parameter for large closets

---

For interactive API documentation, visit:
**http://localhost:8000/docs** (Swagger UI)
