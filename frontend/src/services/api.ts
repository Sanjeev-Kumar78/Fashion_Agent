import { API_BASE_URL, API_ENDPOINTS } from "../config/api";
import localforage from "localforage";
import type {
  ClosetItem,
  OutfitRecommendation,
  GlobalTrend,
  ClosetStats,
} from "../types";

// Helper function to get auth token
async function getAuthToken(): Promise<string | null> {
  return await localforage.getItem<string>("auth_token");
}

// Helper function to handle API requests
async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  const token = await getAuthToken();

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `API Error: ${response.status}`);
  }

  return response.json();
}

// Closet API functions
export const closetAPI = {
  async uploadItem(userId: string, file: File): Promise<{ item: ClosetItem }> {
    const formData = new FormData();
    formData.append("file", file);

    const token = await getAuthToken();
    const headers: HeadersInit = {};

    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    const response = await fetch(
      `${API_BASE_URL}${API_ENDPOINTS.CLOSET_ITEMS}?user_id=${userId}`,
      {
        method: "POST",
        headers,
        body: formData,
      }
    );

    if (!response.ok) {
      throw new Error("Failed to upload item");
    }

    return response.json();
  },

  async getItems(
    userId: string,
    filters?: { item_type?: string; occasion?: string; limit?: number }
  ): Promise<{ items: ClosetItem[]; count: number }> {
    const params = new URLSearchParams({ user_id: userId });
    if (filters?.item_type) params.append("item_type", filters.item_type);
    if (filters?.occasion) params.append("occasion", filters.occasion);
    if (filters?.limit) params.append("limit", filters.limit.toString());

    return apiRequest(`${API_ENDPOINTS.CLOSET_ITEMS}?${params}`);
  },

  async getItem(itemId: string, userId: string): Promise<{ item: ClosetItem }> {
    return apiRequest(`${API_ENDPOINTS.CLOSET_ITEM(itemId)}?user_id=${userId}`);
  },

  async updateItem(
    itemId: string,
    userId: string,
    updates: { increment_wear?: boolean; rating?: number; favorite?: boolean }
  ): Promise<{ status: string }> {
    const params = new URLSearchParams({ user_id: userId });
    if (updates.increment_wear) params.append("increment_wear", "true");
    if (updates.rating) params.append("rating", updates.rating.toString());
    if (updates.favorite !== undefined)
      params.append("favorite", updates.favorite.toString());

    return apiRequest(`${API_ENDPOINTS.CLOSET_ITEM(itemId)}?${params}`, {
      method: "PATCH",
    });
  },

  async deleteItem(
    itemId: string,
    userId: string
  ): Promise<{ status: string }> {
    return apiRequest(
      `${API_ENDPOINTS.CLOSET_ITEM(itemId)}?user_id=${userId}`,
      {
        method: "DELETE",
      }
    );
  },

  async searchItems(
    userId: string,
    query: string,
    limit = 10
  ): Promise<{ items: ClosetItem[] }> {
    const params = new URLSearchParams({
      user_id: userId,
      query,
      limit: limit.toString(),
    });
    return apiRequest(`${API_ENDPOINTS.CLOSET_SEARCH}?${params}`);
  },

  async getTrendingItems(
    userId: string,
    minScore = 0.6,
    limit = 20
  ): Promise<{ items: ClosetItem[] }> {
    const params = new URLSearchParams({
      user_id: userId,
      min_score: minScore.toString(),
      limit: limit.toString(),
    });
    return apiRequest(`${API_ENDPOINTS.CLOSET_TRENDING}?${params}`);
  },

  async getStats(userId: string): Promise<ClosetStats> {
    const params = new URLSearchParams({ user_id: userId });
    const response = await apiRequest<{ status: string } & ClosetStats>(
      `${API_ENDPOINTS.CLOSET_STATS}?${params}`
    );
    return response;
  },
};

// Trends API functions
export const trendsAPI = {
  async updateTrends(
    gender: string = "all"
  ): Promise<{ status: string; trend_id: string }> {
    const params = new URLSearchParams({ gender });
    return apiRequest(`${API_ENDPOINTS.TRENDS_UPDATE}?${params}`, {
      method: "POST",
    });
  },

  async getCurrentTrends(gender?: string): Promise<{ trends: GlobalTrend }> {
    const params = gender ? `?gender=${gender}` : "";
    return apiRequest(`${API_ENDPOINTS.TRENDS_CURRENT}${params}`);
  },

  async updateScores(
    userId?: string
  ): Promise<{ status: string; updated_count: number }> {
    const params = userId ? `?user_id=${userId}` : "";
    return apiRequest(`${API_ENDPOINTS.TRENDS_SCORE_UPDATE}${params}`, {
      method: "POST",
    });
  },
};

// Recommendations API functions
export const recommendationsAPI = {
  async getOutfit(
    userId: string,
    occasion: string,
    categories?: string[]
  ): Promise<OutfitRecommendation> {
    const params = new URLSearchParams({
      user_id: userId,
      occasion,
    });

    if (categories) {
      categories.forEach((cat) => params.append("categories", cat));
    }

    return apiRequest(`${API_ENDPOINTS.OUTFIT_RECOMMEND}?${params}`, {
      method: "POST",
    });
  },

  async getAlternatives(
    itemId: string,
    userId: string,
    limit = 5
  ): Promise<{ alternatives: ClosetItem[] }> {
    const params = new URLSearchParams({
      user_id: userId,
      limit: limit.toString(),
    });
    return apiRequest(`${API_ENDPOINTS.OUTFIT_ALTERNATIVES(itemId)}?${params}`);
  },

  async getHistory(
    userId: string,
    limit = 20
  ): Promise<{ history: unknown[] }> {
    const params = new URLSearchParams({
      user_id: userId,
      limit: limit.toString(),
    });
    return apiRequest(`${API_ENDPOINTS.OUTFIT_HISTORY}?${params}`);
  },
};

// System API functions
export const systemAPI = {
  async healthCheck(): Promise<{ status: string; database: string }> {
    return apiRequest(API_ENDPOINTS.HEALTH);
  },
};
