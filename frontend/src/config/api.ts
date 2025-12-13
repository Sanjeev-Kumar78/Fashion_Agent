// API configuration and endpoints
// Ensure API_BASE_URL is a complete URL with protocol
const getApiBaseUrl = () => {
  const envUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";

  // Remove any trailing slashes
  const cleanUrl = envUrl.replace(/\/+$/, "");

  // If it starts with http:// or https://, use it as-is
  if (cleanUrl.startsWith("http://") || cleanUrl.startsWith("https://")) {
    return cleanUrl;
  }

  // If it's a relative path or just a domain, prepend https://
  return `https://${cleanUrl}`;
};

export const API_BASE_URL = getApiBaseUrl();

// Log in development to debug
if (import.meta.env.DEV) {
  console.log("API_BASE_URL configured as:", API_BASE_URL);
  console.log("VITE_API_URL env var:", import.meta.env.VITE_API_URL);
}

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
