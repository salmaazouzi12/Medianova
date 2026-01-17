// pages/Benchmark.jsx
import { useState, useEffect } from "react";
import { api } from "../api/client";
import { formatNumber } from "../utils/formatNumber";

export default function Benchmark() {
  const [influencers, setInfluencers] = useState([]);
  const [sortBy, setSortBy] = useState("followers");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/api/influencers")
      .then((res) => {
        setInfluencers(res.data);
        setLoading(false);
      })
      .catch(console.error);
  }, []);

  const sortedInfluencers = [...influencers].sort((a, b) => {
    switch (sortBy) {
      case "followers":
        return b.followers - a.followers;
      case "engagement":
        return b.average_engagement_rate - a.average_engagement_rate;
      case "videos":
        return (b.videoCount || b.video_count) - (a.videoCount || a.video_count);
      default:
        return 0;
    }
  });

  return (
    <div className="space-y-10">
      {/* Header */}
      <div>
        <h1 className="text-4xl font-bold mb-2">
          <span className="bg-gradient-to-r from-novaPink to-novaPurple bg-clip-text text-transparent">
            Benchmark
          </span>
        </h1>
        <p className="text-gray-600">Compare influencer performance metrics</p>
      </div>

      {/* Sort Controls */}
      <div className="bg-white rounded-2xl p-6 shadow-card">
        <div className="flex items-center gap-3">
          <span className="text-sm font-semibold text-gray-600">Sort by:</span>
          <div className="flex gap-2">
            <button
              onClick={() => setSortBy("followers")}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                sortBy === "followers"
                  ? "bg-gradient-to-r from-novaPink to-novaPurple text-white"
                  : "bg-gray-100 text-gray-700 hover:bg-gray-200"
              }`}
            >
              Followers
            </button>
            <button
              onClick={() => setSortBy("engagement")}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                sortBy === "engagement"
                  ? "bg-gradient-to-r from-novaPink to-novaPurple text-white"
                  : "bg-gray-100 text-gray-700 hover:bg-gray-200"
              }`}
            >
              Engagement Rate
            </button>
            <button
              onClick={() => setSortBy("videos")}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                sortBy === "videos"
                  ? "bg-gradient-to-r from-novaPink to-novaPurple text-white"
                  : "bg-gray-100 text-gray-700 hover:bg-gray-200"
              }`}
            >
              Video Count
            </button>
          </div>
        </div>
      </div>

      {/* Leaderboard */}
      {loading ? (
        <div className="text-center py-12">
          <div className="text-4xl mb-4">⏳</div>
          <p className="text-gray-500">Loading influencers...</p>
        </div>
      ) : (
        <div className="bg-white rounded-2xl shadow-card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gradient-to-r from-novaPink/10 to-novaPurple/10">
                <tr>
                  <th className="px-6 py-4 text-left text-sm font-bold text-novaDark">Rank</th>
                  <th className="px-6 py-4 text-left text-sm font-bold text-novaDark">Creator</th>
                  <th className="px-6 py-4 text-right text-sm font-bold text-novaDark">Followers</th>
                  <th className="px-6 py-4 text-right text-sm font-bold text-novaDark">Videos</th>
                  <th className="px-6 py-4 text-right text-sm font-bold text-novaDark">Avg ER</th>
                  <th className="px-6 py-4 text-right text-sm font-bold text-novaDark">Hearts</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {sortedInfluencers.map((inf, idx) => (
                  <tr key={inf.username} className="hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-2">
                        <span className="text-2xl font-bold text-gray-300">
                          {idx + 1}
                        </span>
                        {idx === 0 && <span className="text-2xl">🥇</span>}
                        {idx === 1 && <span className="text-2xl">🥈</span>}
                        {idx === 2 && <span className="text-2xl">🥉</span>}
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-3">
                        <div className="h-10 w-10 rounded-full flex items-center justify-center font-bold text-white bg-gradient-to-br from-novaPink to-novaBlue text-sm">
                          {inf.username?.[0]?.toUpperCase() ?? "?"}
                        </div>
                        <div>
                          <div className="font-bold text-novaDark">
                            @{inf.username}
                          </div>
                          <div className="text-xs text-gray-500 line-clamp-1">
                            {inf.signature || "Creator"}
                          </div>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 text-right font-semibold text-novaDark">
                      {formatNumber(inf.followers)}
                    </td>
                    <td className="px-6 py-4 text-right text-gray-600">
                      {inf.videoCount || inf.video_count || 0}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <span className="px-3 py-1 bg-gradient-to-r from-novaPink/10 to-novaPurple/10 text-novaPurple rounded-full text-sm font-bold">
                        {inf.average_engagement_rate}%
                      </span>
                    </td>
                    <td className="px-6 py-4 text-right text-gray-600">
                      {formatNumber(inf.hearts || inf.heart_count || inf.heartCount)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}