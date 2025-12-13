import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  TrendingUp,
  Sparkles,
  RefreshCw,
  Loader2,
  AlertCircle,
  Calendar,
  ArrowUp,
  Palette,
  Shirt,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { trendsAPI, closetAPI } from "../services/api";
import type { GlobalTrend, ClosetItem } from "../types";
import { Link } from "react-router-dom";

export default function TrendsDashboard() {
  const { user } = useAuth();
  const [trends, setTrends] = useState<GlobalTrend | null>(null);
  const [trendingItems, setTrendingItems] = useState<ClosetItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);
  const [error, setError] = useState("");

  const loadData = async () => {
    try {
      setLoading(true);
      setError("");

      // Load current trends
      const trendsResponse = await trendsAPI.getCurrentTrends();
      setTrends(trendsResponse.trends);

      // Load trending items from user's closet
      if (user) {
        const itemsResponse = await closetAPI.getTrendingItems(
          user.id,
          0.6,
          12
        );
        console.log("Trending Items Response:", itemsResponse);
        console.log(
          "Items with image data:",
          itemsResponse.items?.map((item) => ({
            item_id: item.item_id,
            has_image_data: !!item.image_data,
            full_url: item.image_data?.full_url,
            file_id: item.image_data?.file_id,
          }))
        );
        setTrendingItems(itemsResponse.items || []);
      }
    } catch (err) {
      setError("Failed to load trends data");
      console.error("Error loading trends:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const handleUpdateTrends = async () => {
    try {
      setUpdating(true);
      await trendsAPI.updateTrends();

      // Update scores for user's items
      if (user) {
        await trendsAPI.updateScores(user.id);
      }

      // Reload data
      await loadData();
    } catch (err) {
      console.error("Error updating trends:", err);
      alert("Failed to update trends");
    } finally {
      setUpdating(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-linear-to-br from-black via-purple-950/20 to-black flex items-center justify-center">
        <Loader2 className="h-12 w-12 animate-spin text-purple-500" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-linear-to-br from-black via-purple-950/20 to-black">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <div className="flex items-center justify-between mb-6">
            <div>
              <h1 className="text-4xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-purple-400 to-pink-400 mb-2">
                Fashion Trends
              </h1>
              <p className="text-gray-400">
                Stay updated with the latest fashion insights
              </p>
            </div>
            <button
              onClick={handleUpdateTrends}
              disabled={updating}
              className="px-6 py-3 bg-gradient-to-r from-purple-500 to-pink-600 rounded-xl text-white font-medium hover:shadow-lg hover:shadow-purple-500/50 transition-all flex items-center gap-2 disabled:opacity-50"
            >
              {updating ? (
                <Loader2 className="h-5 w-5 animate-spin" />
              ) : (
                <RefreshCw className="h-5 w-5" />
              )}
              Update Trends
            </button>
          </div>
        </motion.div>

        {/* Error Message */}
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-6 p-4 bg-red-500/10 border border-red-500/30 rounded-xl flex items-center gap-3"
          >
            <AlertCircle className="h-5 w-5 text-red-400" />
            <p className="text-red-400">{error}</p>
          </motion.div>
        )}

        {/* Current Trends Overview */}
        {trends && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="bg-black/40 backdrop-blur-xl rounded-3xl p-8 border border-white/10 mb-8"
          >
            <div className="flex items-center gap-3 mb-6">
              <div className="p-3 bg-linear-to-br from-purple-500 to-pink-600 rounded-xl">
                <Sparkles className="h-6 w-6 text-white" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-white">
                  What's Trending
                </h2>
                {trends.created_at && (
                  <p className="text-gray-400 text-sm flex items-center gap-1 mt-1">
                    <Calendar className="h-4 w-4" />
                    Updated {new Date(trends.created_at).toLocaleDateString()}
                  </p>
                )}
              </div>
            </div>

            {/* Trend Summary */}
            {trends.overall_summary && (
              <p className="text-gray-300 text-lg leading-relaxed mb-6">
                {trends.overall_summary}
              </p>
            )}

            {/* Trend Variables */}
            {trends.trend_variables && trends.trend_variables.length > 0 && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {trends.trend_variables.slice(0, 6).map((variable, index) => (
                  <motion.div
                    key={index}
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ delay: 0.2 + index * 0.1 }}
                    className="bg-white/5 rounded-xl p-4 border border-white/10"
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-gray-400 text-sm">
                        {variable.type || variable.variable_type || "Unknown"}
                      </span>
                      {getTypeIcon(variable.type || variable.variable_type)}
                    </div>
                    <p className="text-white font-semibold text-lg capitalize">
                      {variable.value || "N/A"}
                    </p>
                    {variable.confidence && (
                      <div className="mt-2 flex items-center gap-2">
                        <div className="flex-1 h-2 bg-white/10 rounded-full overflow-hidden">
                          <motion.div
                            initial={{ width: 0 }}
                            animate={{ width: `${variable.confidence * 100}%` }}
                            transition={{
                              delay: 0.5 + index * 0.1,
                              duration: 0.5,
                            }}
                            className="h-full bg-gradient-to-r from-purple-500 to-pink-600 rounded-full"
                          />
                        </div>
                        <span className="text-xs text-gray-400">
                          {(variable.confidence * 100).toFixed(0)}%
                        </span>
                      </div>
                    )}
                  </motion.div>
                ))}
              </div>
            )}

            {/* Keywords */}
            {trends.keywords && trends.keywords.length > 0 && (
              <div className="mt-6">
                <h3 className="text-white font-semibold mb-3">
                  Trending Keywords
                </h3>
                <div className="flex flex-wrap gap-2">
                  {trends.keywords.slice(0, 15).map((keyword, index) => (
                    <motion.span
                      key={index}
                      initial={{ opacity: 0, scale: 0.8 }}
                      animate={{ opacity: 1, scale: 1 }}
                      transition={{ delay: 0.5 + index * 0.05 }}
                      className="px-3 py-1 bg-purple-500/20 border border-purple-500/30 rounded-full text-purple-300 text-sm"
                    >
                      {keyword}
                    </motion.span>
                  ))}
                </div>
              </div>
            )}
          </motion.div>
        )}

        {/* Your Trending Items */}
        {trendingItems.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                <ArrowUp className="h-6 w-6 text-purple-400" />
                Your Trending Items
              </h2>
              <Link
                to="/closet"
                className="text-purple-400 hover:text-purple-300 transition-colors text-sm font-medium"
              >
                View All →
              </Link>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
              {trendingItems.map((item, index) => (
                <motion.div
                  key={item.item_id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 + index * 0.05 }}
                >
                  <Link to={`/closet/${item.item_id}`}>
                    <div className="group bg-black/40 backdrop-blur-xl rounded-2xl overflow-hidden border border-white/10 hover:border-purple-500/50 transition-all duration-300 hover:scale-105 cursor-pointer">
                      {/* Image */}
                      <div className="relative aspect-square bg-white/5 overflow-hidden">
                        {item.image_data?.full_url ? (
                          <img
                            src={item.image_data.full_url}
                            alt={item.meta?.type || "Clothing item"}
                            className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
                            onError={(e) => {
                              console.error("Image load error:", {
                                url: item.image_data?.full_url,
                                file_id: item.image_data?.file_id,
                                item_id: item.item_id,
                              });
                              e.currentTarget.src =
                                'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="100" height="100"%3E%3Crect fill="%23374151" width="100" height="100"/%3E%3C/svg%3E';
                            }}
                            onLoad={() => {
                              console.log(
                                "Image loaded successfully:",
                                item.image_data?.full_url
                              );
                            }}
                          />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center">
                            <Shirt className="h-12 w-12 text-gray-600" />
                            <p className="text-xs text-gray-500 mt-2">
                              No image
                            </p>
                          </div>
                        )}

                        {/* Trend Score Badge */}
                        <div className="absolute top-3 right-3 px-3 py-1 bg-gradient-to-r from-purple-500 to-pink-600 rounded-full flex items-center gap-1 shadow-lg">
                          <TrendingUp className="h-3 w-3 text-white" />
                          <span className="text-xs font-bold text-white">
                            {(item.current_trend_score! * 100).toFixed(0)}%
                          </span>
                        </div>
                      </div>

                      {/* Info */}
                      <div className="p-4">
                        <span className="text-sm font-medium text-purple-400">
                          {item.meta?.type || "Unknown"}
                        </span>
                        <h3 className="text-white font-semibold mt-1 group-hover:text-purple-300 transition-colors line-clamp-1">
                          {item.meta?.color} {item.meta?.material || ""}
                        </h3>
                      </div>
                    </div>
                  </Link>
                </motion.div>
              ))}
            </div>
          </motion.div>
        )}

        {/* No Trending Items */}
        {trendingItems.length === 0 && !loading && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="bg-black/40 backdrop-blur-xl rounded-3xl p-12 border border-white/10 text-center"
          >
            <div className="w-20 h-20 rounded-full bg-purple-500/10 flex items-center justify-center mx-auto mb-6">
              <TrendingUp className="h-10 w-10 text-purple-400" />
            </div>
            <h3 className="text-2xl font-bold text-white mb-3">
              No trending items yet
            </h3>
            <p className="text-gray-400 mb-8 max-w-md mx-auto">
              Upload more items to your closet and we'll analyze which ones
              match current fashion trends
            </p>
            <Link
              to="/upload"
              className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-purple-500 to-pink-600 rounded-xl text-white font-medium hover:shadow-lg hover:shadow-purple-500/50 transition-all"
            >
              <Shirt className="h-5 w-5" />
              Upload Items
            </Link>
          </motion.div>
        )}
      </div>
    </div>
  );
}

function getTypeIcon(type: string) {
  if (!type) {
    return <Sparkles className="h-5 w-5 text-cyan-400" />;
  }

  switch (type.toLowerCase()) {
    case "color":
      return <Palette className="h-5 w-5 text-purple-400" />;
    case "silhouette":
    case "style":
      return <Shirt className="h-5 w-5 text-pink-400" />;
    default:
      return <Sparkles className="h-5 w-5 text-cyan-400" />;
  }
}
