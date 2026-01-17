import { useState, useEffect } from "react";
import InfluencerAvatar from "./InfluencerAvatar";
import { formatNumber } from "../utils/formatNumber";

export default function InfluencerCard({ influencer, onClick }) {
  const [isFavorite, setIsFavorite] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem("medianova-favorites");
    if (saved) {
      const favorites = JSON.parse(saved);
      setIsFavorite(favorites.some((fav) => fav.username === influencer.username));
    }
  }, [influencer.username]);

  const toggleFavorite = (e) => {
    e.stopPropagation(); // Prevent card click
    
    const saved = localStorage.getItem("medianova-favorites");
    let favorites = saved ? JSON.parse(saved) : [];

    if (isFavorite) {
      // Remove from favorites
      favorites = favorites.filter((fav) => fav.username !== influencer.username);
    } else {
      // Add to favorites
      favorites.push(influencer);
    }

    localStorage.setItem("medianova-favorites", JSON.stringify(favorites));
    setIsFavorite(!isFavorite);
  };

  return (
    <div
      onClick={onClick}
      className="bg-white rounded-2xl p-5 shadow-card hover:shadow-glow transition-all hover:-translate-y-1 cursor-pointer relative"
    >
      {/* Favorite Button */}
      <button
        onClick={toggleFavorite}
        className="absolute top-4 right-4 w-8 h-8 rounded-full bg-white shadow-md flex items-center justify-center hover:scale-110 transition-transform z-10"
        title={isFavorite ? "Remove from favorites" : "Add to favorites"}
      >
        <span className={`text-lg ${isFavorite ? "text-red-500" : "text-gray-400"}`}>
          {isFavorite ? "❤️" : "🤍"}
        </span>
      </button>

      <div className="flex items-center gap-4 mb-4">
        <InfluencerAvatar influencer={influencer} />

        <div>
          <h3 className="font-bold text-novaDark">
            @{influencer.username}
          </h3>
          <p className="text-sm text-gray-500 line-clamp-1">
            {influencer.signature || "Creator on MediaNova"}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 text-sm">
        <Stat label="Followers" value={formatNumber(influencer.followers)}/>
        <Stat label="Videos" value={influencer.video_count ??
    influencer.videos_count ??
    influencer.videoCount ??
    influencer.videos?.length} />
        <Stat
          label="Avg ER"
          value={`${influencer.average_engagement_rate}%`}
          highlight
        />
        <Stat label="Hearts" value={formatNumber(
    influencer.hearts ??
    influencer.heart_count ??
    influencer.heartCount
  )} />
      </div>
      <div className="mt-4 text-sm text-novaPurple font-medium group-hover:underline">
        View profile →
      </div>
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