import { useState } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { Menu, X, User, Settings, LogOut, LayoutDashboard } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import "./NavBar.css";

const NavBar = () => {
  const [open, setOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = async () => {
    await logout();
    setUserMenuOpen(false);
    navigate("/");
  };

  const isActive = (path: string) => location.pathname === path;

  const publicLinks = [
    { label: "Home", path: "/" },
    { label: "About", path: "/about" },
    { label: "Contact", path: "/contact" },
  ];

  const userLinks = user
    ? [
        { label: "Dashboard", path: "/dashboard" },
        { label: "My Closet", path: "/closet" },
        { label: "Outfit", path: "/outfit" },
        { label: "Trends", path: "/trends" },
      ]
    : [];

  return (
    <header className="bg-linear-to-br from-[#1b1b1b]/20 to-black/60 backdrop-blur-xl border-b border-white/10 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16 items-center">
          <div className="flex items-center gap-8">
            <Link to="/">
              <motion.div
                className="flex items-center gap-3 group cursor-pointer"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <motion.div
                  className="p-1 rounded-xl shadow-lg shadow-indigo-500/20 bg-linear-to-brr from-indigo-600 to-pink-500"
                  animate={{ rotate: [0, 6, -6, 0] }}
                  transition={{
                    duration: 3,
                    repeat: Infinity,
                    ease: "easeInOut",
                  }}
                >
                  <img
                    src="/closet-logo.svg"
                    alt="FashionAI"
                    className="h-8 w-8 block rounded-md"
                  />
                </motion.div>
                <span className="text-2xl font-bold bg-clip-text text-transparent bg-linear-to-br from-purple-400 via-pink-400 to-fuchsia-400">
                  FashionAI
                </span>
              </motion.div>
            </Link>

            <nav className="hidden md:flex items-center space-x-1">
              {(user
                ? [...publicLinks.slice(0, 1), ...userLinks]
                : publicLinks
              ).map((item) => (
                <Link
                  key={item.label}
                  to={item.path}
                  className={`px-4 py-2 transition-all duration-200 relative group rounded-lg ${
                    isActive(item.path)
                      ? "text-white bg-white/10"
                      : "text-gray-300 hover:text-white hover:bg-white/5"
                  }`}
                >
                  {item.label}
                  {isActive(item.path) && (
                    <motion.span
                      layoutId="activeNav"
                      className="absolute bottom-0 left-0 w-full h-0.5 bg-linear-to-br from-purple-400 to-pink-400"
                      transition={{
                        type: "spring",
                        bounce: 0.2,
                        duration: 0.6,
                      }}
                    />
                  )}
                </Link>
              ))}
            </nav>
          </div>

          <div className="hidden md:flex items-center gap-3">
            {user ? (
              <div className="relative">
                <button
                  onClick={() => setUserMenuOpen(!userMenuOpen)}
                  className="flex items-center gap-2 px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-gray-300 hover:bg-white/10 hover:text-white transition-all duration-200"
                >
                  <User className="h-4 w-4" />
                  <span>{user.name}</span>
                </button>

                <AnimatePresence>
                  {userMenuOpen && (
                    <motion.div
                      initial={{ opacity: 0, y: -10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -10 }}
                      className="absolute right-0 mt-2 w-48 bg-black/90 backdrop-blur-xl border border-white/10 rounded-xl shadow-lg overflow-hidden"
                    >
                      <Link
                        to="/dashboard"
                        onClick={() => setUserMenuOpen(false)}
                        className="flex items-center gap-2 px-4 py-3 text-gray-300 hover:bg-white/10 hover:text-white transition-colors"
                      >
                        <LayoutDashboard className="h-4 w-4" />
                        Dashboard
                      </Link>
                      <Link
                        to="/settings"
                        onClick={() => setUserMenuOpen(false)}
                        className="flex items-center gap-2 px-4 py-3 text-gray-300 hover:bg-white/10 hover:text-white transition-colors"
                      >
                        <Settings className="h-4 w-4" />
                        Settings
                      </Link>
                      <button
                        onClick={handleLogout}
                        className="w-full flex items-center gap-2 px-4 py-3 text-red-400 hover:bg-red-500/10 transition-colors"
                      >
                        <LogOut className="h-4 w-4" />
                        Logout
                      </button>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            ) : (
              <>
                <Link
                  to="/signin"
                  className="px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-gray-300 hover:bg-white/10 hover:text-white transition-all duration-200"
                >
                  Sign in
                </Link>
                <Link
                  to="/signup"
                  className="px-4 py-2 bg-linear-to-r from-purple-600 to-fuchsia-600 text-white rounded-lg hover:from-purple-700 hover:to-fuchsia-700 transition-all duration-200 shadow-lg shadow-purple-500/30"
                >
                  Get Started
                </Link>
              </>
            )}
          </div>

          <div className="md:hidden">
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

      {/* Mobile Menu */}
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="md:hidden border-t border-white/10 bg-black/60 backdrop-blur-xl overflow-hidden"
          >
            <nav className="px-2 pt-2 pb-3 space-y-1">
              {(user
                ? [...publicLinks.slice(0, 1), ...userLinks]
                : publicLinks
              ).map((item) => (
                <Link
                  key={item.label}
                  to={item.path}
                  onClick={() => setOpen(false)}
                  className={`block px-3 py-2 rounded-lg transition-colors duration-200 ${
                    isActive(item.path)
                      ? "text-white bg-white/10"
                      : "text-gray-300 hover:bg-white/10 hover:text-white"
                  }`}
                >
                  {item.label}
                </Link>
              ))}

              {user ? (
                <div className="pt-2 mt-2 border-t border-white/10 space-y-1">
                  <div className="px-3 py-2 text-sm text-gray-400">
                    {user.email}
                  </div>
                  <button
                    onClick={handleLogout}
                    className="w-full text-left px-3 py-2 rounded-lg text-red-400 hover:bg-red-500/10 transition-colors"
                  >
                    Logout
                  </button>
                </div>
              ) : (
                <div className="mt-2 px-3 flex gap-2">
                  <Link
                    to="/signin"
                    onClick={() => setOpen(false)}
                    className="flex-1 px-3 py-2 border border-white/10 rounded-lg text-gray-300 hover:bg-white/10 hover:text-white transition-all duration-200 text-center font-medium"
                  >
                    Sign in
                  </Link>
                  <Link
                    to="/signup"
                    onClick={() => setOpen(false)}
                    className="flex-1 px-3 py-2 bg-linear-to-r from-purple-600 to-fuchsia-600 text-white rounded-lg hover:from-purple-700 hover:to-fuchsia-700 transition-all duration-200 text-center font-medium"
                  >
                    Get Started
                  </Link>
                </div>
              )}
            </nav>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
};

export default NavBar;
