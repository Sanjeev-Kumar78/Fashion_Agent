import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import NavBar from "./components/NavBar";
import Home from "./components/Home";
import Signin from "./components/Signin";
import Signup from "./components/Signup";
import Dashboard from "./components/Dashboard";
import MyCloset from "./components/MyCloset";
import ItemDetail from "./components/ItemDetail";
import ItemUpload from "./components/ItemUpload";
import OutfitGenerator from "./components/OutfitGenerator";
import TrendsDashboard from "./components/TrendsDashboard";
import About from "./components/About";
import Contact from "./components/Contact";
import { useAuth } from "./contexts/AuthContext";

// Layout wrapper for pages with NavBar
function AppLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <NavBar />
      <main>{children}</main>
    </>
  );
}

// Wrapper for OutfitGenerator to pass userId
function OutfitGeneratorPage() {
  const { user } = useAuth();
  return (
    <div className="min-h-screen bg-gradient-to-br from-black via-purple-950/20 to-black py-12 px-4">
      {user && <OutfitGenerator userId={user.id} />}
    </div>
  );
}

const App = () => {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public routes */}
          <Route
            path="/"
            element={
              <AppLayout>
                <Home />
              </AppLayout>
            }
          />
          <Route
            path="/signin"
            element={
              <AppLayout>
                <Signin />
              </AppLayout>
            }
          />
          <Route
            path="/signup"
            element={
              <AppLayout>
                <Signup />
              </AppLayout>
            }
          />
          <Route
            path="/about"
            element={
              <AppLayout>
                <About />
              </AppLayout>
            }
          />
          <Route
            path="/contact"
            element={
              <AppLayout>
                <Contact />
              </AppLayout>
            }
          />

          {/* Protected routes */}
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <AppLayout>
                  <Dashboard />
                </AppLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/closet"
            element={
              <ProtectedRoute>
                <AppLayout>
                  <MyCloset />
                </AppLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/closet/:itemId"
            element={
              <ProtectedRoute>
                <AppLayout>
                  <ItemDetail />
                </AppLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/upload"
            element={
              <ProtectedRoute>
                <AppLayout>
                  <ItemUpload />
                </AppLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/outfit"
            element={
              <ProtectedRoute>
                <AppLayout>
                  <OutfitGeneratorPage />
                </AppLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/trends"
            element={
              <ProtectedRoute>
                <AppLayout>
                  <TrendsDashboard />
                </AppLayout>
              </ProtectedRoute>
            }
          />

          {/* Catch all - redirect to home */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
};

export default App;
