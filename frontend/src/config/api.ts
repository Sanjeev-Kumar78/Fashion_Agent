// API configuration and endpoints
export const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000";

export const API_ENDPOINTS = {
  // Auth endpoints
  AUTH_REGISTER: "/api/auth/register",
  AUTH_LOGIN: "/api/auth/login",
  AUTH_ME: "/api/auth/me",

  // Closet endpoints
  CLOSET_ITEMS: "/api/closet/items",
  CLOSET_ITEM: (itemId: string) => `/api/closet/items/${itemId}`,
  CLOSET_SEARCH: "/api/closet/search",
  CLOSET_TRENDING: "/api/closet/trending",
  CLOSET_STATS: "/api/stats/closet",

  // Trends endpoints
  TRENDS_UPDATE: "/api/trends/update",
  TRENDS_CURRENT: "/api/trends/current",
  TRENDS_SCORE_UPDATE: "/api/trends/score/update",

  // Recommendations endpoints
  OUTFIT_RECOMMEND: "/api/recommendations/outfit",
  OUTFIT_ALTERNATIVES: (itemId: string) =>
    `/api/recommendations/alternatives/${itemId}`,
  OUTFIT_HISTORY: "/api/recommendations/history",

  // System endpoints
  HEALTH: "/health",
};
