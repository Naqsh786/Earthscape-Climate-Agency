import { lazy, Suspense } from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";

// Lazy-loaded route components for clean code-splitting and bundle performance
const Login = lazy(() => import("./pages/Login"));
const Signup = lazy(() => import("./pages/Signup"));
const Dashboard = lazy(() => import("./pages/Dashboard"));
const MLInsights = lazy(() => import("./pages/MLInsights"));
const Alerts = lazy(() => import("./pages/Alerts"));
const Feedback = lazy(() => import("./pages/Feedback"));
const AdminFeedback = lazy(() => import("./pages/AdminFeedback"));
const Performance = lazy(() => import("./pages/Performance"));

export default function App() {
  return (
    <div className="app-layout">
      <Navbar />
      <main className="main-content">
        <Suspense
          fallback={
            <div className="loading-container">
              <div className="spinner"></div>
              <p>Loading view...</p>
            </div>
          }
        >
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/signup" element={<Signup />} />

            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/ml"
              element={
                <ProtectedRoute>
                  <MLInsights />
                </ProtectedRoute>
              }
            />
            <Route
              path="/alerts"
              element={
                <ProtectedRoute>
                  <Alerts />
                </ProtectedRoute>
              }
            />
            <Route
              path="/feedback"
              element={
                <ProtectedRoute>
                  <Feedback />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin-feedback"
              element={
                <ProtectedRoute adminOnly={true}>
                  <AdminFeedback />
                </ProtectedRoute>
              }
            />
            <Route
              path="/performance"
              element={
                <ProtectedRoute adminOnly={true}>
                  <Performance />
                </ProtectedRoute>
              }
            />

            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </Suspense>
      </main>
    </div>
  );
}
