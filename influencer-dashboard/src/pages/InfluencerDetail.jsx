import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getInfluencer } from "../api/influencers";
import VideoCard from "../components/VideoCard";
import InfluencerAvatar from "../components/InfluencerAvatar";
import { formatNumber } from "../utils/formatNumber";

export default function InfluencerDetail() {
  const { username } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);

  useEffect(() => {
    getInfluencer(username).then(setData);
  }, [username]);

  if (!data) return <p>Loading...</p>;

  return (
    <div>
      <button 
        onClick={() => navigate(-1)} 
        className="mb-6 text-novaPurple hover:text-novaPink transition-colors flex items-center gap-2"
      >
        ← Back
      </button>

      {/* Profile Header */}
      <div className="bg-white rounded-2xl p-6 shadow-card mb-6">
        <div className="flex items-start gap-6">
          {/* Avatar */}
          <InfluencerAvatar influencer={data} size="lg" />

          {/* Profile Info */}
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-2">
              <h1 className="text-3xl font-bold text-novaDark">@{data.username}</h1>
              {data.verified && (
                <span className="text-blue-500" title="Verified">✓</span>
              )}
            </div>
            
            {data.nickname && (
              <p className="text-lg text-gray-600 mb-2">{data.nickname}</p>
            )}
            
            <p className="text-gray-700 mb-4">{data.signature || "Content creator"}</p>

            {/* Stats Grid */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <StatBox label="Followers" value={formatNumber(data.followers)} />
              <StatBox label="Following" value={formatNumber(data.following)} />
              <StatBox label="Videos" value={data.video_count} />
              <StatBox label="Avg ER" value={`${data.average_engagement_rate}%`} highlight />
            </div>
          </div>
        </div>
      </div>

      {/* Videos Section */}
      <div>
        <h2 className="text-2xl font-bold text-novaDark mb-4">
          Videos ({data.videos?.length || 0})
        </h2>
        
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {data.videos?.map((v) => (
            <VideoCard key={v.id} video={v} />
          ))}
        </div>

        {(!data.videos || data.videos.length === 0) && (
          <p className="text-center text-gray-500 py-8">No videos available</p>
        )}
      </div>
    </div>
  );
}

function StatBox({ label, value, highlight }) {
  return (
    <div className="bg-gray-50 rounded-xl p-4">
      <p className="text-xs text-gray-500 mb-1">{label}</p>
      <p className={`text-xl font-bold ${highlight ? "text-novaPurple" : "text-novaDark"}`}>
        {value ?? "—"}
      </p>
    </div>
  );
}