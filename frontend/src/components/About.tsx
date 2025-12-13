import { motion } from "framer-motion";
import { Sparkles, Shield, TrendingUp } from "lucide-react";
import NavBar from "./NavBar";

export default function About() {
  return (
    <>
      <NavBar />
      <div className="min-h-screen bg-linear-to-br from-slate-900 via-zinc-900 to-purple-950 text-gray-100 relative overflow-hidden">
        <div className="container mx-auto px-4 py-16 relative z-10">
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="max-w-4xl mx-auto text-center mb-12"
          >
            <div className="inline-flex items-center gap-3 mb-6">
              <div className="p-3 bg-linear-to-br from-indigo-600 to-fuchsia-600 rounded-xl shadow-lg">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-white">
                About FashionAI
              </h1>
            </div>

            <p className="text-lg text-gray-300 max-w-3xl mx-auto">
              FashionAI is a context-aware style engine that helps users get
              outfit recommendations from their own closet while staying current
              with global trends. We combine on-device privacy-first item
              processing with powerful AI analysis to deliver personalized,
              trend-aware recommendations for everyday life.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.15, duration: 0.6 }}
            className="grid md:grid-cols-3 gap-6 max-w-5xl mx-auto"
          >
            <div className="p-6 bg-zinc-800/60 rounded-2xl shadow-lg border border-white/5">
              <div className="flex items-center gap-3 mb-4">
                <div className="p-2 bg-linear-to-br from-indigo-500 to-purple-500 rounded-lg text-white">
                  <Shield className="w-5 h-5" />
                </div>
                <h3 className="font-semibold text-white">Privacy First</h3>
              </div>
              <p className="text-sm text-gray-300">
                Your photos and closet data stay private. Images are processed
                securely and only derived metadata is used for recommendations.
              </p>
            </div>

            <div className="p-6 bg-zinc-800/60 rounded-2xl shadow-lg border border-white/5">
              <div className="flex items-center gap-3 mb-4">
                <div className="p-2 bg-linear-to-br from-purple-500 to-pink-500 rounded-lg text-white">
                  <Sparkles className="w-5 h-5" />
                </div>
                <h3 className="font-semibold text-white">AI-Powered</h3>
              </div>
              <p className="text-sm text-gray-300">
                We use large-scale multimodal models to identify item attributes
                (type, color, style) and combine that with user context and
                trend signals to recommend outfits that feel like you.
              </p>
            </div>

            <div className="p-6 bg-zinc-800/60 rounded-2xl shadow-lg border border-white/5">
              <div className="flex items-center gap-3 mb-4">
                <div className="p-2 bg-linear-to-br from-pink-500 to-fuchsia-500 rounded-lg text-white">
                  <TrendingUp className="w-5 h-5" />
                </div>
                <h3 className="font-semibold text-white">Trend Aware</h3>
              </div>
              <p className="text-sm text-gray-300">
                Public trend data is analyzed to surface styles that match
                current fashion movements while preserving your personal
                preferences.
              </p>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3, duration: 0.6 }}
            className="mt-12 max-w-4xl mx-auto"
          >
            <h2 className="text-2xl font-semibold text-white mb-4">
              Our Mission
            </h2>
            <p className="text-gray-300 leading-relaxed">
              Our mission is to empower people to love their wardrobe — to make
              dressing easier, more intentional, and more sustainable. FashionAI
              helps users rediscover pieces they already own and pairs them with
              timely suggestions so every outfit is confident and relevant.
            </p>

            <div className="mt-8 grid md:grid-cols-2 gap-6">
              <div className="p-6 bg-white/5 backdrop-blur-xl rounded-2xl border border-white/10">
                <h4 className="font-semibold text-white mb-2">For users</h4>
                <p className="text-gray-300 text-sm">
                  Personalized recommendations, privacy-first processing, and a
                  beautiful, simple experience to get dressed faster.
                </p>
              </div>
              <div className="p-6 bg-white/5 backdrop-blur-xl rounded-2xl border border-white/10">
                <h4 className="font-semibold text-white mb-2">For brands</h4>
                <p className="text-gray-300 text-sm">
                  Insight into trending styles and anonymized trend signals to
                  better understand market demand.
                </p>
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </>
  );
}
