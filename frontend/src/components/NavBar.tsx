import { useState } from "react";
import { motion } from "framer-motion";
import { Sparkles, Menu, X } from "lucide-react";
import "./NavBar.css";

const NavBar = () => {
  const [open, setOpen] = useState(false);

  return (
    <header className="bg-gradient-to-b from-[#1b1b1b]/20 to-black/60 backdrop-blur-xl border-b border-white/10 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16 items-center">
          <div className="flex items-center gap-8">
            <motion.a
              href="#"
              className="flex items-center gap-3 group"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <motion.div
                animate={{ rotate: [0, 10, -10, 0] }}
                transition={{
                  duration: 2,
                  repeat: Infinity,
                  ease: "easeInOut",
                }}
                className="p-2 bg-gradient-to-br from-purple-500 to-fuchsia-600 rounded-xl shadow-lg shadow-purple-500/50"
              >
                <Sparkles className="h-5 w-5 text-white" />
              </motion.div>
              <span className="text-2xl font-bold bg-linear-to-r from-purple-400 via-pink-400 to-fuchsia-400 bg-clip-text text-transparent">
                CAFÉ
              </span>
            </motion.a>
            <nav className="hidden sm:flex items-center space-x-1">
              {[
                { label: "Home", href: "/" },
                { label: "Shop", href: "#" },
                { label: "About", href: "/about" },
                { label: "Contact", href: "#" },
              ].map((item) => (
                <a
                  key={item.label}
                  href={item.href}
                  className="px-4 py-2 text-gray-300 hover:text-white transition-colors duration-200 relative group"
                >
                  {item.label}
                  <span className="absolute bottom-0 left-0 w-0 h-0.5 bg-gradient-to-r from-purple-400 to-pink-400 group-hover:w-full transition-all duration-300"></span>
                </a>
              ))}
            </nav>
          </div>

          <div className="hidden sm:flex items-center gap-3">
            <button
              onClick={() => (window.location.href = "/signin")}
              className="px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-gray-300 hover:bg-white/10 hover:text-white transition-all duration-200"
            >
              Sign in
            </button>
            <button
              onClick={() => (window.location.href = "/signup")}
              className="px-4 py-2 bg-linear-to-r from-purple-600 to-fuchsia-600 text-white rounded-lg hover:from-purple-700 hover:to-fuchsia-700 transition-all duration-200 shadow-lg shadow-purple-500/30"
            >
              Get Started
            </button>
          </div>

          <div className="sm:hidden">
            <button
              onClick={() => setOpen(!open)}
              aria-label="Toggle menu"
              className="p-2 rounded-lg inline-flex items-center justify-center text-gray-300 hover:bg-white/10 hover:text-white transition-colors duration-200"
            >
              {open ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
          </div>
        </div>
      </div>

      {open && (
        <div className="sm:hidden border-t border-white/10 bg-black/60 backdrop-blur-xl">
          <nav className="px-2 pt-2 pb-3 space-y-1">
            {[
              { label: "Home", href: "/" },
              { label: "Shop", href: "#" },
              { label: "About", href: "/about" },
              { label: "Contact", href: "#" },
            ].map((item) => (
              <a
                key={item.label}
                href={item.href}
                className="block px-3 py-2 rounded-lg text-gray-300 hover:bg-white/10 hover:text-white transition-colors duration-200"
              >
                {item.label}
              </a>
            ))}
            <div className="mt-2 px-3 flex gap-2">
              <a
                href="/signin"
                className="flex-1 px-3 py-2 border border-white/10 rounded-lg text-gray-300 hover:bg-white/10 hover:text-white transition-all duration-200 text-center font-medium"
              >
                Sign in
              </a>
              <a
                href="/signup"
                className="flex-1 px-3 py-2 bg-linear-to-r from-purple-600 to-fuchsia-600 text-white rounded-lg hover:from-purple-700 hover:to-fuchsia-700 transition-all duration-200 text-center font-medium"
              >
                Get Started
              </a>
            </div>
          </nav>
        </div>
      )}
    </header>
  );
};

export default NavBar;
