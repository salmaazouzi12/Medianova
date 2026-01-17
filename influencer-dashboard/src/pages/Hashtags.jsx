import { useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";

export default function Hashtags() {
  const [keyword, setKeyword] = useState("");
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!keyword.trim()) return;

    setLoading(true);
    try {
      const res = await api.get(
        `/api/labels/search?keyword=${encodeURIComponent(keyword.trim())}`
      );
      setResults(res.data);
    } catch (error) {
      console.error("Error searching hashtags:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-10">
      {/* Header */}
      <h1 className="text-4xl font-bold">
        <span className="bg-gradient-to-r from-novaPink to-novaPurple bg-clip-text text-transparent">
          Hashtags
        </span>
      </h1>

      {/* Search Section */}
      <div className="bg-white rounded-2xl p-6 shadow-card">
        <form onSubmit={handleSearch}>
          <div className="flex gap-3">
            <div className="flex-1 relative">
              <span className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400 text-xl">
                #
              </span>
              <input
                type="text"
                value={keyword}
                onChange={(e) => setKeyword(e.target.value)}
                placeholder="Search hashtags (e.g., fashion, beauty, food)..."
                className="w-full pl-12 pr-4 py-3 border-2 border-gray-200 rounded-xl focus:border-novaPurple focus:outline-none transition-colors"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="px-8 py-3 bg-gradient-to-r from-novaPink to-novaPurple text-white rounded-xl font-semibold hover:shadow-glow transition-all disabled:opacity-50"
            >
              {loading ? "Searching..." : "Search"}
            </button>
          </div>
        </form>
      </div>

      {/* Results */}
      {results && results.results && results.results.length > 0 && (
        <div>
          <h2 className="text-2xl font-bold mb-6 text-novaDark">
            Videos with #{results.query}
          </h2>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {results.results.map((item, idx) => (
              <div
                key={idx}
                className="bg-white rounded-2xl shadow-card p-4 space-y-3"
              >
                {/* Influencer header */}
                <Link
                  to={`/app/influencer/${item.author}`}
                  className="flex items-center gap-3 group"
                >
                  <div className="h-10 w-10 rounded-full flex items-center justify-center font-bold text-white bg-gradient-to-br from-novaPink to-novaBlue text-sm group-hover:scale-105 transition">
                    {item.author?.[0]?.toUpperCase() ?? "?"}
                  </div>
                  <div>
                    <h3 className="font-bold text-novaDark text-sm group-hover:text-novaPurple transition">
                      @{item.author}
                    </h3>
                    <p className="text-xs text-gray-500">Creator</p>
                  </div>
                </Link>

                {/* Caption */}
                <p className="text-sm text-gray-700 line-clamp-2">
                  {item.caption}
                </p>

                {/* Brands */}
                {item.brands && item.brands.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {item.brands.map((brand, bidx) => (
                      <span
                        key={bidx}
                        className="px-2 py-0.5 bg-pink-100 text-pink-700 rounded-full text-xs font-medium"
                      >
                        {brand}
                      </span>
                    ))}
                  </div>
                )}

                {/* Hashtags */}
                {item.labels && (
                  <div className="flex flex-wrap gap-1">
                    {item.labels.map((label, lidx) => (
                      <span
                        key={lidx}
                        className="text-xs text-novaPurple font-semibold"
                      >
                        #{label}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* No Results */}
      {results && results.results && results.results.length === 0 && (
        <div className="bg-white rounded-2xl shadow-card p-12 text-center">
          <div className="text-5xl mb-4">🔍</div>
          <h3 className="text-xl font-semibold text-novaDark mb-2">
            No results found
          </h3>
          <p className="text-gray-500">
            No videos found with #{results.query}. Try searching for another
            hashtag.
          </p>
        </div>
      )}

      {/* Empty State */}
      {!results && !loading && (
        <div className="bg-white rounded-2xl shadow-card p-12 text-center">
          <div className="text-6xl mb-6">#️⃣</div>
          <h3 className="text-2xl font-bold text-novaDark mb-2">
            Discover Trending Hashtags
          </h3>
          <p className="text-gray-600 max-w-md mx-auto">
            Search for any hashtag to find videos, creators, and brand
            collaborations using that tag
          </p>
        </div>
      )}
    </div>
  );
}
