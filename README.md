# Fashion_Agent

An AI-powered personal stylist that leverages public fashion trends and a user's private wardrobe to generate outfit recommendations.

### Core Philosophy

1.  **Trend Source:** Aggregated public signals only (Macro-trends).
2.  **User Data:** Strictly local/private inventory (The Closet).
3.  **Synthesis:** Trends act as a "spice," not the main ingredient.

---

### Phase 1: The Tech Stack Strategy

- **LLM & Vision:** **Google Gemini Pro 1.5 & Gemini Pro Vision**.
  - _Role:_ Image auto-tagging, trend report summarization, and final outfit styling generation.
- **Database:** **MongoDB Atlas (with Vector Search)**.
  - _Role:_ Storing closet items, trend metadata, and enabling semantic search (matching a vague trend like "Quiet Luxury" to specific items like "Beige Cashmere Sweater").
- **Backend:** Python (FastAPI).
- **Orchestrator:** LangChain (to manage Gemini prompts).

---

### Phase 2: System Architecture Flow

#### Module A: The Trend Watcher (Public Data Ingestion)

_Frequency: Weekly/Monthly Background Job_

1.  **Data Collection:**
    - Script fetches "Rising Queries" from Google Trends API (category: Apparel).
    - Script scrapes public "Trending Now" pages from major fashion retailers or Pinterest Boards (using RSS feeds or official APIs).
2.  **Gemini Analysis:**
    - **Input:** A collage of trending images or list of keywords.
    - **Prompt:** _"Analyze these images/text. Extract the top 5 dominant fashion variables currently trending. Focus on Color (e.g., 'Cherry Red'), Silhouette (e.g., 'Wide Leg'), and Aesthetic (e.g., 'Y2K'). Return as JSON."_
3.  **MongoDB Storage (The "Trend Document"):**
    - Create a `CurrentTrends` collection.
    - Store the trend summaries and generate a **Vector Embedding** of the trend description using Gemini’s embedding model.

#### Module B: The Digital Closet (User Onboarding)

_Frequency: User Driven_

1.  **Upload:** User takes a photo of their shirt/pants/shoes.
2.  **Gemini Vision Processing:**
    - **Input:** Image of the clothing item.
    - **Prompt:** _"Identify this item. Return a JSON object with: Category, Color, Material, Pattern, Fit, and Occasion."_
3.  **Vectorization:**
    - Convert the item description (e.g., "Navy blue oversized wool blazer") into a Vector Embedding.
4.  **MongoDB Storage (The "Closet"):**
    - Save item in `UserCloset` collection with its metadata and vector embedding.

#### Module C: The "Trend Score" Update Logic

_Frequency: Triggered after Module A updates_

1.  **The Matching Algorithm:**
    - The system takes the `CurrentTrends` vector.
    - It performs a **Vector Search** against the `UserCloset` collection.
2.  **Scoring:**
    - Items that are semantically close to current trends (e.g., User has "Baggy Jeans" $\leftrightarrow$ Trend is "Relaxed Denim") receive a temporary `trend_affinity` score (0 to 1).
    - Items that do not match trends get a score of 0.
3.  **Update:** Update the `trend_affinity` field in the user's specific MongoDB documents.

---

### Phase 3: The Recommendation Engine (The "Blender")

This is where the user asks: _"What should I wear to brunch?"_

#### Step 1: Retrieval (Filter & Sort)

Query MongoDB for items matching "Brunch" (Occasion). Then, apply the **Weighted Sort Algorithm**:

$$Score = (UserPreference \times 0.7) + (TrendAffinity \times 0.2) + (LastWornDecay \times 0.1)$$

- **UserPreference:** Based on items the user wears often.
- **TrendAffinity:** The score calculated in Module C.
- **Result:** This ensures the user sees clothes they actually like, but items that are _currently trendy_ float slightly higher in the list.

#### Step 2: The Styling Context (Gemini)

Select the top Bottom, Top, and Layer/Shoe. Send them to Gemini.

- **System Prompt:**
  > "You are a stylist. The user wants an outfit for [Occasion].
  > Here are the selected items from their closet: [Item List].
  > Here is the current trend context: [Trend Summary].
  > **Rule:** Create an outfit using ONLY the user's items. Mention how the outfit subtly nods to the trend (if it does), but prioritize the user's comfort and style."

#### Step 3: Output

The UI displays the user's actual clothes arranged as an outfit, with a Gemini-generated caption:

> _"Here is a look for brunch. I've paired your **Navy Blazer** with your **White Tee**. This nods to the current 'Corporate Core' trend we are seeing this week, but keeps it relaxed enough for your personal style."_

---

### Data Schema Example (MongoDB)

**Collection: `UserCloset`**

```json
{
  "_id": "item_001",
  "user_id": "user_x",
  "image_url": "s3://...",
  "meta": {
    "type": "Trousers",
    "color": "Olive Green",
    "fit": "Cargo",
    "material": "Cotton"
  },
  "embedding": [0.12, -0.45, ...],  // Used for Vector Search
  "usage_stats": {
    "times_worn": 15,
    "last_worn": "2023-10-10"
  },
  "current_trend_score": 0.8 // Updates weekly via Module C
}
```

**Collection: `GlobalTrends`**

```json
{
  "_id": "week_42_2023",
  "sources": ["Pinterest", "Vogue"],
  "keywords": ["Cargo", "Utility", "Earth Tones"],
  "embedding": [0.15, -0.41, ...] // Comparison vector
}
```

---

### Why this works

1.  **Privacy Safe:** The AI only "looks" at the public internet for learning. It only "looks" at the user's closet for retrieval. It never sends user photos to a public model for training.
2.  **No Hallucinations:** Because the final outfit is strictly selected from the MongoDB `UserCloset` list, Gemini cannot suggest buying new clothes or wearing items the user doesn't own.
3.  **Low Friction:** The `current_trend_score` is pre-calculated. When the user opens the app, the sorting is instant; they don't have to wait for the AI to analyze trends in real-time.

---

### Next Step

Would you like me to generate the **Python code for the "Module C" logic** (using `pymongo` to calculate the vector similarity between the Trends and the Closet)?
