"""
Test script to demonstrate the enhanced recommendation response format
with file_id and image_data included
"""
import json

# Example recommendation response after enhancement
example_recommendation_response = {
    "status": "success",
    "occasion": "date night",
    "items": [
        {
            "item_id": "item_user123_a1b2c3d4",
            "user_id": "user123",
            "image_url": "gridfs://65f8a3b2c1e4d5f6g7h8i9j0",
            "file_id": "65f8a3b2c1e4d5f6g7h8i9j0",
            "image_endpoint": "/api/images/65f8a3b2c1e4d5f6g7h8i9j0",
            "image_data": {
                "file_id": "65f8a3b2c1e4d5f6g7h8i9j0",
                "url": "/api/images/65f8a3b2c1e4d5f6g7h8i9j0",
                "full_url": "http://localhost:8000/api/images/65f8a3b2c1e4d5f6g7h8i9j0",
                "storage_url": "gridfs://65f8a3b2c1e4d5f6g7h8i9j0"
            },
            "meta": {
                "type": "Dress",
                "color": "black",
                "material": "silk",
                "pattern": "solid",
                "fit": "bodycon",
                "occasion": ["date", "party", "formal"],
                "style": "elegant",
                "season": ["all-season"]
            },
            "recommendation_score": 0.8925,
            "score_components": {
                "user_preference": 0.85,
                "trend_affinity": 0.92,
                "last_worn_decay": 0.95
            },
            "current_trend_score": 0.92,
            "created_at": "2025-01-10T10:30:00Z"
        },
        {
            "item_id": "item_user123_b2c3d4e5",
            "user_id": "user123",
            "image_url": "gridfs://75f9b4c3d2e5f6g7h8i9j0k1",
            "file_id": "75f9b4c3d2e5f6g7h8i9j0k1",
            "image_endpoint": "/api/images/75f9b4c3d2e5f6g7h8i9j0k1",
            "image_data": {
                "file_id": "75f9b4c3d2e5f6g7h8i9j0k1",
                "url": "/api/images/75f9b4c3d2e5f6g7h8i9j0k1",
                "full_url": "http://localhost:8000/api/images/75f9b4c3d2e5f6g7h8i9j0k1",
                "storage_url": "gridfs://75f9b4c3d2e5f6g7h8i9j0k1"
            },
            "meta": {
                "type": "Shoes",
                "color": "red",
                "material": "leather",
                "pattern": "solid",
                "fit": "heels",
                "occasion": ["date", "party", "formal"],
                "style": "elegant",
                "season": ["all-season"]
            },
            "recommendation_score": 0.8520,
            "score_components": {
                "user_preference": 0.80,
                "trend_affinity": 0.88,
                "last_worn_decay": 0.90
            },
            "current_trend_score": 0.88,
            "created_at": "2025-01-08T14:20:00Z"
        }
    ],
    "items_by_category": {
        "Dress": {
            "item_id": "item_user123_a1b2c3d4",
            "file_id": "65f8a3b2c1e4d5f6g7h8i9j0",
            "image_data": {
                "file_id": "65f8a3b2c1e4d5f6g7h8i9j0",
                "url": "/api/images/65f8a3b2c1e4d5f6g7h8i9j0",
                "full_url": "http://localhost:8000/api/images/65f8a3b2c1e4d5f6g7h8i9j0",
                "storage_url": "gridfs://65f8a3b2c1e4d5f6g7h8i9j0"
            }
        },
        "Shoes": {
            "item_id": "item_user123_b2c3d4e5",
            "file_id": "75f9b4c3d2e5f6g7h8i9j0k1",
            "image_data": {
                "file_id": "75f9b4c3d2e5f6g7h8i9j0k1",
                "url": "/api/images/75f9b4c3d2e5f6g7h8i9j0k1",
                "full_url": "http://localhost:8000/api/images/75f9b4c3d2e5f6g7h8i9j0k1",
                "storage_url": "gridfs://75f9b4c3d2e5f6g7h8i9j0k1"
            }
        }
    },
    "styling_advice": "Perfect for a date night! The classic black dress provides an elegant foundation, while the bold red heels add a pop of color and confidence. This combination balances timeless sophistication with current trends. The bodycon fit of the dress is currently trending, and the solid patterns keep the look clean and focused. Consider adding gold accessories for extra glamour!",
    "trend_context": "Current trends: bodycon silhouettes, bold colors, minimalist elegance",
    "confidence_score": 0.8723,
    "created_at": "2025-01-15T18:45:32.123456"
}

# Alternative items response format
example_alternatives_response = {
    "status": "success",
    "item_id": "item_user123_a1b2c3d4",
    "alternatives": [
        {
            "item_id": "item_user123_c3d4e5f6",
            "file_id": "85g0c5d4e3f6g7h8i9j0k1l2",
            "image_endpoint": "/api/images/85g0c5d4e3f6g7h8i9j0k1l2",
            "image_data": {
                "file_id": "85g0c5d4e3f6g7h8i9j0k1l2",
                "url": "/api/images/85g0c5d4e3f6g7h8i9j0k1l2",
                "full_url": "http://localhost:8000/api/images/85g0c5d4e3f6g7h8i9j0k1l2",
                "storage_url": "gridfs://85g0c5d4e3f6g7h8i9j0k1l2"
            },
            "meta": {
                "type": "Dress",
                "color": "navy blue",
                "style": "elegant"
            },
            "recommendation_score": 0.8825
        },
        {
            "item_id": "item_user123_d4e5f6g7",
            "file_id": "95h1d6e5f4g7h8i9j0k1l2m3",
            "image_endpoint": "/api/images/95h1d6e5f4g7h8i9j0k1l2m3",
            "image_data": {
                "file_id": "95h1d6e5f4g7h8i9j0k1l2m3",
                "url": "/api/images/95h1d6e5f4g7h8i9j0k1l2m3",
                "full_url": "http://localhost:8000/api/images/95h1d6e5f4g7h8i9j0k1l2m3",
                "storage_url": "gridfs://95h1d6e5f4g7h8i9j0k1l2m3"
            },
            "meta": {
                "type": "Dress",
                "color": "burgundy",
                "style": "elegant"
            },
            "recommendation_score": 0.8650
        }
    ]
}

# Outfit history response format
example_history_response = {
    "status": "success",
    "count": 2,
    "history": [
        {
            "date": "2025-01-14",
            "item_count": 3,
            "items": [
                {
                    "item_id": "item_user123_x1y2z3",
                    "file_id": "11a2b3c4d5e6f7g8h9i0j1k2",
                    "image_data": {
                        "file_id": "11a2b3c4d5e6f7g8h9i0j1k2",
                        "url": "/api/images/11a2b3c4d5e6f7g8h9i0j1k2",
                        "full_url": "http://localhost:8000/api/images/11a2b3c4d5e6f7g8h9i0j1k2"
                    },
                    "meta": {"type": "Top", "color": "white"}
                },
                {
                    "item_id": "item_user123_y2z3a4",
                    "file_id": "22b3c4d5e6f7g8h9i0j1k2l3",
                    "image_data": {
                        "file_id": "22b3c4d5e6f7g8h9i0j1k2l3",
                        "url": "/api/images/22b3c4d5e6f7g8h9i0j1k2l3",
                        "full_url": "http://localhost:8000/api/images/22b3c4d5e6f7g8h9i0j1k2l3"
                    },
                    "meta": {"type": "Bottom", "color": "blue"}
                }
            ]
        }
    ]
}

print("=" * 80)
print("ENHANCED RECOMMENDATION RESPONSE FORMAT")
print("=" * 80)

print("\n1. OUTFIT RECOMMENDATION RESPONSE")
print("-" * 80)
print("\nKey Enhancement: Each item now includes:")
print("  • file_id: GridFS file identifier (extracted from gridfs://)")
print("  • image_endpoint: API endpoint path (/api/images/{file_id})")
print("  • image_data: Complete image information object")
print("    - file_id: For direct GridFS access")
print("    - url: Relative endpoint path")
print("    - full_url: Complete URL for frontend")
print("    - storage_url: Original GridFS URL")

print("\nExample structure:")
print(json.dumps(
    example_recommendation_response["items"][0]["image_data"], indent=2))

print("\n\n2. HOW TO USE IN FRONTEND")
print("-" * 80)
print("""
// React/Vue/Angular example:
const recommendation = await fetch('/api/recommendations/outfit?user_id=user123&occasion=date+night')
  .then(r => r.json());

// Access image for each item:
recommendation.items.forEach(item => {
  const imageUrl = item.image_data.full_url;
  const fileId = item.image_data.file_id;
  
  // Option 1: Use full URL directly
  <img src={imageUrl} alt={item.meta.type} />
  
  // Option 2: Use relative path
  <img src={item.image_endpoint} alt={item.meta.type} />
  
  // Option 3: Use file_id for custom logic
  const customUrl = `/api/images/${fileId}?size=thumbnail`;
  <img src={customUrl} alt={item.meta.type} />
});
""")

print("\n3. API ENDPOINTS THAT RETURN ENHANCED RESPONSES")
print("-" * 80)
print("""
✅ POST /api/recommendations/outfit
   → Returns outfit with file_id and image_data for each item

✅ GET /api/recommendations/alternatives/{item_id}
   → Returns alternative items with file_id and image_data

✅ GET /api/recommendations/history
   → Returns outfit history with file_id and image_data

✅ GET /api/closet/items
   → Returns user closet with file_id and image_data

✅ GET /api/closet/items/{item_id}
   → Returns single item with file_id and image_data

✅ GET /api/closet/search
   → Returns search results with file_id and image_data
""")

print("\n4. IMAGE DATA STRUCTURE")
print("-" * 80)
print("""
{
  "file_id": "65f8a3b2c1e4d5f6g7h8i9j0",           // MongoDB GridFS file ID
  "url": "/api/images/65f8a3b2c1e4d5f6g7h8i9j0",  // Relative API endpoint
  "full_url": "http://localhost:8000/api/images/65f8a3b2c1e4d5f6g7h8i9j0",  // Complete URL
  "storage_url": "gridfs://65f8a3b2c1e4d5f6g7h8i9j0"  // Original GridFS reference
}
""")

print("\n5. EXAMPLE CURL COMMANDS")
print("-" * 80)
print("""
# Get outfit recommendation with image data
curl -X POST "http://localhost:8000/api/recommendations/outfit?user_id=test_user&occasion=date+night"

# Get alternative items with image data
curl "http://localhost:8000/api/recommendations/alternatives/item_test_a1b2c3?user_id=test_user&limit=5"

# Get outfit history with image data
curl "http://localhost:8000/api/recommendations/history?user_id=test_user&limit=20"

# Retrieve actual image using file_id
curl "http://localhost:8000/api/images/65f8a3b2c1e4d5f6g7h8i9j0" -o dress.jpg
""")

print("\n6. BENEFITS OF THIS ENHANCEMENT")
print("-" * 80)
print("""
✅ Frontend developers don't need to parse gridfs:// URLs
✅ Direct access to file_id for custom operations
✅ Ready-to-use image endpoints (relative and absolute)
✅ Backward compatible (image_url still included)
✅ Consistent structure across all endpoints
✅ Easy to display images in UI components
✅ Supports image optimization (add query params to URL)
""")

print("\n" + "=" * 80)
print("All recommendation responses now include complete image data! 🎉")
print("=" * 80)
