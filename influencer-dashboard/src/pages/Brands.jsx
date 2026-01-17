import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import { formatNumber } from "../utils/formatNumber";

export default function Brands() {
  const [brandName, setBrandName] = useState("");
  const [results, setResults] = useState(null);
  const [methodComparison, setMethodComparison] = useState(null);
  const [loading, setLoading] = useState(false);
  const [allBrands, setAllBrands] = useState([]);

  // Fetch method comparison on mount
  useEffect(() => {
    api.get("/api/brands/method-comparison")
      .then((res) => setMethodComparison(res.data))
      .catch(console.error);
  }, []);

  // Get list of all brands from videos
  useEffect(() => {
    api.get("/api/videos")
      .then((res) => {
        const videos = res.data;
        const brandSet = new Set();
        videos.forEach((v) => {
          v.brands?.forEach((b) => {
            if (b && !b.toLowerCase().includes("mahassen")) {
              brandSet.add(b);
            }
          });
        });
        setAllBrands([...brandSet].sort());
      })
      .catch(console.error);
  }, []);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!brandName.trim()) return;

    setLoading(true);
    try {
      const res = await api.get(
        `/api/brands/${encodeURIComponent(brandName.trim())}/compare`
      );
      setResults(res.data);
    } catch (error) {
      console.error("Error fetching brand data:", error);
    } finally {
      setLoading(false);
    }
  };

  const selectBrand = (brand) => {
    setBrandName(brand);
    setTimeout(() => {
      document.getElementById("search-form").requestSubmit();
    }, 100);
  };

  return (
    <div className="space-y-10">
      {/* Header */}
      <h1 className="text-4xl font-bold">
        <span className="bg-gradient-to-r from-novaPink to-novaPurple bg-clip-text text-transparent">
          Brand Analytics
        </span>
      </h1>

      {/* Search Section */}
      <div className="bg-white rounded-2xl p-6 shadow-card">
        <form id="search-form" onSubmit={handleSearch} className="mb-4">
          <div className="flex gap-3">
            <div className="flex-1 relative">
              <span className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400 text-xl">
                🔍
              </span>
              <input
                type="text"
                value={brandName}
                onChange={(e) => setBrandName(e.target.value)}
                placeholder="Search for a brand (e.g., catchy, koozy, valentino)..."
                className="w-full pl-12 pr-4 py-3 border-2 border-gray-200 rounded-xl focus:border-novaPurple focus:outline-none transition-colors"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="px-8 py-3 bg-gradient-to-r from-novaPink to-novaPurple text-white rounded-xl font-semibold hover:shadow-glow transition-all disabled:opacity-50"
            >
              {loading ? "Analyzing..." : "Analyze"}
            </button>
          </div>
        </form>

        {/* Quick Brand Pills */}
        {allBrands.length > 0 && (
          <div className="flex flex-wrap gap-2">
            <span className="text-sm text-gray-500 mr-2">
              Popular brands:
            </span>
            {allBrands.slice(0, 10).map((brand) => (
              <button
                key={brand}
                onClick={() => selectBrand(brand)}
                className="px-3 py-1 bg-gradient-to-r from-novaPink/10 to-novaPurple/10 text-novaPurple rounded-full text-sm hover:from-novaPink/20 hover:to-novaPurple/20 transition-colors font-medium"
              >
                {brand}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Results */}
      {results && results.length > 0 && (
        <div>
          <h2 className="text-2xl font-bold mb-6 text-novaDark flex items-center gap-2">
            👥 Influencers Working with "{brandName}"
          </h2>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {results.map((influencer, idx) => (
              <div
                key={idx}
                className="bg-white rounded-2xl p-5 shadow-card hover:shadow-glow transition-all hover:-translate-y-1"
              >
                {/* Clickable influencer header */}
                <Link
                  to={`/app/influencer/${influencer.author}`}
                  className="flex items-center gap-4 mb-4 group"
                >
                  <div className="h-12 w-12 rounded-full flex items-center justify-center font-bold text-white bg-gradient-to-br from-novaPink to-novaBlue text-lg group-hover:scale-105 transition">
                    {influencer.author?.[0]?.toUpperCase() ?? "?"}
                  </div>
                  <div>
                    <h3 className="font-bold text-novaDark group-hover:text-novaPurple transition">
                      @{influencer.author}
                    </h3>
                    <p className="text-sm text-gray-500">
                      {influencer.video_count} video
                      {influencer.video_count !== 1 ? "s" : ""}
                    </p>
                  </div>
                </Link>

                {/* Stats */}
                <div className="grid grid-cols-2 gap-3 text-sm mb-3">
                  <Stat label="Videos" value={influencer.video_count} />
                  <Stat
                    label="Avg ER"
                    value={`${influencer.avg_engagement_rate}%`}
                    highlight
                  />
                </div>

                {/* Collaboration Types */}
                {Object.keys(influencer.collab_types).length > 0 && (
                  <div className="mb-3">
                    <p className="text-xs text-gray-400 mb-1">
                      Collaboration Types
                    </p>
                    <div className="flex flex-wrap gap-1">
                      {Object.entries(influencer.collab_types).map(
                        ([type, count]) => (
                          <span
                            key={type}
                            className="px-2 py-0.5 bg-gradient-to-r from-novaPink/10 to-novaPurple/10 text-novaPurple rounded-full text-xs font-medium"
                          >
                            {type}: {count}
                          </span>
                        )
                      )}
                    </div>
                  </div>
                )}

                {/* Detection Sources */}
                {Object.keys(influencer.detection_sources).length > 0 && (
                  <div>
                    <p className="text-xs text-gray-400 mb-1">
                      Detected From
                    </p>
                    <div className="flex flex-wrap gap-1">
                      {Object.entries(influencer.detection_sources).map(
                        ([source, count]) => (
                          <span
                            key={source}
                            className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded-full text-xs"
                          >
                            {source}: {count}
                          </span>
                        )
                      )}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* No Results */}
      {results && results.length === 0 && (
        <div className="bg-white rounded-2xl shadow-card p-12 text-center">
          <div className="text-5xl mb-4">🔍</div>
          <h3 className="text-xl font-semibold text-novaDark mb-2">
            No results found
          </h3>
          <p className="text-gray-500">
            No influencers found working with "{brandName}".
          </p>
        </div>
      )}

      {/* Empty State */}
      {!results && !loading && (
        <div className="bg-white rounded-2xl shadow-card p-12 text-center">
          <div className="text-6xl mb-6">🏆</div>
          <h3 className="text-2xl font-bold text-novaDark mb-2">
            Discover Brand Partnerships
          </h3>
          <p className="text-gray-600 max-w-md mx-auto">
            Search for any brand to see which influencers collaborate with them
          </p>
        </div>
      )}
    </div>
  );
}

function Stat({ label, value, highlight }) {
  return (
    <div>
      <p className="text-xs text-gray-400">{label}</p>
      <p
        className={`font-semibold ${
          highlight ? "text-novaPurple" : "text-novaDark"
        }`}
      >
        {value ?? "—"}
      </p>
    </div>
  );
}
