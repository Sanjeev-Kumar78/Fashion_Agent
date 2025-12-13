# Fashion Agent - AI-Powered Personal Stylist

<div align="center">

**Context-Aware Fashion Engine (CAFE)**  
_Your wardrobe meets AI intelligence for personalized, trend-aware outfit recommendations_

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19.2+-61DAFB.svg)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.9+-blue.svg)](https://www.typescriptlang.org/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248.svg)](https://www.mongodb.com/)

</div>

---

## 🎯 Overview

**Fashion Agent** is an AI-powered personal styling assistant that combines your personal wardrobe with real-time fashion trends from the **Indian fashion market** to generate intelligent, personalized outfit recommendations. The system respects your privacy while keeping you stylish and trend-aware.

### Core Philosophy

1. **Trend Source:** Aggregated from Indian e-commerce sites (Myntra, AJIO, Nykaa) and fashion media (Vogue India, Grazia)
2. **User Data:** Strictly private wardrobe inventory with secure image storage
3. **Synthesis:** AI-powered recommendations that balance personal style with current trends

---

## ✨ Key Features

### 🤖 AI-Powered Analysis

- **Google Gemini Pro 1.5 Vision** for automatic clothing item recognition
- **Gemini AI** for trend analysis and outfit styling suggestions
- **Vector embeddings** for semantic fashion search

### 👗 Digital Closet Management

- Upload clothing items via photo
- Automatic metadata extraction (category, color, material, pattern, fit)
- Track wear frequency and favorite items
- Search closet with natural language queries

### 📈 Indian Fashion Trends Integration

- Real-time scraping from **Myntra**, **AJIO**, **Nykaa Fashion**
- Fashion articles from **Vogue India**, **Grazia**, **Femina**
- Trend analysis focused on:
  - Ethnic wear (Anarkali, Kurta, Saree, Lehenga)
  - Fusion styles (Indo-Western)
  - Traditional fabrics (Handloom, Khadi, Banarasi)
  - Cultural influences (Bollywood, regional styles)

### 💡 Smart Recommendations

- Occasion-based outfit suggestions (Bridal, Festive, Casual, Office, Party)
- Trend-aware scoring with personal preference weighting
- Alternative item suggestions
- AI-generated styling advice

### 🔒 Privacy-First Design

- All wardrobe images stored securely in GridFS
- No sharing of personal fashion data
- Local authentication with JWT tokens

---

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React + TypeScript)            │
│  • Digital Closet UI    • Trend Dashboard                  │
│  • Outfit Generator     • User Authentication              │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI + Python)               │
│  ┌──────────────────┐  ┌──────────────────┐               │
│  │  Closet Service  │  │  Trend Watcher   │               │
│  │  • Item Upload   │  │  • E-commerce    │               │
│  │  • Search/Filter │  │  • Articles      │               │
│  │  • Statistics    │  │  • AI Analysis   │               │
│  └──────────────────┘  └──────────────────┘               │
│                                                             │
│  ┌──────────────────┐  ┌──────────────────┐               │
│  │  Recommendation  │  │  Gemini Service  │               │
│  │  • Outfit Logic  │  │  • Vision AI     │               │
│  │  • Trend Score   │  │  • Embeddings    │               │
│  │  • Alternatives  │  │  • Styling       │               │
│  └──────────────────┘  └──────────────────┘               │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│              MongoDB Atlas + GridFS                         │
│  • User Closets    • Global Trends    • Vector Search     │
│  • Image Storage   • Authentication    • Outfit History   │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

#### Module A: The Trend Watcher (Indian Fashion Market)

_Frequency: Weekly/On-Demand_

1. **Data Collection:**

   - Scrape trending items from Myntra, AJIO, Nykaa Fashion
   - Fetch fashion articles from Vogue India, Grazia, Femina
   - Search Google News for Indian fashion trends

2. **Keyword Extraction:**

   - Ethnic wear patterns (Anarkali, Kurta, Lehenga, etc.)
   - Fusion style patterns (Indo-Western combinations)
   - Fabric patterns (Handloom, Khadi, Banarasi)
   - Embellishment patterns (Mirror Work, Chikankari, Zari)

3. **Gemini AI Analysis:**

   - Analyze trends with Indian fashion context
   - Extract trend variables (Ethnic Wear, Fusion, Fabric, Embellishment)
   - Generate trend summary and embeddings

4. **MongoDB Storage:**
   - Store in `GlobalTrends` collection
   - Include vector embeddings for semantic matching

#### Module B: The Digital Closet

_Frequency: User-Driven_

1. **Upload:** User uploads clothing item photo
2. **Gemini Vision Processing:**
   - Analyze image and extract metadata
   - Return JSON: Category, Color, Material, Pattern, Fit, Occasion, Style
3. **Vectorization:**
   - Generate embedding from item description
4. **Storage:**
   - Save to `UserCloset` collection with GridFS image reference
   - Store metadata and vector embedding

#### Module C: Trend Score Update

_Frequency: After trend updates_

1. **Vector Search:**
   - Compare closet items with current trend embeddings
2. **Scoring:**
   - Calculate `trend_affinity` score (0-1)
   - Higher scores for items matching current trends
3. **Update:**
   - Update `trend_affinity` field in user's closet items

#### Module D: Recommendation Engine

_Frequency: User-Requested_

1. **Retrieval & Filtering:**

   - Filter by occasion (Bridal, Festive, Casual, Office, Party)
   - Apply weighted scoring:
     ```
     Score = (UserPreference × 0.7) + (TrendAffinity × 0.2) + (LastWornDecay × 0.1)
     ```

2. **Outfit Assembly:**

   - Select Top, Bottom, Outerwear, Accessories
   - Ensure color/style harmony

3. **AI Styling:**

   - Send to Gemini with Indian fashion context
   - Generate personalized styling advice
   - Reference current trends subtly

4. **Output:**
   - Display outfit with user's actual clothes
   - Include AI-generated styling caption

---

## 📊 Database Schema

### Collection: `UserCloset`

```json
{
  "_id": "ObjectId",
  "item_id": "item_uuid_001",
  "user_id": "user_uuid",
  "image_endpoint": "/api/images/{file_id}",
  "image_data": {
    "file_id": "gridfs_file_id",
    "full_url": "http://localhost:8000/api/images/{file_id}"
  },
  "meta": {
    "category": "Top",
    "type": "Kurta",
    "color": "Royal Blue",
    "material": "Cotton",
    "pattern": "Block Print",
    "fit": "Regular",
    "style": "Ethnic",
    "occasion": ["Festive", "Casual"],
    "season": ["Spring", "Summer", "Fall"]
  },
  "embedding": [0.12, -0.45, ...],
  "usage_stats": {
    "times_worn": 5,
    "last_worn": "2025-12-10T10:00:00Z",
    "favorite": true,
    "rating": 5
  },
  "trend_affinity": 0.85,
  "created_at": "2025-12-01T10:00:00Z",
  "updated_at": "2025-12-13T10:00:00Z"
}
```

### Collection: `GlobalTrends`

```json
{
  "_id": "ObjectId",
  "trend_id": "trend_week_50_2025_abc123",
  "week_identifier": "week_50_2025",
  "market": "Indian",
  "sources": ["Myntra", "AJIO", "Vogue India", "Grazia"],
  "keywords": ["Anarkali", "Kurta Set", "Indo-Western", "Handloom", ...],
  "trend_variables": [
    {
      "variable_type": "Ethnic Wear",
      "value": "Anarkali Suits",
      "confidence": 0.85,
      "description": "Traditional Anarkali with modern cuts trending",
      "market": "Indian"
    }
  ],
  "overall_summary": "Indian fashion trends focus on ethnic wear...",
  "shopping_sources": ["Myntra", "AJIO", "Nykaa Fashion"],
  "article_sources": ["Vogue India", "Grazia", "Femina"],
  "embedding": [0.15, -0.41, ...],
  "created_at": "2025-12-13T10:00:00Z",
  "expires_at": "2026-01-13T10:00:00Z"
}
```

### Collection: `Users`

```json
{
  "_id": "ObjectId",
  "user_id": "user_uuid",
  "email": "user@example.com",
  "username": "fashionista",
  "password_hash": "bcrypt_hash",
  "created_at": "2025-12-01T10:00:00Z"
}
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **MongoDB Atlas** account
- **Google Gemini API** key

### Backend Setup

1. **Clone the repository:**

   ```bash
   git clone https://github.com/Sanjeev-Kumar78/Fashion_Agent.git
   cd Fashion_Agent/backend
   ```

2. **Install dependencies:**

   ```bash
   # Using uv (recommended)
   uv sync

   # Or using pip
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` with your credentials:

   ```env
   MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
   MONGO_DB_NAME=fashion_agent
   GOOGLE_API_KEY=your_gemini_api_key
   JWT_SECRET=your_secret_key
   HOST=localhost
   PORT=8000
   ```

4. **Run the backend:**

   ```bash
   uv run uvicorn app:app --reload --host localhost --port 8000
   ```

   Backend will be available at: `http://localhost:8000`
   API docs: `http://localhost:8000/docs`

### Frontend Setup

1. **Navigate to frontend:**

   ```bash
   cd ../frontend
   ```

2. **Install dependencies:**

   ```bash
   npm install
   ```

3. **Configure API endpoint:**

   ```bash
   cp .env.example .env
   ```

   Edit `.env`:

   ```env
   VITE_API_BASE_URL=http://localhost:8000
   ```

4. **Run the frontend:**

   ```bash
   npm run dev
   ```

   Frontend will be available at: `http://localhost:5173`

---

## 📱 Usage Guide

### 1. Authentication

- **Sign Up:** Create account with email/username/password
- **Sign In:** Login to access your digital closet

### 2. Build Your Closet

- Click **"Upload Item"** → Take/select photo of clothing
- AI automatically analyzes and tags the item
- Review extracted metadata (editable if needed)
- Item saved to your closet with image

### 3. Browse Trends

- Navigate to **"Trends Dashboard"**
- View current Indian fashion trends
- See your trending closet items
- Explore trend variables and insights

### 4. Generate Outfits

- Go to **"Outfit Generator"**
- Select occasion (Bridal, Festive, Casual, Office, Party)
- Optional: Filter by specific categories
- Receive AI-styled outfit from your closet
- Get personalized styling advice

### 5. Manage Closet

- **Search:** Natural language queries ("blue kurta")
- **Filter:** By type, occasion, season
- **Track:** View wear statistics
- **Favorite:** Mark most-loved items
- **Delete:** Remove items you no longer own

---

## 🔧 API Endpoints

### Authentication

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login

### Closet Management

- `POST /api/closet/items` - Upload clothing item
- `GET /api/closet/items` - Get user's closet items
- `GET /api/closet/items/{item_id}` - Get specific item
- `PATCH /api/closet/items/{item_id}` - Update item
- `DELETE /api/closet/items/{item_id}` - Delete item
- `GET /api/closet/search` - Search closet
- `GET /api/closet/trending` - Get trending items
- `GET /api/closet/stats` - Get closet statistics

### Trends

- `POST /api/trends/update` - Update fashion trends
- `GET /api/trends/current` - Get current trends
- `POST /api/trends/score/update` - Update trend scores

### Recommendations

- `POST /api/outfit/recommend` - Generate outfit recommendation
- `GET /api/outfit/alternatives/{item_id}` - Get alternative items
- `GET /api/outfit/history` - Get recommendation history

### System

- `GET /api/health` - Health check
- `GET /api/images/{file_id}` - Retrieve clothing image

---

## 🛠️ Technology Stack

### Backend

- **Framework:** FastAPI
- **Language:** Python 3.11+
- **AI/ML:** Google Gemini Pro 1.5 Vision
- **Database:** MongoDB Atlas with GridFS
- **Vector Search:** MongoDB Vector Search
- **Authentication:** JWT (PyJWT) + bcrypt
- **Web Scraping:** BeautifulSoup4, requests
- **Image Processing:** Pillow

### Frontend

- **Framework:** React 19.2
- **Language:** TypeScript 5.9
- **Routing:** React Router DOM 7
- **Styling:** Tailwind CSS 4.1
- **UI Components:** Lucide React
- **Animations:** Framer Motion
- **Storage:** LocalForage
- **Build Tool:** Vite (Rolldown)

---

## 📂 Project Structure

```
Fashion_Agent/
├── backend/
│   ├── app.py                 # Main FastAPI application
│   ├── config.py              # Configuration settings
│   ├── database.py            # MongoDB connection
│   ├── models.py              # Pydantic models
│   ├── services/
│   │   ├── auth_service.py           # Authentication logic
│   │   ├── closet_service.py         # Closet management
│   │   ├── gemini_service.py         # Gemini AI integration
│   │   ├── recommendation_engine.py  # Outfit recommendations
│   │   ├── trend_score_service.py    # Trend scoring
│   │   └── trend_watcher.py          # Indian trends scraping
│   └── utils/
│       ├── gridfs_service.py             # Image storage
│       └── indian_fashion_scrapers.py    # Shopping site scrapers
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Dashboard.tsx         # Main dashboard
│   │   │   ├── MyCloset.tsx          # Closet view
│   │   │   ├── ItemUpload.tsx        # Upload interface
│   │   │   ├── OutfitGenerator.tsx   # Outfit generation
│   │   │   ├── TrendsDashboard.tsx   # Trends display
│   │   │   ├── Signin.tsx            # Login page
│   │   │   └── Signup.tsx            # Registration page
│   │   ├── contexts/
│   │   │   └── AuthContext.tsx       # Auth state management
│   │   ├── services/
│   │   │   └── api.ts                # API client
│   │   └── types/
│   │       └── index.ts              # TypeScript types
│   └── package.json
│
├── INDIAN_FASHION_TRENDS_IMPLEMENTATION.md
├── LICENSE
└── README.md
```

---

## 📈 Future Enhancements

- [ ] Mobile app (React Native)
- [ ] More Indian shopping sites (Flipkart Fashion, Amazon India)
- [ ] Indian fashion influencer content integration
- [ ] Regional language support (Hindi, Tamil, Bengali)
- [ ] Designer collections from Fashion Week
- [ ] Sustainability scoring for clothing
- [ ] Virtual try-on with AR
- [ ] Social sharing features
- [ ] Outfit planning calendar
- [ ] Weather-based recommendations

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👏 Acknowledgments

- **Google Gemini AI** for powerful vision and language models
- **MongoDB Atlas** for scalable database and vector search
- **Indian Fashion Industry** for inspiration and trend data
- Open source community for amazing tools and libraries

---

## 📞 Support

For questions or support:

- **GitHub Issues:** [Create an issue](https://github.com/Sanjeev-Kumar78/Fashion_Agent/issues)
- **Email:** Contact through GitHub profile

---

<div align="center">

**Made with ❤️ for fashion enthusiasts**

⭐ Star this repo if you find it helpful!

</div>
