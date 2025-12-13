# Context-Aware Fashion Engine (CAFE) Backend

A sophisticated AI-powered fashion recommendation system that balances **privacy** (user data isolation) with **relevancy** (public trend analysis).

## 🎯 Core Philosophy

1. **Trend Source:** Aggregated public signals only (Macro-trends)
2. **User Data:** Strictly local/private inventory (The Closet)
3. **Synthesis:** Trends act as a "spice," not the main ingredient

## 🏗️ Architecture

### Module A: The Trend Watcher (Public Data Ingestion)

- **Frequency:** Weekly/Monthly Background Job
- Collects trending fashion data from Google Trends, Pinterest, and fashion retailers
- Uses Gemini AI to analyze images and extract dominant fashion variables
- Stores trend embeddings in MongoDB for semantic matching

### Module B: The Digital Closet (User Onboarding)

- **Frequency:** User Driven
- Users upload photos of their clothing items
- Gemini Vision automatically tags items (category, color, material, fit, etc.)
- Generates vector embeddings for semantic search
- Stores items privately in user's MongoDB collection

### Module C: The Trend Score Update Logic

- **Frequency:** Triggered after Module A updates
- Calculates semantic similarity between user items and current trends
- Updates `trend_affinity` score (0-1) for each item
- Uses cosine similarity between vector embeddings

### Phase 3: The Recommendation Engine ("The Blender")

- Weighted scoring algorithm:
  ```
  Score = (UserPreference × 0.7) + (TrendAffinity × 0.2) + (LastWornDecay × 0.1)
  ```
- Generates outfit recommendations using only user's actual items
- Gemini creates styling advice that subtly references trends

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- MongoDB Atlas account (free tier works)
- Google Gemini API key

### Installation

1. **Clone the repository**

   ```bash
   cd backend
   ```

2. **Install dependencies**

   ```bash
   pip install -e .
   ```

3. **Configure environment variables**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add:

   - `MONGODB_URI`: Your MongoDB Atlas connection string
   - `GOOGLE_API_KEY`: Your Google Gemini API key
   - (Optional) AWS credentials for S3 image storage

4. **Initialize the database**

   ```bash
   python -c "from database import db_instance; db_instance.connect(); db_instance.initialize_collections()"
   ```

5. **Configure MongoDB Atlas Vector Search**

   In MongoDB Atlas Console:

   - Go to your cluster → Search → Create Search Index
   - Select "JSON Editor"
   - Use this configuration:

   ```json
   {
     "mappings": {
       "dynamic": false,
       "fields": {
         "embedding": {
           "type": "knnVector",
           "dimensions": 768,
           "similarity": "cosine"
         }
       }
     }
   }
   ```

   - Name it: `vector_index`
   - Apply to collection: `user_closet`

### Running the Server

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

## 📡 API Endpoints

### Digital Closet

- `POST /api/closet/items` - Upload new clothing item
- `GET /api/closet/items` - Get all closet items (with filters)
- `GET /api/closet/items/{item_id}` - Get specific item
- `PATCH /api/closet/items/{item_id}` - Update usage stats
- `DELETE /api/closet/items/{item_id}` - Delete item
- `GET /api/closet/search` - Semantic search

### Trends

- `POST /api/trends/update` - Trigger trend analysis job
- `GET /api/trends/current` - Get current trends
- `POST /api/trends/score/update` - Update trend scores
- `GET /api/closet/trending` - Get trending items

### Recommendations

- `POST /api/recommendations/outfit` - **Main Feature: Generate outfit**
- `GET /api/recommendations/alternatives/{item_id}` - Get alternative items
- `GET /api/recommendations/history` - Get outfit history

### Analytics

- `GET /api/stats/closet` - Closet statistics

## 🧪 Testing the System

### 1. Add Items to Closet

```bash
curl -X POST "http://localhost:8000/api/closet/items?user_id=test_user" \
  -F "file=@path/to/clothing_image.jpg"
```

### 2. Run Trend Analysis

```bash
curl -X POST "http://localhost:8000/api/trends/update"
```

### 3. Update Trend Scores

```bash
curl -X POST "http://localhost:8000/api/trends/score/update?user_id=test_user"
```

### 4. Get Outfit Recommendation

```bash
curl -X POST "http://localhost:8000/api/recommendations/outfit?user_id=test_user&occasion=Brunch"
```

## 📊 Data Schema

### UserCloset Collection

```json
{
  "item_id": "item_001",
  "user_id": "user_x",
  "image_url": "s3://...",
  "meta": {
    "type": "Trousers",
    "color": "Olive Green",
    "fit": "Cargo",
    "material": "Cotton"
  },
  "embedding": [0.12, -0.45, ...],
  "usage_stats": {
    "times_worn": 15,
    "last_worn": "2023-10-10"
  },
  "current_trend_score": 0.8
}
```

### GlobalTrends Collection

```json
{
  "week_identifier": "week_42_2023",
  "sources": ["Pinterest", "Vogue"],
  "keywords": ["Cargo", "Utility", "Earth Tones"],
  "trend_variables": [...],
  "embedding": [0.15, -0.41, ...]
}
```

## 🔒 Privacy & Security

- **User data isolation:** Each user's closet is completely separate
- **No data sharing:** User images never sent to public models for training
- **Trend analysis:** Only uses publicly available fashion data
- **Local storage:** Option to store images locally or in private S3 bucket

## 🛠️ Advanced Configuration

### Adjust Recommendation Weights

Edit `config.py`:

```python
WEIGHT_USER_PREFERENCE = 0.7  # How much to favor user's past preferences
WEIGHT_TREND_AFFINITY = 0.2   # How much to incorporate current trends
WEIGHT_LAST_WORN_DECAY = 0.1  # How much to encourage variety
```

### Schedule Trend Updates

Use a task scheduler (cron, Celery, etc.) to run:

```python
from services.trend_watcher import trend_watcher
await trend_watcher.run_trend_watcher_job()
```

## 📈 Performance Tips

1. **Vector Search:** Requires MongoDB Atlas M10+ for optimal performance
2. **Image Storage:** Use S3 or similar for production (not base64 in MongoDB)
3. **Caching:** Implement Redis for frequently accessed trend data
4. **Batch Processing:** Process trend scores in batches for large user bases

## 🤝 Contributing

This is a demonstration architecture. Areas for enhancement:

- Implement actual Pinterest/Google Trends API integration
- Add user authentication (JWT, OAuth)
- Implement real-time image upload progress
- Add outfit photo generation (combine item images)
- Create scheduling system for automated trend updates

## 📝 License

MIT License

## 🙏 Acknowledgments

- Google Gemini for multimodal AI capabilities
- MongoDB Atlas for vector search
- FastAPI for the excellent web framework
