import { useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useNavigate } from "react-router-dom";
import {
  Upload,
  CheckCircle,
  AlertCircle,
  Loader2,
  Image as ImageIcon,
  Sparkles,
  Info,
} from "lucide-react";
import { closetAPI } from "../services/api";
import { useAuth } from "../hooks/useAuth";
import { cn } from "../lib/utils";

interface ItemUploadProps {
  userId?: string;
  onUploadSuccess?: () => void;
}

export default function ItemUpload({
  userId: userIdProp,
  onUploadSuccess,
}: ItemUploadProps) {
  const { user } = useAuth();
  const navigate = useNavigate();
  const userId = userIdProp || user?.id || "";
  const [uploading, setUploading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState("");

  const handleUpload = useCallback(
    async (file: File) => {
      // Validate file
      if (!file.type.startsWith("image/")) {
        setError("Please upload an image file");
        return;
      }

      if (file.size > 10 * 1024 * 1024) {
        setError("File size must be less than 10MB");
        return;
      }

      setUploading(true);
      setError("");
      setSuccess(false);

      try {
        if (!userId) {
          setError("Please log in to upload items");
          return;
        }

        await closetAPI.uploadItem(userId, file);
        setSuccess(true);

        // Call the callback if provided
        if (onUploadSuccess) {
          onUploadSuccess();
        } else {
          // Otherwise navigate to closet after a short delay
          setTimeout(() => {
            navigate("/closet", { state: { refresh: true } });
          }, 1500);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : "Upload failed");
      } finally {
        setUploading(false);
      }
    },
    [userId, onUploadSuccess, navigate]
  );

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setDragActive(false);

      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        handleUpload(e.dataTransfer.files[0]);
      }
    },
    [handleUpload]
  );

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleUpload(e.target.files[0]);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-black/40 backdrop-blur-xl rounded-3xl shadow-2xl shadow-purple-500/10 p-8 md:p-10 border border-white/10"
      >
        <div className="flex items-center gap-3 mb-8">
          <div className="p-3 bg-linear-to-br from-purple-500 to-fuchsia-600 rounded-2xl shadow-lg shadow-purple-500/40">
            <Upload className="h-6 w-6 text-white" />
          </div>
          <h2 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-purple-400 to-pink-400">
            Add to Your Closet
          </h2>
        </div>

        <form
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          className="relative"
        >
          <input
            type="file"
            id="file-upload"
            accept="image/*"
            onChange={handleChange}
            disabled={uploading}
            className="hidden"
          />

          <motion.label
            htmlFor="file-upload"
            whileHover={{ scale: uploading ? 1 : 1.02 }}
            whileTap={{ scale: uploading ? 1 : 0.98 }}
            className={cn(
              "group relative flex flex-col items-center justify-center w-full h-72 border-3 border-dashed rounded-2xl cursor-pointer transition-all duration-300",
              dragActive
                ? "border-purple-500 bg-linear-to-br from-purple-500/20 to-fuchsia-500/20 scale-105"
                : "border-white/20 bg-black/20 hover:border-purple-400 hover:from-purple-500/10 hover:to-fuchsia-500/10",
              uploading && "opacity-50 cursor-not-allowed"
            )}
          >
            {/* Animated border gradient on drag */}
            {dragActive && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="absolute inset-0 bg-gradient-to-r from-purple-500 to-fuchsia-500 rounded-2xl blur-xl opacity-20"
              />
            )}

            <div className="relative flex flex-col items-center justify-center pt-5 pb-6 z-10">
              <AnimatePresence mode="wait">
                {uploading ? (
                  <motion.div
                    key="uploading"
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    exit={{ opacity: 0, scale: 0.9 }}
                    className="flex flex-col items-center"
                  >
                    <div className="relative mb-4">
                      <Loader2 className="w-16 h-16 text-purple-600 animate-spin" />
                      <motion.div
                        animate={{ scale: [1, 1.2, 1] }}
                        transition={{
                          duration: 2,
                          repeat: Infinity,
                          ease: "easeInOut",
                        }}
                        className="absolute inset-0 bg-purple-500/20 rounded-full blur-xl"
                      />
                    </div>
                    <p className="text-lg font-bold text-white mb-1">
                      Analyzing your item with AI...
                    </p>
                    <p className="text-sm text-gray-400">
                      This may take a few seconds
                    </p>
                  </motion.div>
                ) : (
                  <motion.div
                    key="upload"
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    exit={{ opacity: 0, scale: 0.9 }}
                    className="flex flex-col items-center"
                  >
                    <motion.div
                      animate={dragActive ? { y: [-10, 0, -10] } : { y: 0 }}
                      transition={{
                        duration: 1.5,
                        repeat: dragActive ? Infinity : 0,
                        ease: "easeInOut",
                      }}
                      className="relative mb-4"
                    >
                      <div className="p-4 bg-linear-to-br from-purple-500/20 to-fuchsia-500/20 rounded-2xl group-hover:from-purple-500/30 group-hover:to-fuchsia-500/30 transition-colors border border-white/10">
                        <Upload className="w-12 h-12 text-purple-400 group-hover:text-purple-300 transition-colors" />
                      </div>
                      <motion.div
                        animate={{ scale: [1, 1.1, 1] }}
                        transition={{
                          duration: 2,
                          repeat: Infinity,
                          ease: "easeInOut",
                        }}
                        className="absolute inset-0 bg-purple-500/10 rounded-2xl blur-xl"
                      />
                    </motion.div>
                    <p className="mb-2 text-base font-semibold text-gray-300">
                      <span className="text-purple-400">Click to upload</span>{" "}
                      or drag and drop
                    </p>
                    <p className="text-sm text-gray-400 flex items-center gap-2">
                      <ImageIcon className="h-4 w-4" />
                      PNG, JPG, HEIC up to 10MB
                    </p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </motion.label>
        </form>

        {/* Success Message */}
        <AnimatePresence>
          {success && (
            <motion.div
              initial={{ opacity: 0, y: -10, height: 0 }}
              animate={{ opacity: 1, y: 0, height: "auto" }}
              exit={{ opacity: 0, y: -10, height: 0 }}
              className="mt-4 p-5 bg-gradient-to-r from-green-500/10 to-emerald-500/10 border-2 border-green-500/30 rounded-2xl backdrop-blur-sm"
            >
              <div className="flex items-center gap-3">
                <motion.div
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{
                    type: "spring",
                    stiffness: 500,
                    damping: 15,
                  }}
                  className="p-2 bg-green-500/20 rounded-full"
                >
                  <CheckCircle className="w-6 h-6 text-green-400" />
                </motion.div>
                <div>
                  <p className="text-green-300 font-bold">Success!</p>
                  <p className="text-green-400/80 text-sm">
                    Item added to your closet successfully
                  </p>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Error Message */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -10, height: 0 }}
              animate={{ opacity: 1, y: 0, height: "auto" }}
              exit={{ opacity: 0, y: -10, height: 0 }}
              className="mt-4 p-5 bg-red-500/10 border-2 border-red-500/30 rounded-2xl backdrop-blur-sm"
            >
              <div className="flex items-center gap-3">
                <div className="p-2 bg-red-500/20 rounded-full">
                  <AlertCircle className="w-6 h-6 text-red-400" />
                </div>
                <p className="text-red-400 font-medium">{error}</p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Info Box */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="mt-6 bg-linear-to-br from-blue-500/10 to-purple-500/10 border-2 border-blue-500/30 rounded-2xl p-6 shadow-sm backdrop-blur-sm"
        >
          <h3 className="font-bold text-blue-300 mb-3 flex items-center gap-2">
            <Info className="h-5 w-5" />
            How it works
          </h3>
          <ul className="space-y-3">
            {[
              "AI automatically identifies the item type, color, and style",
              "Creates a searchable description for smart recommendations",
              "Matches your items with current fashion trends",
              "Your photos stay private and secure",
            ].map((item, index) => (
              <motion.li
                key={index}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.4 + index * 0.1 }}
                className="flex items-start gap-3 text-sm text-blue-300/90"
              >
                <Sparkles className="h-4 w-4 mt-0.5 text-blue-400 flex-shrink-0" />
                <span>{item}</span>
              </motion.li>
            ))}
          </ul>
        </motion.div>
      </motion.div>
    </div>
  );
}
