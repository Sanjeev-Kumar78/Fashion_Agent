import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Sparkles, Phone, Mail, MapPin, Clock, Link } from "lucide-react";

export default function Contact() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (!name || !email || !message) {
      setError("Please fill in name, email and message");
      return;
    }

    setLoading(true);
    try {
      // Attempt to send to backend endpoint if available. If not, simulate success.
      const res = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, phone, message }),
      }).catch(() => null as Response | null);

      if (res && !res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body?.message || "Failed to send message");
      }

      setSuccess(true);
      setName("");
      setEmail("");
      setPhone("");
      setMessage("");
      setTimeout(() => setSuccess(false), 3500);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to send message");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-linear-to-br from-indigo-900 via-black to-purple-950 relative overflow-hidden text-white">
      {/* Hero */}
      <div className="py-12">
        <div className="max-w-6xl mx-auto px-4 text-center">
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="inline-flex items-center gap-3 mb-6 px-4 py-2 rounded-full bg-black/30 border border-white/10 mx-auto"
          >
            <div className="p-1 bg-linear-to-br from-purple-600 to-fuchsia-600 rounded-md">
              <Sparkles className="w-4 h-4 text-white" />
            </div>
            <span className="text-sm text-purple-300 font-medium">
              AI Fashion Assistant
            </span>
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1, duration: 0.6 }}
            className="text-4xl md:text-6xl font-bold leading-tight mb-4 bg-clip-text text-transparent bg-gradient-to-r from-indigo-300 to-pink-400"
          >
            Contact FashionAI
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2, duration: 0.6 }}
            className="text-lg text-gray-300 max-w-3xl mx-auto"
          >
            Get in touch for sales, partnerships, press, or product support. We
            respond quickly and value your feedback.
          </motion.p>
        </div>
      </div>

      <div className="container mx-auto px-4 pb-16 relative z-10">
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="max-w-5xl mx-auto"
        >
          <div className="bg-black/40 backdrop-blur-xl rounded-3xl p-8 md:p-12 border border-white/10 shadow-2xl">
            <div className="flex flex-col md:flex-row gap-8">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-4">
                  <div className="p-3 bg-linear-to-br from-purple-500 to-fuchsia-600 rounded-lg shadow">
                    <Sparkles className="w-5 h-5 text-white" />
                  </div>
                  <div>
                    <h2 className="text-2xl font-bold">Contact Us</h2>
                    <p className="text-sm text-gray-300">
                      We're here to help — sales, partnerships, and press.
                    </p>
                  </div>
                </div>

                <p className="text-sm text-gray-300 mb-6">
                  Prefer email? hello@fashionai.example · Call us at{" "}
                  <strong className="text-white">+1 (555) 123-4567</strong>.
                </p>

                <form onSubmit={submit} className="space-y-4">
                  <div className="grid md:grid-cols-2 gap-4">
                    <input
                      type="text"
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      placeholder="Full name"
                      className="w-full px-4 py-3 rounded-lg bg-white/5 border border-white/10 text-white placeholder-gray-400 focus:outline-none"
                      required
                    />
                    <input
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="Email address"
                      className="w-full px-4 py-3 rounded-lg bg-white/5 border border-white/10 text-white placeholder-gray-400 focus:outline-none"
                      required
                    />
                  </div>

                  <input
                    type="tel"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="Phone (optional)"
                    className="w-full px-4 py-3 rounded-lg bg-white/5 border border-white/10 text-white placeholder-gray-400 focus:outline-none"
                  />

                  <textarea
                    value={message}
                    onChange={(e) => setMessage(e.target.value)}
                    placeholder="How can we help you?"
                    rows={5}
                    className="w-full px-4 py-3 rounded-lg bg-white/5 border border-white/10 text-white placeholder-gray-400 focus:outline-none"
                    required
                  />

                  <div className="flex items-center gap-3">
                    <button
                      type="submit"
                      disabled={loading}
                      className="px-5 py-3 rounded-xl bg-gradient-to-r from-purple-600 to-fuchsia-600 text-white font-semibold disabled:opacity-60"
                    >
                      {loading ? "Sending..." : "Send message"}
                    </button>

                    <AnimatePresence>
                      {success && (
                        <motion.div
                          initial={{ opacity: 0 }}
                          animate={{ opacity: 1 }}
                          exit={{ opacity: 0 }}
                          className="text-green-300"
                        >
                          Message sent — we'll be in touch
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>

                  {error && <p className="text-sm text-red-400">{error}</p>}
                </form>
              </div>

              <aside className="w-full md:w-80">
                <div className="p-4 rounded-xl bg-white/5 border border-white/10">
                  <h4 className="text-sm text-gray-300 font-semibold mb-3">
                    Business Contacts
                  </h4>
                  <div className="flex items-start gap-3 mb-3">
                    <div className="p-2 bg-white/5 rounded-lg">
                      <Phone className="w-5 h-5 text-white" />
                    </div>
                    <div>
                      <div className="text-white font-medium">Sales</div>
                      <div className="text-sm text-gray-300">
                        +1 (555) 123-4567
                      </div>
                    </div>
                  </div>

                  <div className="flex items-start gap-3 mb-3">
                    <div className="p-2 bg-white/5 rounded-lg">
                      <Mail className="w-5 h-5 text-white" />
                    </div>
                    <div>
                      <div className="text-white font-medium">Support</div>
                      <div className="text-sm text-gray-300">
                        support@fashionai.example
                      </div>
                    </div>
                  </div>

                  <div className="flex items-start gap-3 mb-3">
                    <div className="p-2 bg-white/5 rounded-lg">
                      <MapPin className="w-5 h-5 text-white" />
                    </div>
                    <div>
                      <div className="text-white font-medium">Headquarters</div>
                      <div className="text-sm text-gray-300">
                        123 Style Lane, New York, NY 10001
                      </div>
                    </div>
                  </div>

                  <div className="flex items-start gap-3">
                    <div className="p-2 bg-white/5 rounded-lg">
                      <Clock className="w-5 h-5 text-white" />
                    </div>
                    <div>
                      <div className="text-white font-medium">
                        Support hours
                      </div>
                      <div className="text-sm text-gray-300">
                        Mon–Fri, 9:00 AM – 6:00 PM ET
                      </div>
                    </div>
                  </div>

                  <div className="mt-4 border-t border-white/5 pt-4">
                    <div className="text-sm text-gray-300 mb-2">Follow</div>
                    <div className="flex gap-3">
                      <a href="#" className="text-gray-300 hover:text-white">
                        <Link className="w-4 h-4" />
                      </a>
                      <a href="#" className="text-gray-300 hover:text-white">
                        <Link className="w-4 h-4" />
                      </a>
                      <a href="#" className="text-gray-300 hover:text-white">
                        <Link className="w-4 h-4" />
                      </a>
                    </div>
                  </div>
                </div>
              </aside>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
