import { useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Sparkles, Shield, TrendingUp, Wand2, Upload } from "lucide-react";
import OutfitGenerator from "./OutfitGenerator";
import ItemUpload from "./ItemUpload";
import NavBar from "./NavBar";
import { cn } from "../lib/utils";

interface TabButtonProps {
  active: boolean;
  onClick: () => void;
  icon: React.ReactNode;
  label: string;
}

const TabButton = ({ active, onClick, icon, label }: TabButtonProps) => (
  <motion.button
    onClick={onClick}
    className={cn(
      "relative px-6 py-3 rounded-xl font-semibold transition-all duration-300 flex items-center gap-2",
      active
        ? "text-white"
        : "text-gray-400 hover:text-gray-200 hover:bg-white/5"
    )}
    whileHover={{ scale: 1.02 }}
    whileTap={{ scale: 0.98 }}
  >
    {active && (
      <motion.div
        layoutId="activeTab"
        className="absolute inset-0 bg-gradient-to-r from-purple-600 via-pink-600 to-fuchsia-600 rounded-xl shadow-lg"
        transition={{ type: "spring", bounce: 0.2, duration: 0.6 }}
      />
    )}
    <span className="relative z-10 flex items-center gap-2">
      {icon}
      {label}
    </span>
  </motion.button>
);

export default function Home() {
  const [activeTab, setActiveTab] = useState<"outfit" | "upload">("outfit");
  const [userId] = useState("demo_user"); // In production, get from auth
  const contentRef = useRef<HTMLDivElement>(null);

  return (
    <>
      <NavBar />
      <div className="min-h-screen bg-gradient-to-br from-gray-950 via-gray-900 to-black relative overflow-hidden">
        {/* Grid pattern overlay */}
        <div className="absolute inset-0 bg-[linear-gradient(rgba(139,92,246,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(139,92,246,0.03)_1px,transparent_1px)] bg-[size:64px_64px] [mask-image:radial-gradient(ellipse_80%_50%_at_50%_50%,black,transparent)]" />

        {/* Animated background elements */}
        <div className="absolute inset-0 overflow-hidden pointer-events-none">
          <motion.div
            animate={{
              scale: [1, 1.2, 1],
              rotate: [0, 90, 0],
            }}
            transition={{
              duration: 20,
              repeat: Infinity,
              ease: "linear",
            }}
            className="absolute -top-40 -left-40 w-96 h-96 bg-purple-600/10 rounded-full blur-3xl"
          />
          <motion.div
            animate={{
              scale: [1, 1.3, 1],
              rotate: [0, -90, 0],
            }}
            transition={{
              duration: 25,
              repeat: Infinity,
              ease: "linear",
            }}
            className="absolute -bottom-40 -right-40 w-96 h-96 bg-pink-600/10 rounded-full blur-3xl"
          />
          <motion.div
            animate={{
              scale: [1, 1.15, 1],
              rotate: [0, 180, 0],
            }}
            transition={{
              duration: 30,
              repeat: Infinity,
              ease: "linear",
            }}
            className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-fuchsia-600/5 rounded-full blur-3xl"
          />
        </div>

        <div className="container mx-auto px-4 py-8 relative z-10">
          {/* Hero Section with animations */}
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, ease: "easeOut" }}
            className="text-center mb-12"
          >
            {/* Badge */}
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.2, duration: 0.6 }}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white/5 backdrop-blur-sm border border-white/10 mb-6 shadow-lg shadow-purple-500/20"
            >
              <Sparkles className="h-4 w-4 text-purple-300" />
              <span className="text-sm text-purple-300 font-medium">
                AI Fashion Assistant
              </span>
            </motion.div>

            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3, duration: 0.8 }}
              className="text-6xl font-bold mb-4 leading-tight"
            >
              <span className="bg-gradient-to-b from-white to-gray-400 bg-clip-text text-transparent">
                Context-Aware
              </span>
              <br />
              <span className="bg-gradient-to-r from-purple-400 via-pink-400 to-fuchsia-400 bg-clip-text text-transparent">
                Fashion Engine
              </span>
            </motion.h1>

            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4, duration: 0.8 }}
              className="text-xl text-gray-400 max-w-2xl mx-auto leading-relaxed"
            >
              AI-powered outfit recommendations that balance your personal style
              with current trends
            </motion.p>
          </motion.div>

          {/* Enhanced Tab Navigation */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5, duration: 0.8 }}
            className="flex justify-center mb-12"
          >
            <div className="inline-flex rounded-2xl bg-black/40 backdrop-blur-xl p-2 shadow-xl border border-white/10">
              <TabButton
                active={activeTab === "outfit"}
                onClick={() => setActiveTab("outfit")}
                icon={<Wand2 className="h-5 w-5" />}
                label="Get Outfit"
              />
              <TabButton
                active={activeTab === "upload"}
                onClick={() => setActiveTab("upload")}
                icon={<Upload className="h-5 w-5" />}
                label="Add Items"
              />
            </div>
          </motion.div>

          {/* Content with AnimatePresence */}
          <motion.div
            ref={contentRef}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.6, duration: 0.6 }}
          >
            <AnimatePresence mode="wait">
              {activeTab === "outfit" ? (
                <motion.div
                  key="outfit"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  transition={{ duration: 0.3 }}
                >
                  <OutfitGenerator userId={userId} />
                </motion.div>
              ) : (
                <motion.div
                  key="upload"
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -20 }}
                  transition={{ duration: 0.3 }}
                >
                  <ItemUpload userId={userId} onUploadSuccess={() => {}} />
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>

          {/* Enhanced Features Section */}
          <motion.div
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.8, duration: 0.8 }}
            className="mt-20 grid md:grid-cols-3 gap-6 max-w-6xl mx-auto"
          >
            <FeatureCard
              icon={<Shield className="h-8 w-8" />}
              title="Privacy First"
              description="Your closet data stays private. Trends are from public sources only."
              delay={0.9}
              gradient="from-indigo-500 to-indigo-600"
            />
            <FeatureCard
              icon={<Sparkles className="h-8 w-8" />}
              title="AI-Powered"
              description="Gemini AI analyzes your items and creates personalized recommendations."
              delay={1.0}
              gradient="from-purple-500 to-purple-600"
            />
            <FeatureCard
              icon={<TrendingUp className="h-8 w-8" />}
              title="Trend Aware"
              description="Stay current without sacrificing your personal style preferences."
              delay={1.1}
              gradient="from-pink-500 to-pink-600"
            />
          </motion.div>
        </div>
      </div>
    </>
  );
}

interface FeatureCardProps {
  icon: React.ReactNode;
  title: string;
  description: string;
  delay: number;
  gradient: string;
}

const FeatureCard = ({
  icon,
  title,
  description,
  delay,
  gradient,
}: FeatureCardProps) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ delay, duration: 0.6 }}
    whileHover={{ y: -8, transition: { duration: 0.2 } }}
    className="group relative"
  >
    <div className="relative h-full p-8 bg-black/40 backdrop-blur-xl rounded-2xl shadow-lg border border-white/10 hover:border-white/20 hover:shadow-2xl hover:shadow-purple-500/20 transition-all duration-300 overflow-hidden">
      {/* Animated gradient background on hover */}
      <motion.div
        className={cn(
          "absolute inset-0 opacity-0 group-hover:opacity-10 transition-opacity duration-300",
          `bg-gradient-to-br ${gradient}`
        )}
      />

      {/* Content */}
      <div className="relative z-10">
        <motion.div
          className={cn(
            "w-14 h-14 rounded-xl flex items-center justify-center mb-4",
            `bg-gradient-to-br ${gradient} text-white shadow-lg`
          )}
          whileHover={{ rotate: 360, scale: 1.1 }}
          transition={{ duration: 0.6 }}
        >
          {icon}
        </motion.div>

        <h3 className="text-xl font-bold text-white mb-3 group-hover:text-transparent group-hover:bg-clip-text group-hover:bg-gradient-to-r group-hover:from-purple-400 group-hover:to-pink-400 transition-all duration-300">
          {title}
        </h3>

        <p className="text-gray-400 leading-relaxed">{description}</p>
      </div>

      {/* Decorative corner element */}
      <div className="absolute -bottom-6 -right-6 w-24 h-24 bg-gradient-to-br from-purple-500/20 to-pink-500/20 rounded-full opacity-20 group-hover:opacity-40 transition-opacity duration-300" />
    </div>
  </motion.div>
);
