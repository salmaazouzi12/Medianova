// components/SearchBar.jsx
import { useState } from "react";

export default function SearchBar({ onSearch }) {
  const [q, setQ] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    if (!q.trim()) return;
    onSearch(q);
  }

  return (
    <form onSubmit={handleSubmit} className="mb-6">
      <input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="Search creators, videos, hashtags…"
        className="w-full border rounded px-4 py-2"
      />
    </form>
  );
}
