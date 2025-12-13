// Type definitions for the CAFE system

export interface ItemMetadata {
  type: string;
  color: string;
  material?: string;
  pattern?: string;
  fit?: string;
  occasion?: string[];
  style?: string;
  brand?: string;
  season?: string[];
}

export interface UsageStats {
  times_worn: number;
  last_worn?: string;
  user_rating?: number;
  favorite: boolean;
}

export interface ClosetItem {
  item_id: string;
  user_id: string;
  image_url: string;
  thumbnail_url?: string;
  image_data?: {
    file_id: string;
    full_url: string;
    thumbnail_url?: string;
  };
  meta: ItemMetadata;
  embedding: number[];
  usage_stats: UsageStats;
  current_trend_score: number;
  created_at: string;
  updated_at: string;
  recommendation_score?: number;
  score_components?: {
    user_preference: number;
    trend_affinity: number;
    last_worn_decay: number;
  };
}

export interface TrendVariable {
  variable_type: string;
  type?: string; // Alias for variable_type
  value: string;
  confidence: number;
  description?: string;
}

export interface GlobalTrend {
  trend_id: string;
  week_identifier: string;
  sources: string[];
  keywords: string[];
  trend_variables: TrendVariable[];
  overall_summary?: string;
  embedding: number[];
  created_at: string;
  expires_at?: string;
}

export interface OutfitRecommendation {
  status: string;
  occasion: string;
  items: ClosetItem[];
  items_by_category?: Record<string, ClosetItem>;
  styling_advice: string;
  trend_context?: string;
  confidence_score: number;
  created_at: string;
}

export interface ClosetStats {
  total_items: number;
  items_by_category: { _id: string; count: number }[];
  most_worn: ClosetItem[];
  favorites_count: number;
  avg_trend_score?: number;
  most_worn_category?: string;
}
