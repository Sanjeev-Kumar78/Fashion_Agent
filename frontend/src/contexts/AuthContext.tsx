import {
  createContext,
  useContext,
  useState,
  useEffect,
  type ReactNode,
} from "react";
import localforage from "localforage";
import { API_BASE_URL, API_ENDPOINTS } from "../config/api";

interface User {
  id: string;
  email: string;
  name: string;
}

interface AuthContextType {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string, name: string) => Promise<void>;
  logout: () => Promise<void>;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// Storage keys
const USER_STORAGE_KEY = "fashion_agent_user";

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  // Load user from storage on mount
  useEffect(() => {
    const loadUser = async () => {
      try {
        const storedUser = await localforage.getItem<User>(USER_STORAGE_KEY);
        if (storedUser) {
          setUser(storedUser);
        }
      } catch (error) {
        console.error("Failed to load user from storage:", error);
      } finally {
        setLoading(false);
      }
    };

    loadUser();
  }, []);

  const login = async (email: string, password: string) => {
    try {
      const response = await fetch(
        `${API_BASE_URL}${API_ENDPOINTS.AUTH_LOGIN}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ email, password }),
          credentials: "include", // Important for CORS with credentials
        }
      );

      if (!response.ok) {
        const error = await response
          .json()
          .catch(() => ({ detail: "Login failed" }));
        throw new Error(error.detail || "Login failed");
      }

      const data = await response.json();

      // Store user and token
      const userData: User = {
        id: data.user.id,
        email: data.user.email,
        name: data.user.name,
      };

      setUser(userData);
      await localforage.setItem(USER_STORAGE_KEY, userData);
      await localforage.setItem("auth_token", data.access_token);
    } catch (error) {
      console.error("Login error:", error);
      if (
        error instanceof TypeError &&
        error.message.includes("Failed to fetch")
      ) {
        throw new Error(
          "Cannot connect to server. Please ensure the backend is running on http://localhost:8000"
        );
      }
      throw error;
    }
  };

  const signup = async (email: string, password: string, name: string) => {
    try {
      const response = await fetch(
        `${API_BASE_URL}${API_ENDPOINTS.AUTH_REGISTER}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ email, password, name }),
          credentials: "include", // Important for CORS with credentials
        }
      );

      if (!response.ok) {
        const error = await response
          .json()
          .catch(() => ({ detail: "Registration failed" }));
        throw new Error(error.detail || "Registration failed");
      }

      const data = await response.json();

      // Store user and token
      const userData: User = {
        id: data.user.id,
        email: data.user.email,
        name: data.user.name,
      };

      setUser(userData);
      await localforage.setItem(USER_STORAGE_KEY, userData);
      await localforage.setItem("auth_token", data.access_token);
    } catch (error) {
      console.error("Signup error:", error);
      if (
        error instanceof TypeError &&
        error.message.includes("Failed to fetch")
      ) {
        throw new Error(
          "Cannot connect to server. Please ensure the backend is running on http://localhost:8000"
        );
      }
      throw error;
    }
  };

  const logout = async () => {
    setUser(null);
    await localforage.removeItem(USER_STORAGE_KEY);
    await localforage.removeItem("auth_token");
  };

  const value: AuthContextType = {
    user,
    loading,
    login,
    signup,
    logout,
    isAuthenticated: !!user,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
