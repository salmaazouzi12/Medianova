import { useEffect, useState } from "react";
import { api } from "../api/client";

export default function VideoModal({ videoId, onClose }) {
  const [data, setData] = useState(null);

  useEffect(() => {
    api.get(`/api/videos/${videoId}`).then((res) => {
      setData(res.data);
    });
  }, [videoId]);

  if (!data) return null;

  // Brand entry (may be null = organic)
  const brandEntry =
    Array.isArray(data.brands) && data.brands.length > 0
      ? data.brands[0]
      : null;

  // Normalize backend collab type
  const normalizedType = brandEntry?.collab_type
    ? brandEntry.collab_type
        .toLowerCase()
        .replace(/\s+/g, "_")
    : null;

  let label = "Organic";
  let className = "bg-gray-100 text-gray-700";

  if (normalizedType === "sponsorship" || normalizedType === "sponsored") {
    label = "Sponsored";
    className = "bg-purple-100 text-purple-800";
  } else if (normalizedType === "product_review") {
    label = "Product review";
    className = "bg-blue-100 text-blue-800";
  } else if (normalizedType === "service_review") {
    label = "Service review";
    className = "bg-green-100 text-green-800";
  } else if (normalizedType === "event_coverage") {
    label = "Event coverage";
    className = "bg-orange-100 text-orange-800";
  }

  // Safe debug logs (optional)
  console.log("COLLAB TYPE:", brandEntry?.collab_type);
  console.log("NORMALIZED:", normalizedType);
  console.log("LABEL:", label);

 return (
  <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-50">
    <div className="relative bg-white w-full max-w-5xl max-h-[90vh] rounded-xl overflow-y-auto">

      {/* Close button */}
      <button
        onClick={onClose}
        className="absolute top-3 right-3 text-lg font-semibold text-gray-600 hover:text-red-500 z-10"
      >
        ✕
      </button>

      {/* Video player */}
      <div className="bg-black aspect-video">
        <video
          controls
          autoPlay
          src={`http://localhost:8000/api/videos/${data.id}/stream`}
          className="w-full h-full"
        />
      </div>

      {/* Content */}
      <div className="p-5">
        <p className="font-semibold mb-2">
          {data.description}
        </p>

        {/* Badge */}
        <div className="flex items-center gap-2 mb-4">
          <span
            className={`text-xs px-2 py-1 rounded ${className}`}
          >
            {label}
          </span>

          {brandEntry && (
            <span className="text-xs text-gray-600">
              {brandEntry.name}
            </span>
          )}
        </div>

        <div className="grid grid-cols-2 gap-2 text-sm">
          <p>Views: {data.playcount}</p>
          <p>Likes: {data.likes}</p>
          <p>Comments: {data.comments}</p>
          <p>Shares: {data.shares}</p>
          <p>Engagement: {data.engagement_rate}%</p>
          <p>Duration: {data.file?.duration ?? "—"}s</p>
        </div>
      </div>
    </div>
  </div>
);

}
