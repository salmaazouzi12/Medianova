// components/InfluencerFilters.jsx
import { useState } from "react";

export default function InfluencerFilters({ onChange }) {
  const [minFollowers, setMinFollowers] = useState("");
  const [sortBy, setSortBy] = useState("followers");

  function apply() {
    onChange({
      min_followers: minFollowers || 0,
      sort_by: sortBy,
    });
  }

  return (
    <div className="flex gap-4 mb-6">
      <input
        type="number"
        placeholder="Min followers"
        value={minFollowers}
        onChange={(e) => setMinFollowers(e.target.value)}
        className="border rounded px-3 py-2 w-40"
      />

      <select
        value={sortBy}
        onChange={(e) => setSortBy(e.target.value)}
        className="border rounded px-3 py-2"
      >
        <option value="followers">Followers</option>
        <option value="average_engagement_rate">Engagement rate</option>
        <option value="videoCount">Video count</option>
        <option value="heartCount">Hearts</option>
      </select>

      <button
        onClick={apply}
        className="bg-black text-white px-4 rounded"
      >
        Apply
      </button>
    </div>
  );
}
