# Backend Routes & Logic Summary

## Overview

FastAPI backend with 17 REST API endpoints for the Fashion Agent application.

- **Base URL**: `http://localhost:8000`
- **Docs**: `http://localhost:8000/docs` (Swagger UI)
- **Database**: MongoDB (localhost:27017)
- **AI Models**: Google Gemini (gemini-2.5-flash, text-embedding-004)

## API Endpoints

### 1. Core Routes

#### `GET /`

- **Purpose**: API information and health status
- **Response**: API version, status, environment info
- **Authentication**: None

#### `GET /health`

- **Purpose**: Health check with database connectivity test
- **Response**: Status and database connection info
- **Used For**: Monitoring, load balancer health checks

---

### 2. Image Management

#### `GET /api/images/{file_id}`

- **Purpose**: Retrieve images from MongoDB GridFS
- **Parameters**:
  - `file_id` (path): GridFS file identifier
- **Response**: Image bytes (JPEG format)
- **Storage**: MongoDB GridFS (compressed, max 1920x1920)
- **Error Handling**: 404 if image not found

---

### 3. Closet Management (5 endpoints)

#### `POST /api/closet/items`

- **Purpose**: Upload clothing item with AI analysis
- **Parameters**:
  - `file` (multipart): Image file (max 10MB)
  - `user_id` (form): User identifier
  - `tags` (form, optional): JSON array of custom tags
- **Process**:
  1. Validate image (JPEG/PNG/WebP)
  2. Store in GridFS with compression
  3. AI analysis via Gemini (extract metadata)
  4. Generate 768-dim embedding
  5. Store in `user_closet` collection
- **Response**: Item metadata, AI analysis, image URL, item_id
- **AI Model**: gemini-2.5-flash for analysis, text-embedding-004 for embedding

#### `GET /api/closet/items`

- **Purpose**: List user's closet items with filters
- **Query Parameters**:
  - `user_id` (required): User identifier
  - `item_type` (optional): Filter by type (shirt, pants, etc.)
  - `occasion` (optional): Filter by occasion (casual, formal, etc.)
  - `limit` (optional): Max items to return (default 100, max 500)
- **Response**: Array of items with metadata
- **Sorting**: Most recent first

#### `GET /api/closet/items/{item_id}`

- **Purpose**: Get specific closet item details
- **Parameters**:
  - `item_id` (path): Item identifier
  - `user_id` (query): User identifier
- **Response**: Full item details including usage stats
- **Error**: 404 if not found

#### `PATCH /api/closet/items/{item_id}`

- **Purpose**: Update item usage statistics
- **Parameters**:
  - `item_id` (path): Item identifier
  - `user_id` (query): User identifier
  - `increment_wear` (query, optional): Increment wear count
  - `rating` (query, optional): User rating (1-5)
  - `favorite` (query, optional): Mark as favorite (boolean)
- **Use Cases**:
  - Track item usage
  - User preferences
  - Last worn date tracking
- **Response**: Success status

#### `DELETE /api/closet/items/{item_id}`

- **Purpose**: Delete item from closet
- **Parameters**:
  - `item_id` (path): Item identifier
  - `user_id` (query): User identifier
- **Process**:
  1. Delete from `user_closet` collection
  2. Delete image from GridFS
- **Response**: Success status
- **Error**: 404 if not found

---

### 4. Search (1 endpoint)

#### `GET /api/closet/search`

- **Purpose**: Semantic search across user's closet
- **Query Parameters**:
  - `user_id` (required): User identifier
  - `query` (required): Natural language search query
  - `limit` (optional): Max results (default 10, max 50)
- **Process**:
  1. Generate embedding for search query
  2. Vector similarity search in MongoDB
  3. Return closest matching items
- **Example Queries**:
  - "red summer dress"
  - "formal business attire"
  - "casual weekend outfit"
- **Requirements**: **Atlas Search Vector Index** (see setup below)
- **Response**: Ranked items by relevance

---

### 5. Trend Watcher (2 endpoints)

#### `POST /api/trends/update`

- **Purpose**: Manually trigger trend analysis job
- **Process**:
  1. Collect fashion trend images (Pinterest/stock sources)
  2. Analyze with Gemini multi-image analysis
  3. Generate trend embeddings
  4. Store in `global_trends` collection
- **Frequency**: Normally runs on schedule (weekly)
- **Response**: Trend analysis results, images processed
- **AI Model**: gemini-2.5-flash for multi-image analysis

#### `GET /api/trends/current`

- **Purpose**: Get most recent trend analysis
- **Response**:
  - Trend themes
  - Popular colors/patterns/styles
  - Week identifier
  - Created timestamp
- **Error**: 404 if no trends available
- **Used For**: Dashboard display, trend score calculation

---

### 6. Trend Scoring (2 endpoints)

#### `POST /api/trends/score/update`

- **Purpose**: Update trend affinity scores for items
- **Query Parameters**:
  - `user_id` (optional): Update specific user OR leave empty for global
- **Process**:
  1. Compare item embeddings with current trend embeddings
  2. Calculate cosine similarity
  3. Update `current_trend_score` field (0.0 to 1.0)
- **Use Cases**:
  - Highlight trending items in closet
  - Sort by trend relevance
  - Recommendation engine weighting
- **Response**: Items updated count

#### `GET /api/closet/trending`

- **Purpose**: Get user's items currently trending
- **Query Parameters**:
  - `user_id` (required): User identifier
  - `min_score` (optional): Minimum trend score (default 0.6)
  - `limit` (optional): Max items (default 20, max 100)
- **Response**: Array of high-scoring items
- **Sorting**: Highest trend score first

---

### 7. Recommendations (3 endpoints)

#### `POST /api/recommendations/outfit`

- **Purpose**: Generate complete outfit recommendation (MAIN FEATURE)
- **Query Parameters**:
  - `user_id` (required): User identifier
  - `occasion` (required): Occasion type (Brunch, Work, Party, etc.)
  - `categories` (optional): Specific item categories to include
- **Process**:
  1. Retrieve user's closet items
  2. Score items using CAFE algorithm:
     - User preference (50%): Rating, favorite status, wear history
     - Trend affinity (30%): Current trend score
     - Context (15%): Occasion matching
     - Last worn decay (5%): Prioritize unworn items
  3. Select optimal combination of items
  4. Generate styling suggestions with Gemini
- **Response**:
  - Selected items (tops, bottoms, shoes, accessories)
  - Styling tips
  - Scores breakdown
- **AI Model**: gemini-2.5-flash for styling suggestions

#### `GET /api/recommendations/alternatives/{item_id}`

- **Purpose**: Find alternative items to swap in outfit
- **Parameters**:
  - `item_id` (path): Current item to replace
  - `user_id` (query): User identifier
  - `limit` (query, optional): Max alternatives (default 5, max 20)
- **Process**:
  1. Get current item embedding
  2. Vector search for similar items
  3. Filter by same category
  4. Return ranked alternatives
- **Use Cases**:
  - Outfit variation
  - Try different styles
  - Find better-scoring alternatives

#### `GET /api/recommendations/history`

- **Purpose**: Get history of worn outfits
- **Query Parameters**:
  - `user_id` (required): User identifier
  - `limit` (optional): Max records (default 20, max 50)
- **Response**: Array of past outfit combinations with dates
- **Use Cases**:
  - Avoid repeating outfits
  - Track wear patterns
  - Outfit favorites

---

### 8. Analytics (1 endpoint)

#### `GET /api/stats/closet`

- **Purpose**: Get closet statistics and insights
- **Query Parameters**:
  - `user_id` (required): User identifier
- **Response**:
  - Total items count
  - Items by category (breakdown)
  - Most worn items (top 5)
  - Favorites count
- **Use Cases**: Dashboard, insights, gamification

---

## MongoDB Collections

### `user_closet`

**Purpose**: Store user's clothing items with embeddings

**Schema**:

```json
{
  "_id": ObjectId,
  "user_id": String,
  "item_id": String,
  "image_url": String,  // "gridfs://<file_id>"
  "embedding": Array[768],  // text-embedding-004 vector
  "meta": {
    "type": String,  // shirt, pants, dress, shoes, accessory
    "color": String,
    "pattern": String,
    "style": String,
    "occasion": String,  // casual, formal, party, workout
    "season": String,
    "brand": String
  },
  "ai_analysis": {
    "description": String,
    "key_features": Array[String],
    "styling_suggestions": Array[String]
  },
  "current_trend_score": Float,  // 0.0 to 1.0
  "usage_stats": {
    "times_worn": Integer,
    "last_worn": DateTime,
    "rating": Integer,  // 1-5
    "favorite": Boolean
  },
  "created_at": DateTime,
  "updated_at": DateTime
}
```

**Indexes**:

- `user_id` (ascending)
- `meta.type` (ascending)
- `meta.occasion` (ascending)
- `current_trend_score` (ascending)
- **Vector Index**: `embedding` (768 dimensions, cosine similarity) - **REQUIRES ATLAS**

---

### `global_trends`

**Purpose**: Store analyzed fashion trends

**Schema**:

```json
{
  "_id": ObjectId,
  "week_identifier": String,  // "2024-W15"
  "trends": {
    "themes": Array[String],
    "colors": Array[String],
    "patterns": Array[String],
    "styles": Array[String]
  },
  "trend_embedding": Array[768],
  "images_processed": Integer,
  "created_at": DateTime
}
```

**Indexes**:

- `created_at` (ascending)
- `week_identifier` (ascending, unique)

---

### `users`

**Purpose**: User profiles and preferences

**Schema**:

```json
{
  "_id": ObjectId,
  "user_id": String,
  "preferences": {
    "style": String,
    "favorite_colors": Array[String],
    "occasions": Array[String]
  },
  "created_at": DateTime,
  "last_active": DateTime
}
```

**Indexes**:

- `user_id` (ascending, unique)

---

### GridFS Collections

**Purpose**: Store compressed images

**Collections**:

- `fs.files`: File metadata (filename, length, uploadDate, metadata)
- `fs.chunks`: Binary chunks (data stored in 255KB chunks)

**Image Processing**:

- Compression: JPEG quality 85%
- Max dimensions: 1920x1920 (aspect ratio preserved)
- Color mode: RGB (converts RGBA if needed)
- Metadata: user_id, item_id stored in GridFS metadata

---

## Critical Setup Requirements

### ⚠️ Atlas Search Vector Index (REQUIRED for semantic search)

The vector search functionality requires a **MongoDB Atlas Search Index** which **CANNOT** be created via pymongo. You must create it manually:

#### Setup Steps:

1. **Go to MongoDB Atlas Dashboard**

   - Navigate to your cluster
   - Click on "Search" tab

2. **Create Search Index**

   - Click "Create Search Index"
   - Choose "JSON Editor"
   - Select database: `fashion_cafe`
   - Select collection: `user_closet`

3. **Use This Configuration**:

```json
{
  "name": "vector_index",
  "type": "vectorSearch",
  "definition": {
    "fields": [
      {
        "type": "vector",
        "path": "embedding",
        "numDimensions": 768,
        "similarity": "cosine"
      }
    ]
  }
}
```

4. **Create Index**
   - Wait for index to build (usually 1-2 minutes)

#### Without This Index:

- ❌ Semantic search will fail (`/api/closet/search`)
- ❌ Alternative item recommendations won't work
- ❌ Similarity-based features disabled

#### Verification:

```python
# Check if vector search is working
GET /api/closet/search?user_id=test&query=red dress&limit=5
# Should return results (not error)
```

---

## Database Initialization

**Automatic on Startup**:

- Collections created if not exist
- Standard indexes created automatically
- GridFS initialized
- Resource verification performed

**What's Created**:
✅ Collections: `user_closet`, `global_trends`, `users`
✅ Standard indexes (user_id, type, occasion, etc.)
✅ GridFS collections (on first upload)
✅ Database connection verified

**What Requires Manual Setup**:
⚠️ Atlas Search Vector Index (see above)

---

## AI Models Used

### gemini-2.5-flash

- **Purpose**: Vision + text analysis, creative generation
- **Temperature**: 0.2 for JSON extraction, 0.7 for creative text
- **Used For**:
  - Clothing item analysis (extract metadata)
  - Fashion trend analysis (multi-image)
  - Outfit styling suggestions (creative text)
- **Context**: 1M tokens
- **Output**: JSON structured or natural language

### text-embedding-004

- **Purpose**: Generate semantic embeddings
- **Dimensions**: 768
- **Used For**:
  - Clothing item embeddings (for similarity search)
  - Trend embeddings (for trend scoring)
  - Search query embeddings (for semantic search)
- **Similarity**: Cosine similarity (0.0 to 1.0)

---

## CAFE Algorithm (Recommendation Engine)

**Formula**:

```
final_score = (user_pref * 0.50) + (trend_affinity * 0.30) + (context * 0.15) + (last_worn_decay * 0.05)
```

**Components**:

1. **User Preference (50%)**:

   - Rating: User's explicit rating (1-5)
   - Favorite: Marked as favorite (+boost)
   - Wear history: Times worn (moderate boost)

2. **Trend Affinity (30%)**:

   - Current trend score (0.0 to 1.0)
   - Updated weekly via trend analysis

3. **Context (15%)**:

   - Occasion matching (casual, formal, party, etc.)
   - Season matching (optional)

4. **Last Worn Decay (5%)**:
   - Days since last worn
   - Prioritizes unworn/rarely worn items

**Output**: Items ranked by final score for outfit assembly

---

## Error Handling

**All Routes**:

- 500: Internal server error (logged with details)
- Proper error messages returned to client

**Specific Routes**:

- 404: Item/trend not found
- 400: Invalid input (validation errors)
- 413: File too large (>10MB)

**Logging**:

- INFO: Successful operations
- WARNING: Resource verification issues
- ERROR: Exceptions with stack traces

---

## CORS Configuration

**Allowed Origins**:

- `http://localhost:5173` (Vite dev server)
- `http://localhost:3000` (alternative dev server)
- `http://localhost:5174` (Vite fallback)

**Methods**: All (GET, POST, PATCH, DELETE, OPTIONS)
**Headers**: All allowed

---

## Performance Considerations

1. **GridFS Images**:

   - Compressed to reduce storage
   - Streaming retrieval (efficient for large images)
   - Indexed by user_id and item_id

2. **Vector Search**:

   - Requires Atlas Search index for performance
   - Cosine similarity computed server-side
   - Limited result sets (max 50)

3. **Database Queries**:

   - Indexes on frequently queried fields
   - Aggregation pipelines for stats
   - Projection to limit returned fields

4. **AI API Calls**:
   - Rate limited by Google API quotas
   - Errors handled gracefully
   - Timeout considerations

---

## Development & Testing

**Start Backend**:

```bash
cd backend
uv run uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

**API Documentation**:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

**Test Endpoints**:

```bash
# Health check
curl http://localhost:8000/health

# Upload item (requires file)
curl -X POST http://localhost:8000/api/closet/items \
  -F "file=@test.jpg" \
  -F "user_id=test123"

# List items
curl "http://localhost:8000/api/closet/items?user_id=test123"

# Search items
curl "http://localhost:8000/api/closet/search?user_id=test123&query=red+dress"
```

---

## Summary

✅ **17 REST API endpoints** covering complete functionality
✅ **MongoDB with GridFS** for efficient image storage
✅ **Google Gemini AI** for analysis and embeddings
✅ **Automatic resource creation** on startup (collections + indexes)
⚠️ **Manual vector index setup required** for Atlas Search
✅ **CAFE algorithm** for intelligent outfit recommendations
✅ **Comprehensive error handling** and logging
✅ **Production-ready** architecture with proper separation of concerns

**Key Files**:

- `app.py`: FastAPI routes and request handling
- `database.py`: MongoDB connection and initialization
- `services/gemini_service.py`: AI integration
- `utils/gridfs_service.py`: Image storage
- `services/*`: Business logic (closet, trends, recommendations)
