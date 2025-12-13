import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Sparkles,
  Loader2,
  TrendingUp,
  Calendar,
  Briefcase,
  PartyPopper,
  ShoppingBag,
  Shirt,
  Heart,
  Plane,
  Coffee,
} from "lucide-react";
import { recommendationsAPI } from "../services/api";
import type { OutfitRecommendation } from "../types";
import { cn } from "../lib/utils";

interface OutfitGeneratorProps {
  userId: string;
}

const occasionIcons: Record<string, React.ReactNode> = {
  Brunch: <Coffee className="h-5 w-5" />,
  Work: <Briefcase className="h-5 w-5" />,
  Party: <PartyPopper className="h-5 w-5" />,
  Casual: <Shirt className="h-5 w-5" />,
  Formal: <Sparkles className="h-5 w-5" />,
  "Date Night": <Heart className="h-5 w-5" />,
  Gym: <TrendingUp className="h-5 w-5" />,
  Travel: <Plane className="h-5 w-5" />,
  Wedding: <PartyPopper className="h-5 w-5" />,
  Interview: <Briefcase className="h-5 w-5" />,
};

export default function OutfitGenerator({ userId }: OutfitGeneratorProps) {
  const [occasion, setOccasion] = useState("");
  const [loading, setLoading] = useState(false);
  const [outfit, setOutfit] = useState<OutfitRecommendation | null>(null);
  const [error, setError] = useState("");

  const occasions = [
    "Brunch",
    "Work",
    "Party",
    "Casual",
    "Formal",
    "Date Night",
    "Gym",
    "Travel",
    "Wedding",
    "Interview",
  ];

  const handleGenerate = async () => {
    if (!occasion) {
      setError("Please select an occasion");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const result = await recommendationsAPI.getOutfit(userId, occasion);
      setOutfit(result);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to generate outfit"
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-black/40 backdrop-blur-xl rounded-3xl shadow-2xl shadow-purple-500/10 p-8 md:p-10 border border-white/10"
      >
        <div className="flex items-center gap-3 mb-8">
          <div className="p-3 bg-linear-to-br from-purple-500 to-pink-600 rounded-2xl shadow-lg shadow-purple-500/50">
            <ShoppingBag className="h-6 w-6 text-white" />
          </div>
          <h2 className="text-3xl font-bold bg-clip-text text-transparent bg-linear-to-r from-purple-400 to-pink-400">
            What Should I Wear?
          </h2>
        </div>

        {/* Occasion Selection */}
        <div className="mb-8">
          <label className="text-sm font-semibold text-gray-300 mb-4 flex items-center gap-2">
            <Calendar className="h-4 w-4" />
            Select Occasion
          </label>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
            {occasions.map((occ) => (
              <motion.button
                key={occ}
                onClick={() => setOccasion(occ)}
                whileHover={{ scale: 1.05, y: -2 }}
                whileTap={{ scale: 0.95 }}
                className={cn(
                  "group relative px-4 py-4 rounded-xl border-2 transition-all duration-300",
                  occasion === occ
                    ? "border-purple-500 bg-linear-to-br from-purple-500/20 to-pink-500/20 shadow-lg shadow-purple-500/30"
                    : "border-white/10 hover:border-purple-400/50 hover:bg-white/5"
                )}
              >
                {occasion === occ && (
                  <motion.div
                    layoutId="selectedOccasion"
                    className="absolute inset-0 bg-linear-to-br from-purple-500/10 to-pink-500/10 rounded-xl"
                    transition={{ type: "spring", bounce: 0.2, duration: 0.6 }}
                  />
                )}
                <div className="relative flex flex-col items-center gap-2">
                  <div
                    className={cn(
                      "transition-colors duration-300",
                      occasion === occ
                        ? "text-purple-400"
                        : "text-gray-500 group-hover:text-purple-400"
                    )}
                  >
                    {occasionIcons[occ]}
                  </div>
                  <span
                    className={cn(
                      "text-sm font-medium transition-colors duration-300",
                      occasion === occ
                        ? "text-purple-300"
                        : "text-gray-400 group-hover:text-gray-200"
                    )}
                  >
                    {occ}
                  </span>
                </div>
              </motion.button>
            ))}
          </div>
        </div>

        {/* Generate Button */}
        <motion.button
          onClick={handleGenerate}
          disabled={loading || !occasion}
          whileHover={{ scale: loading ? 1 : 1.02 }}
          whileTap={{ scale: loading ? 1 : 0.98 }}
          className={cn(
            "w-full font-semibold py-5 px-6 rounded-2xl transition-all duration-300 text-lg shadow-lg",
            "flex items-center justify-center gap-3",
            loading || !occasion
              ? "bg-gray-800 cursor-not-allowed text-gray-600 border border-white/10"
              : "bg-linear-to-r from-purple-600 to-fuchsia-600 hover:from-purple-700 hover:to-fuchsia-700 text-white shadow-purple-500/50 hover:shadow-purple-500/60 border border-white/20"
          )}
        >
          {loading ? (
            <>
              <Loader2 className="h-5 w-5 animate-spin" />
              <span>Creating Your Perfect Outfit...</span>
            </>
          ) : (
            <>
              <Sparkles className="h-5 w-5" />
              <span>Generate Outfit</span>
            </>
          )}
        </motion.button>

        {/* Error Message */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -10, height: 0 }}
              animate={{ opacity: 1, y: 0, height: "auto" }}
              exit={{ opacity: 0, y: -10, height: 0 }}
              className="mt-4 p-4 bg-red-500/10 border-2 border-red-500/30 rounded-xl text-red-400 flex items-start gap-3 backdrop-blur-sm"
            >
              <div className="p-1 bg-red-500/20 rounded-full">
                <svg
                  className="w-4 h-4"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path
                    fillRule="evenodd"
                    d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                    clipRule="evenodd"
                  />
                </svg>
              </div>
              <p className="font-medium">{error}</p>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Outfit Display */}
        <AnimatePresence mode="wait">
          {outfit && outfit.status === "success" && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="mt-8"
            >
              <div className="border-t-2 border-white/10 pt-8">
                <motion.div
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.2 }}
                  className="flex items-center gap-3 mb-6"
                >
                  <div className="p-2 bg-linear-to-br from-purple-500 to-fuchsia-600 rounded-xl shadow-lg shadow-purple-500/40">
                    <Sparkles className="h-5 w-5 text-white" />
                  </div>
                  <h3 className="text-2xl font-bold bg-linear-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                    Your Outfit for {outfit.occasion}
                  </h3>
                </motion.div>

                {/* Confidence Score */}
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.3 }}
                  className="mb-8 p-6 bg-black/40 backdrop-blur-xl rounded-2xl border border-white/10"
                >
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-sm font-semibold text-purple-300 flex items-center gap-2">
                      <TrendingUp className="h-4 w-4" />
                      Confidence Score
                    </span>
                    <span className="text-2xl font-bold bg-linear-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                      {Math.round(outfit.confidence_score * 100)}%
                    </span>
                  </div>
                  <div className="w-full bg-white/5 rounded-full h-3 overflow-hidden">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${outfit.confidence_score * 100}%` }}
                      transition={{ duration: 1, delay: 0.4, ease: "easeOut" }}
                      className="bg-linear-to-r from-purple-500 to-fuchsia-600 h-3 rounded-full shadow-lg shadow-purple-500/50"
                    />
                  </div>
                </motion.div>

                {/* Items Grid */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                  {outfit.items.map((item, index) => (
                    <motion.div
                      key={item.item_id}
                      initial={{ opacity: 0, scale: 0.9 }}
                      animate={{ opacity: 1, scale: 1 }}
                      transition={{ delay: 0.5 + index * 0.1 }}
                      whileHover={{ y: -8, scale: 1.05 }}
                      className="group relative bg-black/40 backdrop-blur-xl rounded-2xl overflow-hidden border-2 border-white/10 hover:border-purple-500/50 transition-all duration-300 shadow-md hover:shadow-xl hover:shadow-purple-500/30"
                    >
                      {/* Item Image */}
                      <div className="aspect-square bg-white/5 flex items-center justify-center overflow-hidden border-b border-white/10 group-hover:border-purple-400/50 transition-colors">
                        {item.image_data?.full_url ? (
                          <>
                            <img
                              src={item.image_data.full_url}
                              alt={item.meta.type}
                              className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
                              loading="lazy"
                              onError={(e) => {
                                e.currentTarget.style.display = "none";
                                const fallback =
                                  e.currentTarget.nextElementSibling;
                                if (fallback instanceof HTMLElement) {
                                  fallback.classList.remove("hidden");
                                }
                              }}
                            />
                            <div className="hidden flex-col items-center justify-center">
                              <Shirt className="w-16 h-16 text-gray-600" />
                              <p className="text-xs text-gray-500 mt-2">
                                Image unavailable
                              </p>
                            </div>
                          </>
                        ) : (
                          <div className="flex flex-col items-center justify-center">
                            <Shirt className="w-16 h-16 text-gray-600" />
                            <p className="text-xs text-gray-500 mt-2">
                              No image
                            </p>
                          </div>
                        )}
                      </div>

                      {/* Item Details */}
                      <div className="p-4 space-y-2">
                        <h4 className="font-bold text-white text-sm">
                          {item.meta.type}
                        </h4>
                        <p className="text-xs text-gray-400 flex flex-wrap gap-1">
                          <span className="px-2 py-1 bg-white/10 border border-white/10 rounded-full">
                            {item.meta.color}
                          </span>
                          {item.meta.fit && (
                            <span className="px-2 py-1 bg-white/10 border border-white/10 rounded-full">
                              {item.meta.fit}
                            </span>
                          )}
                        </p>

                        {/* Trend Score Badge */}
                        {item.current_trend_score > 0.6 && (
                          <motion.span
                            initial={{ scale: 0 }}
                            animate={{ scale: 1 }}
                            transition={{ delay: 0.8 + index * 0.1 }}
                            className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-bold bg-linear-to-r from-pink-500 to-fuchsia-500 text-white shadow-lg shadow-pink-500/50"
                          >
                            <TrendingUp className="h-3 w-3" />
                            Trending
                          </motion.span>
                        )}
                      </div>

                      {/* Hover overlay */}
                      <div className="absolute inset-0 bg-linear-to-br from-purple-500/10 to-fuchsia-500/10 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none" />
                    </motion.div>
                  ))}
                </div>

                {/* Styling Advice */}
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.8 }}
                  className="bg-black/40 backdrop-blur-xl rounded-2xl p-6 border-2 border-white/10 shadow-lg shadow-purple-500/20"
                >
                  <h4 className="font-bold text-purple-300 mb-3 flex items-center gap-2">
                    <Sparkles className="h-5 w-5" />
                    Styling Advice
                  </h4>
                  <p className="text-gray-400 leading-relaxed whitespace-pre-line">
                    {outfit.styling_advice}
                  </p>
                </motion.div>

                {/* Trend Context */}
                {outfit.trend_context && (
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.9 }}
                    className="mt-4 bg-linear-to-r from-purple-500/10 to-fuchsia-500/10 rounded-2xl p-5 border-2 border-purple-500/30 backdrop-blur-sm"
                  >
                    <p className="text-sm text-purple-300 flex items-start gap-2">
                      <TrendingUp className="h-4 w-4 mt-0.5 shrink-0" />
                      <span>
                        <span className="font-bold">Trend Insight:</span>{" "}
                        {outfit.trend_context}
                      </span>
                    </p>
                  </motion.div>
                )}
              </div>
            </motion.div>
          )}

          {outfit && outfit.status === "no_items" && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="mt-6 p-6 bg-yellow-500/10 border-2 border-yellow-500/30 rounded-2xl backdrop-blur-sm"
            >
              <div className="flex items-start gap-3">
                <div className="p-2 bg-yellow-500/20 rounded-full">
                  <ShoppingBag className="h-5 w-5 text-yellow-400" />
                </div>
                <div>
                  <p className="text-yellow-300 font-semibold mb-1">
                    No suitable items found
                  </p>
                  <p className="text-yellow-400/80 text-sm">
                    Try uploading more items or selecting a different occasion.
                  </p>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>
    </div>
  );
}
