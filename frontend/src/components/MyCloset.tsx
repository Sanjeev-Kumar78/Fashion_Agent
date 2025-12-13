import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { Link, useLocation } from "react-router-dom";
import {
  Shirt,
  Search,
  Filter,
  TrendingUp,
  Heart,
  Loader2,
  Upload,
  AlertCircle,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { closetAPI } from "../services/api";
import type { ClosetItem } from "../types";
import { cn } from "../lib/utils";

export default function MyCloset() {
  const { user } = useAuth();
  const location = useLocation();
  const [items, setItems] = useState<ClosetItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [filterType, setFilterType] = useState<string>("");
  const [error, setError] = useState("");

  useEffect(() => {
    if (user) {
      loadItems();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user, filterType, location.state]);

  const loadItems = async () => {
    if (!user) return;

    try {
      setLoading(true);
      const filters = filterType ? { item_type: filterType } : undefined;
      const response = await closetAPI.getItems(user.id, filters);
      setItems(response.items || []);
      setError("");
    } catch (err) {
      setError("Failed to load closet items");
      console.error("Error loading items:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!user || !searchQuery.trim()) {
      loadItems();
      return;
    }

    try {
      setLoading(true);
      const response = await closetAPI.searchItems(user.id, searchQuery);
      setItems(response.items || []);
      setError("");
    } catch (err) {
      setError("Search failed");
      console.error("Error searching items:", err);
    } finally {
      setLoading(false);
    }
  };

  const categories = [
    "All",
    "Top",
    "Bottom",
    "Dress",
    "Outerwear",
    "Shoes",
    "Accessories",
  ];

  const filteredItems = items;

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
                My Closet
              </h1>
              <p className="text-gray-400">
                {items.length} {items.length === 1 ? "item" : "items"} in your
                collection
              </p>
            </div>
            <Link
              to="/upload"
              className="px-6 py-3 bg-gradient-to-r from-purple-500 to-pink-600 rounded-xl text-white font-medium hover:shadow-lg hover:shadow-purple-500/50 transition-all flex items-center gap-2"
            >
              <Upload className="h-5 w-5" />
              Add Item
            </Link>
          </div>

          {/* Search Bar */}
          <div className="flex gap-3 mb-6">
            <div className="flex-1 relative">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="text"
                placeholder="Search your closet..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                className="w-full pl-12 pr-4 py-3 bg-black/40 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50 focus:ring-2 focus:ring-purple-500/20 transition-all"
              />
            </div>
            <button
              onClick={handleSearch}
              className="px-6 py-3 bg-purple-500/20 border border-purple-500/50 rounded-xl text-purple-300 font-medium hover:bg-purple-500/30 transition-all"
            >
              Search
            </button>
          </div>

          {/* Filter Categories */}
          <div className="flex items-center gap-3 overflow-x-auto pb-2">
            <Filter className="h-5 w-5 text-gray-400 flex-shrink-0" />
            {categories.map((category) => (
              <button
                key={category}
                onClick={() =>
                  setFilterType(category === "All" ? "" : category)
                }
                className={cn(
                  "px-4 py-2 rounded-lg font-medium transition-all whitespace-nowrap",
                  filterType === (category === "All" ? "" : category)
                    ? "bg-gradient-to-r from-purple-500 to-pink-600 text-white shadow-lg shadow-purple-500/30"
                    : "bg-white/5 text-gray-400 hover:text-white hover:bg-white/10"
                )}
              >
                {category}
              </button>
            ))}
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

        {/* Loading State */}
        {loading && (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="h-12 w-12 animate-spin text-purple-500" />
          </div>
        )}

        {/* Empty State */}
        {!loading && filteredItems.length === 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center py-20"
          >
            <div className="w-20 h-20 rounded-full bg-purple-500/10 flex items-center justify-center mx-auto mb-6">
              <Shirt className="h-10 w-10 text-purple-400" />
            </div>
            <h3 className="text-2xl font-bold text-white mb-3">No items yet</h3>
            <p className="text-gray-400 mb-8 max-w-md mx-auto">
              Start building your digital closet by uploading your first
              clothing item
            </p>
            <Link
              to="/upload"
              className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-purple-500 to-pink-600 rounded-xl text-white font-medium hover:shadow-lg hover:shadow-purple-500/50 transition-all"
            >
              <Upload className="h-5 w-5" />
              Upload Your First Item
            </Link>
          </motion.div>
        )}

        {/* Items Grid */}
        {!loading && filteredItems.length > 0 && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.2 }}
            className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6"
          >
            {filteredItems.map((item, index) => (
              <motion.div
                key={item.item_id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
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
                            e.currentTarget.src =
                              'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="100" height="100"%3E%3Crect fill="%23374151" width="100" height="100"/%3E%3C/svg%3E';
                          }}
                        />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center">
                          <Shirt className="h-12 w-12 text-gray-600" />
                        </div>
                      )}

                      {/* Trend Score Badge */}
                      {item.current_trend_score !== undefined &&
                        item.current_trend_score > 0.6 && (
                          <div className="absolute top-3 right-3 px-3 py-1 bg-gradient-to-r from-purple-500 to-pink-600 rounded-full flex items-center gap-1 shadow-lg">
                            <TrendingUp className="h-3 w-3 text-white" />
                            <span className="text-xs font-bold text-white">
                              {(item.current_trend_score * 100).toFixed(0)}%
                            </span>
                          </div>
                        )}

                      {/* Favorite Badge */}
                      {item.usage_stats?.favorite && (
                        <div className="absolute top-3 left-3 w-8 h-8 bg-red-500/80 backdrop-blur-sm rounded-full flex items-center justify-center shadow-lg">
                          <Heart className="h-4 w-4 text-white fill-white" />
                        </div>
                      )}
                    </div>

                    {/* Info */}
                    <div className="p-4">
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium text-purple-400">
                          {item.meta?.type || "Unknown"}
                        </span>
                        {item.usage_stats?.times_worn !== undefined && (
                          <span className="text-xs text-gray-500">
                            Worn {item.usage_stats.times_worn}x
                          </span>
                        )}
                      </div>
                      <h3 className="text-white font-semibold mb-1 group-hover:text-purple-300 transition-colors line-clamp-1">
                        {item.meta?.color} {item.meta?.material || ""}
                      </h3>
                      <p className="text-gray-400 text-sm line-clamp-1">
                        {item.meta?.style || "No style info"}
                      </p>
                    </div>
                  </div>
                </Link>
              </motion.div>
            ))}
          </motion.div>
        )}
      </div>
    </div>
  );
}
