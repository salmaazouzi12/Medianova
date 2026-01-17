import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { searchAll } from "../api/search";

export default function SearchResults() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const query = params.get("q");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!query) return;

    setLoading(true);
    searchAll(query).then((res) => {
      setResults(res);
      setLoading(false);
    });
  }, [query]);

  return (
    <div>
      <h2 className="text-xl font-bold mb-4">
        Results for “{query}”
      </h2>

      {loading && (
        <p className="text-gray-500">Searching…</p>
      )}

      {!loading && results.length === 0 && (
        <p className="text-gray-500">No results found.</p>
      )}

      <div className="space-y-3">
        {results.map((r, i) => {
          if (r.type === "user") {
            return (
              <div
                key={i}
                onClick={() =>
                  navigate(`/app/influencer/${r.username}`)
                }
                className="cursor-pointer border p-3 rounded hover:bg-gray-50"
              >
                <p className="font-semibold">@{r.username}</p>
                <p className="text-sm">{r.bio}</p>
                <p className="text-xs">
                  Followers: {r.followers}
                </p>
              </div>
            );
          }

          if (r.type === "video") {
            return (
              <div key={i} className="border p-3 rounded">
                <p className="text-sm">{r.caption}</p>
                <p className="text-xs text-gray-600">
                  ❤️ {r.likes} · 👁 {r.views} · @{r.author}
                </p>
              </div>
            );
          }

          return null;
        })}
      </div>
    </div>
  );
}
