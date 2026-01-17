import { useState } from "react";
import VideoModal from "./VideoModal";

export default function VideoCard({ video }) {
  const [isPlaying, setIsPlaying] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);

  // Toggle play/pause on the card
  const handleVideoClick = (e) => {
    // If modal is open, don't toggle play/pause
    if (isModalOpen) return;

    const videoEl = e.currentTarget.querySelector('video');
    if (videoEl.paused) {
      videoEl.play();
      setIsPlaying(true);
    } else {
      videoEl.pause();
      setIsPlaying(false);
    }
  };

  // Open modal and pause the card video if playing
  const handleOpenModal = (e) => {
    e.stopPropagation(); // prevent card click from toggling video
    const videoEl = e.currentTarget.querySelector('video');
    if (videoEl && !videoEl.paused) videoEl.pause();
    setIsPlaying(false);
    setIsModalOpen(true);
  };

  return (
    <>
      {/* Video Card */}
      <div
        className="border-2 border-gray-100 rounded-xl overflow-hidden hover:border-novaPurple/30 transition-all hover:shadow-md cursor-pointer"
        onClick={handleOpenModal} // open modal on card click
      >
        {/* Video Player */}
        <div 
          onClick={handleVideoClick}
          className="relative cursor-pointer bg-black group"
        >
          <video
            src={`http://localhost:8000/api/videos/${video.id}/stream`}
            className="w-full aspect-[9/16] object-cover"
            preload="metadata"
            onPlay={() => setIsPlaying(true)}
            onPause={() => setIsPlaying(false)}
          />
          
          {/* Play/Pause Overlay */}
          {!isPlaying && (
            <div className="absolute inset-0 flex items-center justify-center bg-black/30 group-hover:bg-black/40 transition-colors">
              <div className="w-16 h-16 rounded-full bg-white/90 flex items-center justify-center">
                <svg className="w-8 h-8 text-black ml-1" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M8 5v14l11-7z"/>
                </svg>
              </div>
            </div>
          )}

          {/* Stats Overlay */}
          <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent p-3">
            <div className="flex items-center gap-3 text-white text-sm">
              <span className="flex items-center gap-1">
                ❤️ {video.likes?.toLocaleString() || 0}
              </span>
              <span className="flex items-center gap-1">
                💬 {video.comments?.toLocaleString() || 0}
              </span>
              <span className="flex items-center gap-1">
                👁️ {(video.views || video.playcount)?.toLocaleString() || 0}
              </span>
            </div>
          </div>
        </div>

        {/* Video Info */}
        <div className="p-3 space-y-2">
          {/* Engagement Rate Badge */}
          <div className="flex items-center gap-2">
            <span className="px-2 py-1 bg-gradient-to-r from-novaPink/10 to-novaPurple/10 text-novaPurple rounded-full text-xs font-semibold">
              📈 ER {video.engagement_rate}%
            </span>
            {video.duration && (
              <span className="text-xs text-gray-500">
                ⏱️ {Math.floor(video.duration)}s
              </span>
            )}
          </div>

          {/* Caption */}
          <p className="text-sm text-gray-700 line-clamp-2">
            {video.description || video.caption || "No description"}
          </p>

          {/* Brands */}
          {video.brands && video.brands.length > 0 && (
            <div className="flex flex-wrap gap-1">
              {video.brands.map((brand, idx) => (
                <span
                  key={idx}
                  className="px-2 py-0.5 bg-pink-100 text-pink-700 rounded text-xs font-medium"
                >
                  🏷️ {typeof brand === 'string' ? brand : brand.name}
                </span>
              ))}
            </div>
          )}

          {/* Hashtags */}
          {video.hashtags && video.hashtags.length > 0 && (
            <div className="flex flex-wrap gap-1">
              {video.hashtags.slice(0, 3).map((tag, idx) => (
                <span
                  key={idx}
                  className="text-xs text-novaPurple font-medium"
                >
                  #{tag}
                </span>
              ))}
              {video.hashtags.length > 3 && (
                <span className="text-xs text-gray-400">
                  +{video.hashtags.length - 3} more
                </span>
              )}
            </div>
          )}

          {/* Music */}
          {video.music && video.music.title && (
            <div className="text-xs text-gray-500 flex items-center gap-1">
              🎵 {video.music.title}
            </div>
          )}
        </div>
      </div>

      {/* Full-screen Modal */}
      {isModalOpen && (
        <VideoModal
          videoId={video.id}
          onClose={() => setIsModalOpen(false)}
        />
      )}
    </>
  );
}
