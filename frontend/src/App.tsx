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
import OutfitGeneratorPage from "./components/OutfitGeneratorPage";
import Contact from "./components/contact";
import TrendsDashboard from "./components/TrendsDashboard";
import About from "./components/About";

// Layout wrapper for pages with NavBar
function AppLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <NavBar />
      <main>{children}</main>
    </>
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
