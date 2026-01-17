import { Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";

import AppLayout from "./components/AppLayout";

import Landing from "./pages/Landing";
import Login from "./pages/Login";
import Register from "./pages/Register";

import Influencers from "./pages/Influencers";
import InfluencerDetail from "./pages/InfluencerDetail";
import Brands from "./pages/Brands";
import Hashtags from "./pages/Hashtags";
import Benchmark from "./pages/Benchmark";
import Shortlist from "./pages/Shortlist";
import Compare from "./pages/Compare";
import SearchResults from "./pages/SearchResults";
import SemanticSearch from "./pages/SemanticSearch"; // ADD THIS

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        {/* 🌍 Public routes */}
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        {/* 🔒 Protected app */}
        <Route
          path="/app"
          element={
            <ProtectedRoute>
              <AppLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Influencers />} />
          <Route path="influencer/:username" element={<InfluencerDetail />} />
          <Route path="brands" element={<Brands />} />
          <Route path="hashtags" element={<Hashtags />} />
          <Route path="benchmark" element={<Benchmark />} />
          <Route path="shortlist" element={<Shortlist />} />
          <Route path="compare" element={<Compare />} />
          <Route path="search" element={<SearchResults />} />
          <Route path="ai-search" element={<SemanticSearch />} /> {/* ADD THIS */}
        </Route>

        {/* ❌ fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AuthProvider>
  );
}





