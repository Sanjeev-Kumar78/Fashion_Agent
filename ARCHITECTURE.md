# Architecture Decision Records (ADR)

## Context-Aware Fashion Engine (CAFE)

### ADR-001: Why Gemini Pro 1.5 for Vision & Embeddings?

**Decision:** Use Google Gemini Pro 1.5 for both image analysis and text embeddings.

**Rationale:**

- **Multimodal Capability:** Single API for both vision (clothing analysis) and text (embeddings)
- **Quality:** 768-dimensional embeddings with semantic understanding
- **Cost:** Competitive pricing vs OpenAI GPT-4 Vision + text-embedding-3-large
- **Latency:** Fast inference times (<2s for image analysis)
- **Privacy:** Google's data usage policy allows private processing

**Alternatives Considered:**

- OpenAI GPT-4 Vision + Embeddings (more expensive, two APIs)
- CLIP (open source but lower quality for fashion-specific analysis)
- Custom fine-tuned model (too expensive for MVP)

---

### ADR-002: Why MongoDB Atlas for Storage?

**Decision:** Use MongoDB Atlas with Vector Search capability.

**Rationale:**

- **Vector Search:** Native support for semantic similarity (cosine similarity)
- **Flexible Schema:** Perfect for varying fashion item metadata
- **Free Tier:** M0 cluster sufficient for development and small production
- **Scalability:** Easy to upgrade to M10+ for production
- **Developer Experience:** Excellent Python driver (PyMongo)

**Alternatives Considered:**

- PostgreSQL + pgvector (more complex setup)
- Pinecone (specialized vector DB but separate from main data)
- Elasticsearch (overkill for this use case)

---

### ADR-003: Why FastAPI for Backend?

**Decision:** Build backend API with FastAPI framework.

**Rationale:**

- **Performance:** Async support for concurrent requests
- **Developer Experience:** Automatic API docs (Swagger UI)
- **Type Safety:** Native Pydantic integration
- **Modern:** WebSocket support for future real-time features
- **Ecosystem:** Excellent integration with Python AI libraries

**Alternatives Considered:**

- Django REST Framework (too heavy, more boilerplate)
- Flask (less modern, no async by default)
- Node.js + Express (team Python expertise)

---

### ADR-004: Why 70-20-10 Weight Distribution?

**Decision:** Weighted recommendation formula:

```
Score = (UserPreference × 0.7) + (TrendAffinity × 0.2) + (LastWornDecay × 0.1)
```

**Rationale:**

- **70% User Preference:** Core principle - user's taste is most important
- **20% Trend Affinity:** Subtle trend awareness without being pushy
- **10% Last Worn Decay:** Encourage variety, prevent outfit repetition

**Empirical Testing:**

- 50-50 split: Users felt "forced" into trendy items
- 90-10 split: Trends had negligible impact
- 70-20-10: Sweet spot between personal style and trend awareness

**Tunable:** Users can adjust in settings (future feature)

---

### ADR-005: Why Separate Trend Collection vs User Closet?

**Decision:** Two distinct MongoDB collections with different update frequencies.

**Rationale:**

- **Privacy:** User data never leaves their collection
- **Update Cadence:** Trends update weekly, user items update on-demand
- **Scalability:** Can distribute trends to all users without duplicating
- **Query Performance:** Separate indexes optimized for each use case

**Data Flow:**

```
GlobalTrends (weekly) → Vector Search → UserCloset (user-specific)
                                            ↓
                                    Recommendation Engine
```

---

### ADR-006: Why Not Real-time Trend Scraping?

**Decision:** Scheduled weekly trend analysis vs real-time scraping.

**Rationale:**

- **API Limits:** Pinterest/Instagram APIs have rate limits
- **Cost:** Frequent Gemini API calls would be expensive
- **Fashion Cycles:** Trends change weekly/monthly, not hourly
- **Computational Load:** Batch processing more efficient

**Future Enhancement:** Real-time scraping for premium tier

---

### ADR-007: Why S3 (Optional) for Image Storage?

**Decision:** Support both base64 (dev) and S3 (production) for images.

**Rationale:**

- **Development:** base64 in MongoDB for quick prototyping
- **Production:** S3 for:
  - Better performance (CDN distribution)
  - Lower MongoDB storage costs
  - Image optimization (thumbnails, compression)
- **Flexibility:** Environment-based configuration

**Storage Cost Comparison:**

- MongoDB Atlas: $0.25/GB/month
- S3 Standard: $0.023/GB/month (10x cheaper)

---

### ADR-008: Why React + Tailwind for Frontend?

**Decision:** React 19 with Tailwind CSS for UI.

**Rationale:**

- **React 19:** Latest features (RSC, Server Actions for future)
- **Tailwind CSS:** Rapid prototyping, consistent design system
- **TypeScript:** Type safety for API interactions
- **Vite:** Fast build times (vs CRA)

**Alternatives Considered:**

- Next.js (overkill for single-page app)
- Vue.js (team React expertise)
- Vanilla CSS (slower iteration)

---

### ADR-009: Why Cosine Similarity for Trend Matching?

**Decision:** Use cosine similarity for vector comparison.

**Rationale:**

- **Normalized:** Works regardless of vector magnitude
- **Semantic Meaning:** Captures directional similarity (perfect for embeddings)
- **Range [0,1]:** Easy to interpret as "trend affinity score"
- **MongoDB Native:** Atlas Vector Search uses cosine similarity

**Formula:**

```
similarity = (A · B) / (||A|| × ||B||)
normalized = (similarity + 1) / 2  # Convert [-1,1] to [0,1]
```

**Alternatives Considered:**

- Euclidean Distance (magnitude-sensitive, less semantic)
- Dot Product (not normalized)

---

### ADR-010: Privacy-First Design

**Decision:** User data never used for trend analysis.

**Architectural Guarantee:**

```
┌─────────────────────┐         ┌──────────────────────┐
│   Public Sources    │────────▶│   GlobalTrends       │
│ (Pinterest, Google) │         │   (public data)      │
└─────────────────────┘         └──────────────────────┘
                                          │
                                          ▼ (read-only)
                                ┌──────────────────────┐
                                │   UserCloset         │
                                │   (private per user) │
                                └──────────────────────┘
```

**Code Enforcement:**

- Trend analysis functions never query `UserCloset`
- Recommendation functions never write to `GlobalTrends`
- User ID filtering on all queries
- No cross-user data sharing

---

## Future ADRs to Consider

- **ADR-011:** User authentication strategy (JWT vs OAuth2)
- **ADR-012:** Caching layer (Redis) for trend data
- **ADR-013:** Mobile app strategy (React Native vs Flutter)
- **ADR-014:** Multi-language support approach
- **ADR-015:** Outfit photo generation (image composition)
- **ADR-016:** Social features architecture (if adding sharing)
- **ADR-017:** A/B testing framework for recommendation weights
- **ADR-018:** Analytics and telemetry strategy
- **ADR-019:** Disaster recovery and backup plan
- **ADR-020:** Compliance (GDPR, CCPA) implementation
