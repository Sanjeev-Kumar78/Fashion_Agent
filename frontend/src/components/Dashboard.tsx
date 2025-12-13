import { useState, useEffect, useCallback } from "react";
import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import {
  Sparkles,
  Upload,
  TrendingUp,
  Shirt,
  Clock,
  Star,
  ArrowRight,
  Loader2,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { closetAPI } from "../services/api";
import type { ClosetStats } from "../types";

export default function Dashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState<ClosetStats | null>(null);
  const [loading, setLoading] = useState(true);

  const loadStats = useCallback(async () => {
    if (!user) return;

    try {
      const data = await closetAPI.getStats(user.id);
      setStats(data);
    } catch (error) {
      // Ignore stats loading errors
      console.error("Failed to load closet stats:", error);
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => {
    if (user) {
      loadStats();
    }
  }, [user, loadStats]);

  const quickActions = [
    {
      icon: <Upload className="h-6 w-6" />,
      title: "Add Item",
      description: "Upload new clothing",
      link: "/upload",
      gradient: "from-purple-500 to-pink-600",
    },
    {
      icon: <Sparkles className="h-6 w-6" />,
      title: "Get Outfit",
      description: "AI recommendations",
      link: "/outfit",
      gradient: "from-pink-500 to-rose-600",
    },
    {
      icon: <Shirt className="h-6 w-6" />,
      title: "My Closet",
      description: "View all items",
      link: "/closet",
      gradient: "from-blue-500 to-cyan-600",
    },
    {
      icon: <TrendingUp className="h-6 w-6" />,
      title: "Trends",
      description: "Fashion insights",
      link: "/trends",
      gradient: "from-orange-500 to-amber-600",
    },
  ];

  return (
    <div className="min-h-screen bg-linear-to-br from-black via-purple-950/20 to-black">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Welcome Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <h1 className="text-4xl md:text-5xl font-bold bg-clip-text text-transparent bg-linear-to-r from-purple-400 via-pink-400 to-purple-400 mb-3">
            Welcome back, {user?.name}! ✨
          </h1>
          <p className="text-gray-400 text-lg">
            Ready to create your perfect outfit?
          </p>
        </motion.div>

        {/* Stats Overview */}
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="h-8 w-8 animate-spin text-purple-500" />
          </div>
        ) : stats ? (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12"
          >
            <div className="bg-black/40 backdrop-blur-xl rounded-2xl p-6 border border-white/10">
              <div className="flex items-center justify-between mb-2">
                <span className="text-gray-400 text-sm">Total Items</span>
                <Shirt className="h-5 w-5 text-purple-400" />
              </div>
              <div className="text-3xl font-bold text-white">
                {stats.total_items || 0}
              </div>
            </div>

            <div className="bg-black/40 backdrop-blur-xl rounded-2xl p-6 border border-white/10">
              <div className="flex items-center justify-between mb-2">
                <span className="text-gray-400 text-sm">Avg Trend Score</span>
                <TrendingUp className="h-5 w-5 text-pink-400" />
              </div>
              <div className="text-3xl font-bold text-white">
                {stats.avg_trend_score
                  ? (stats.avg_trend_score * 100).toFixed(0)
                  : 0}
                %
              </div>
            </div>

            <div className="bg-black/40 backdrop-blur-xl rounded-2xl p-6 border border-white/10">
              <div className="flex items-center justify-between mb-2">
                <span className="text-gray-400 text-sm">Most Worn</span>
                <Star className="h-5 w-5 text-amber-400" />
              </div>
              <div className="text-3xl font-bold text-white">
                {stats.most_worn_category || "N/A"}
              </div>
            </div>
          </motion.div>
        ) : null}

        {/* Quick Actions */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mb-12"
        >
          <h2 className="text-2xl font-bold text-white mb-6">Quick Actions</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {quickActions.map((action, index) => (
              <motion.div
                key={action.title}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 + index * 0.1 }}
              >
                <Link to={action.link}>
                  <div className="group bg-black/40 backdrop-blur-xl rounded-2xl p-6 border border-white/10 hover:border-purple-500/50 transition-all duration-300 hover:scale-105 cursor-pointer">
                    <div
                      className={`w-12 h-12 rounded-xl bg-linear-to-br ${action.gradient} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform duration-300 shadow-lg`}
                    >
                      {action.icon}
                    </div>
                    <h3 className="text-xl font-bold text-white mb-2 group-hover:text-purple-300 transition-colors">
                      {action.title}
                    </h3>
                    <p className="text-gray-400 text-sm mb-4">
                      {action.description}
                    </p>
                    <div className="flex items-center text-purple-400 text-sm font-medium group-hover:translate-x-1 transition-transform">
                      <span>Get started</span>
                      <ArrowRight className="h-4 w-4 ml-1" />
                    </div>
                  </div>
                </Link>
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Recent Activity */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          className="bg-black/40 backdrop-blur-xl rounded-2xl p-8 border border-white/10"
        >
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
              <Clock className="h-6 w-6 text-purple-400" />
              Getting Started
            </h2>
          </div>
          <div className="space-y-4">
            <div className="flex items-center gap-4 p-4 bg-white/5 rounded-xl border border-white/5">
              <div className="w-2 h-2 rounded-full bg-purple-500"></div>
              <div className="flex-1">
                <p className="text-white font-medium">
                  Upload your first clothing item
                </p>
                <p className="text-gray-400 text-sm">
                  Start building your digital closet
                </p>
              </div>
              <Link
                to="/upload"
                className="px-4 py-2 bg-linear-to-r from-purple-500 to-pink-600 rounded-lg text-white font-medium hover:shadow-lg hover:shadow-purple-500/50 transition-all"
              >
                Upload
              </Link>
            </div>
            <div className="flex items-center gap-4 p-4 bg-white/5 rounded-xl border border-white/5">
              <div className="w-2 h-2 rounded-full bg-pink-500"></div>
              <div className="flex-1">
                <p className="text-white font-medium">
                  Generate your first outfit
                </p>
                <p className="text-gray-400 text-sm">
                  Get AI-powered recommendations
                </p>
              </div>
              <Link
                to="/outfit"
                className="px-4 py-2 bg-linear-to-r from-pink-500 to-rose-600 rounded-lg text-white font-medium hover:shadow-lg hover:shadow-pink-500/50 transition-all"
              >
                Try Now
              </Link>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
