import { useState } from "react";

export default function InfluencerAvatar({ influencer, size = "sm" }) {
  const [imageError, setImageError] = useState(false);
  const letter = influencer?.username?.[0]?.toUpperCase() ?? "?";

  const sizeClasses =
    size === "md"
      ? "h-24 w-24 text-3xl"
      : "h-12 w-12 text-lg";

  // Build avatar URL from backend
  const avatarUrl = influencer?.username 
    ? `http://localhost:8000/api/avatars/${influencer.username}`
    : null;

  // If we have a username and image hasn't errored, try to show the avatar
  if (avatarUrl && !imageError) {
    return (
      <div className="relative group">
        <img
          src={avatarUrl}
          alt={influencer.username}
          className={`rounded-full object-cover ${sizeClasses}`}
          onError={() => setImageError(true)} // Fallback to letter if image fails
        />
        {/* Glow effect on hover */}
        <div className="absolute inset-0 rounded-full blur-lg opacity-0 group-hover:opacity-40 transition bg-gradient-to-br from-novaPink to-novaPurple" />
      </div>
    );
  }

  // Fallback: Letter avatar with gradient
  return (
    <div
      className={`rounded-full flex items-center justify-center font-bold text-white bg-gradient-to-br from-novaPink to-novaBlue ${sizeClasses}`}
    >
      {letter}
    </div>
  );
}