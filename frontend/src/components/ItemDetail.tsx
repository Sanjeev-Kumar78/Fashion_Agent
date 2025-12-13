import { useState, useEffect } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowLeft,
  Heart,
  TrendingUp,
  Calendar,
  Star,
  Trash2,
  Sparkles,
  Shirt,
  Loader2,
  AlertCircle,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { closetAPI } from "../services/api";
import type { ClosetItem } from "../types";
import { cn } from "../lib/utils";

export default function ItemDetail() {
  const { itemId } = useParams<{ itemId: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [item, setItem] = useState<ClosetItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [updating, setUpdating] = useState(false);
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    if (user && itemId) {
      loadItem();
    }
  }, [user, itemId]);

  const loadItem = async () => {
    if (!user || !itemId) return;

    try {
      setLoading(true);
      const response = await closetAPI.getItem(itemId, user.id);
      setItem(response.item);
      setError("");
    } catch (err) {
      setError("Failed to load item details");
      console.error("Error loading item:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleToggleFavorite = async () => {
    if (!user || !itemId || !item) return;

    try {
      setUpdating(true);
      const newFavoriteState = !item.usage_stats?.favorite;
      await closetAPI.updateItem(itemId, user.id, {
        favorite: newFavoriteState,
      });

      // Update local state
      setItem({
        ...item,
        usage_stats: {
          ...item.usage_stats!,
          favorite: newFavoriteState,
        },
      });
    } catch (err) {
      console.error("Error updating favorite:", err);
    } finally {
      setUpdating(false);
    }
  };

  const handleRate = async (rating: number) => {
    if (!user || !itemId || !item) return;

    try {
      setUpdating(true);
      await closetAPI.updateItem(itemId, user.id, { rating });

      // Update local state
      setItem({
        ...item,
        usage_stats: {
          ...item.usage_stats!,
          user_rating: rating,
        },
      });
    } catch (err) {
      console.error("Error updating rating:", err);
    } finally {
      setUpdating(false);
    }
  };

  const handleDelete = async () => {
    if (!user || !itemId) return;
    if (!confirm("Are you sure you want to delete this item?")) return;

    try {
      setDeleting(true);
      await closetAPI.deleteItem(itemId, user.id);
      navigate("/closet");
    } catch (err) {
      console.error("Error deleting item:", err);
      alert("Failed to delete item");
    } finally {
      setDeleting(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-black via-purple-950/20 to-black flex items-center justify-center">
        <Loader2 className="h-12 w-12 animate-spin text-purple-500" />
      </div>
    );
  }

  if (error || !item) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-black via-purple-950/20 to-black">
        <div className="max-w-4xl mx-auto px-4 py-12">
          <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-6 flex items-center gap-3">
            <AlertCircle className="h-6 w-6 text-red-400" />
            <p className="text-red-400">{error || "Item not found"}</p>
          </div>
          <Link
            to="/closet"
            className="mt-6 inline-flex items-center gap-2 text-purple-400 hover:text-purple-300 transition-colors"
          >
            <ArrowLeft className="h-5 w-5" />
            Back to Closet
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-black via-purple-950/20 to-black">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Back Button */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="mb-8"
        >
          <Link
            to="/closet"
            className="inline-flex items-center gap-2 text-gray-400 hover:text-white transition-colors"
          >
            <ArrowLeft className="h-5 w-5" />
            Back to Closet
          </Link>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Image Section */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            className="bg-black/40 backdrop-blur-xl rounded-3xl overflow-hidden border border-white/10"
          >
            <div className="aspect-square bg-white/5 relative">
              {item.image_data?.full_url ? (
                <img
                  src={item.image_data.full_url}
                  alt={item.meta?.type || "Clothing item"}
                  className="w-full h-full object-cover"
                  onError={(e) => {
                    e.currentTarget.src =
                      'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="400" height="400"%3E%3Crect fill="%23374151" width="400" height="400"/%3E%3C/svg%3E';
                  }}
                />
              ) : (
                <div className="w-full h-full flex items-center justify-center">
                  <Shirt className="h-24 w-24 text-gray-600" />
                </div>
              )}

              {/* Trend Score Badge */}
              {item.current_trend_score !== undefined && (
                <div className="absolute top-6 right-6 px-4 py-2 bg-gradient-to-r from-purple-500 to-pink-600 rounded-full flex items-center gap-2 shadow-xl">
                  <TrendingUp className="h-5 w-5 text-white" />
                  <span className="text-sm font-bold text-white">
                    {(item.current_trend_score * 100).toFixed(0)}% Trendy
                  </span>
                </div>
              )}
            </div>
          </motion.div>

          {/* Details Section */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="space-y-6"
          >
            {/* Header */}
            <div className="bg-black/40 backdrop-blur-xl rounded-3xl p-8 border border-white/10">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <span className="text-purple-400 text-sm font-medium">
                    {item.meta?.type || "Unknown Type"}
                  </span>
                  <h1 className="text-3xl font-bold text-white mt-2">
                    {item.meta?.color} {item.meta?.material || "Item"}
                  </h1>
                </div>
                <button
                  onClick={handleToggleFavorite}
                  disabled={updating}
                  className={cn(
                    "w-12 h-12 rounded-full flex items-center justify-center transition-all",
                    item.usage_stats?.favorite
                      ? "bg-red-500 hover:bg-red-600"
                      : "bg-white/10 hover:bg-white/20"
                  )}
                >
                  <Heart
                    className={cn(
                      "h-6 w-6",
                      item.usage_stats?.favorite
                        ? "text-white fill-white"
                        : "text-gray-400"
                    )}
                  />
                </button>
              </div>

              {/* Metadata */}
              <div className="grid grid-cols-2 gap-4 mt-6">
                <div>
                  <p className="text-gray-400 text-sm mb-1">Style</p>
                  <p className="text-white font-medium">
                    {item.meta?.style || "N/A"}
                  </p>
                </div>
                <div>
                  <p className="text-gray-400 text-sm mb-1">Pattern</p>
                  <p className="text-white font-medium">
                    {item.meta?.pattern || "N/A"}
                  </p>
                </div>
                <div>
                  <p className="text-gray-400 text-sm mb-1">Fit</p>
                  <p className="text-white font-medium">
                    {item.meta?.fit || "N/A"}
                  </p>
                </div>
                <div>
                  <p className="text-gray-400 text-sm mb-1">Season</p>
                  <p className="text-white font-medium">
                    {item.meta?.season?.join(", ") || "N/A"}
                  </p>
                </div>
              </div>

              {/* Occasions */}
              {item.meta?.occasion && item.meta.occasion.length > 0 && (
                <div className="mt-6">
                  <p className="text-gray-400 text-sm mb-2">Best for</p>
                  <div className="flex flex-wrap gap-2">
                    {item.meta.occasion.map((occ) => (
                      <span
                        key={occ}
                        className="px-3 py-1 bg-purple-500/20 border border-purple-500/30 rounded-full text-purple-300 text-sm"
                      >
                        {occ}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Usage Stats */}
            <div className="bg-black/40 backdrop-blur-xl rounded-3xl p-8 border border-white/10">
              <h2 className="text-xl font-bold text-white mb-6 flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-purple-400" />
                Usage & Rating
              </h2>

              <div className="grid grid-cols-2 gap-6 mb-6">
                <div>
                  <div className="flex items-center gap-2 text-gray-400 text-sm mb-2">
                    <Calendar className="h-4 w-4" />
                    Times Worn
                  </div>
                  <p className="text-2xl font-bold text-white">
                    {item.usage_stats?.times_worn || 0}
                  </p>
                </div>
                <div>
                  <div className="flex items-center gap-2 text-gray-400 text-sm mb-2">
                    <TrendingUp className="h-4 w-4" />
                    Trend Score
                  </div>
                  <p className="text-2xl font-bold text-white">
                    {item.current_trend_score
                      ? (item.current_trend_score * 100).toFixed(0)
                      : 0}
                    %
                  </p>
                </div>
              </div>

              {/* Star Rating */}
              <div>
                <p className="text-gray-400 text-sm mb-3">Your Rating</p>
                <div className="flex gap-2">
                  {[1, 2, 3, 4, 5].map((rating) => (
                    <button
                      key={rating}
                      onClick={() => handleRate(rating)}
                      disabled={updating}
                      className="transition-transform hover:scale-110 disabled:opacity-50"
                    >
                      <Star
                        className={cn(
                          "h-8 w-8",
                          (item.usage_stats?.user_rating || 0) >= rating
                            ? "text-yellow-400 fill-yellow-400"
                            : "text-gray-600"
                        )}
                      />
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Actions */}
            <div className="flex gap-4">
              <button
                onClick={handleDelete}
                disabled={deleting}
                className="flex-1 px-6 py-3 bg-red-500/20 border border-red-500/50 rounded-xl text-red-400 font-medium hover:bg-red-500/30 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
              >
                {deleting ? (
                  <Loader2 className="h-5 w-5 animate-spin" />
                ) : (
                  <>
                    <Trash2 className="h-5 w-5" />
                    Delete Item
                  </>
                )}
              </button>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
}
