import { useState } from "react";
import { api } from "../api/client";
import InfluencerCard from "../components/InfluencerCard";
import { useNavigate } from "react-router-dom";

export default function SemanticSearch() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({
    minFollowers: "",
    maxFollowers: "",
    minEngagement: "",
  });
  const navigate = useNavigate();

  const exampleQueries = [
    "Fashion influencers who focus on sustainable brands",
    "Tech reviewers with clear explanations for beginners",
    "Food bloggers who create healthy recipe content",
    "Lifestyle creators focused on wellness and fitness",
    "Beauty influencers who do makeup tutorials",
  ];

  const handleSearch = async (e) => {
    e?.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError(null);
    setResults([]);

    try {
      const params = new URLSearchParams({ q: query });
      
      if (filters.minFollowers) params.append("min_followers", filters.minFollowers);
      if (filters.maxFollowers) params.append("max_followers", filters.maxFollowers);
      if (filters.minEngagement) params.append("min_engagement", filters.minEngagement);

      const response = await api.get(`/api/search/semantic?${params.toString()}`);
      setResults(response.data.results || []);
    } catch (err) {
      console.error("Search error:", err);
      setError(
        err.response?.data?.detail || 
        "Search failed. The semantic search index might not be built yet."
      );
    } finally {
      setLoading(false);
    }
  };

  const useExampleQuery = (exampleQuery) => {
    setQuery(exampleQuery);
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-4xl font-bold mb-4">
          <span className="bg-gradient-to-r from-novaPink to-novaPurple bg-clip-text text-transparent">
            AI-Powered Search
          </span>
        </h1>
        <p className="text-gray-600 text-lg">
          Search using natural language. Our AI understands what you're looking for.
        </p>
      </div>

      {/* Search Form */}
      <div className="bg-white rounded-2xl shadow-card p-6">
        <form onSubmit={handleSearch} className="space-y-4">
          {/* Main Search Input */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              What kind of influencer are you looking for?
            </label>
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g., Fashion influencers who create sustainable content with high engagement..."
              className="w-full p-4 border border-gray-300 rounded-xl focus:ring-2 focus:ring-novaPurple focus:border-transparent resize-none"
              rows={3}
            />
          </div>

          {/* Example Queries */}
          <div>
            <p className="text-sm text-gray-600 mb-2">Try these examples:</p>
            <div className="flex flex-wrap gap-2">
              {exampleQueries.map((example, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => useExampleQuery(example)}
                  className="text-xs px-3 py-1.5 bg-gray-100 hover:bg-novaPurple hover:text-white rounded-full transition-colors"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>

          {/* Filters */}
          <details className="border border-gray-200 rounded-xl p-4">
            <summary className="cursor-pointer font-medium text-gray-700">
              Advanced Filters (Optional)
            </summary>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
              <div>
                <label className="block text-sm text-gray-600 mb-1">Min Followers</label>
                <input
                  type="number"
                  value={filters.minFollowers}
                  onChange={(e) => setFilters({ ...filters, minFollowers: e.target.value })}
                  placeholder="e.g., 10000"
                  className="w-full p-2 border border-gray-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-sm text-gray-600 mb-1">Max Followers</label>
                <input
                  type="number"
                  value={filters.maxFollowers}
                  onChange={(e) => setFilters({ ...filters, maxFollowers: e.target.value })}
                  placeholder="e.g., 100000"
                  className="w-full p-2 border border-gray-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-sm text-gray-600 mb-1">Min Engagement Rate (%)</label>
                <input
                  type="number"
                  step="0.1"
                  value={filters.minEngagement}
                  onChange={(e) => setFilters({ ...filters, minEngagement: e.target.value })}
                  placeholder="e.g., 3.5"
                  className="w-full p-2 border border-gray-300 rounded-lg"
                />
              </div>
            </div>
          </details>

          {/* Search Button */}
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="w-full bg-gradient-to-r from-novaPink to-novaPurple text-white font-semibold py-3 px-6 rounded-xl hover:shadow-glow transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? "Searching..." : " Search with AI"}
          </button>
        </form>
      </div>

      {/* Error Message */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-4">
          <p className="text-red-800 font-medium">⚠️ Search Error</p>
          <p className="text-red-600 text-sm mt-1">{error}</p>
          <p className="text-red-500 text-xs mt-2">
            To enable AI search, run: <code className="bg-red-100 px-2 py-1 rounded">python /app/build_index_standalone.py</code>
          </p>
        </div>
      )}

      {/* Results */}
      {results.length > 0 && (
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-2xl font-bold text-novaDark">
              Results ({results.length})
            </h2>
            <p className="text-sm text-gray-600">
              Sorted by relevance
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {results.map((result) => (
              <div key={result.username} className="relative">
                {/* Match Score Badge */}
                {result.match_score && (
                  <div className="absolute top-2 left-2 z-10 bg-novaPurple text-white text-xs font-bold px-2 py-1 rounded-full shadow-lg">
                    {result.match_score}% match
                  </div>
                )}
                
                <InfluencerCard
                  influencer={result}
                  onClick={() => navigate(`/app/influencer/${result.username}`)}
                />
              </div>
            ))}
          </div>
        </div>
      )}

      {/* No Results */}
      {!loading && !error && results.length === 0 && query && (
        <div className="text-center py-12">
          <p className="text-gray-500 text-lg">
            No influencers found matching your search.
          </p>
          <p className="text-gray-400 text-sm mt-2">
            Try adjusting your filters or using different keywords.
          </p>
        </div>
      )}

      {/* Info Box */}
      <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-2xl p-6">
        <h3 className="font-bold text-novaDark mb-2"> How it works</h3>
        <ul className="text-sm text-gray-700 space-y-1">
          <li>• Our AI understands the meaning of your query, not just keywords</li>
          <li>• Searches across bios, video descriptions, hashtags, and content themes</li>
          <li>• Results are ranked by semantic similarity to your query</li>
          <li>• More specific queries give better results</li>
        </ul>
      </div>
    </div>
  );
}