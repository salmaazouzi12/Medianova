import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import InfluencerCard from "../components/InfluencerCard";
import { getInfluencers } from "../api/influencers";
import { api } from "../api/client";
import { Link } from "react-router-dom";

/* -----------------------------
   Reusable Bento Video Cell
------------------------------ */
function BentoVideo({ video }) {
  return (
    <div className="w-full h-full rounded-3xl overflow-hidden relative group cursor-pointer">
      <video
        src={`http://localhost:8000/api/videos/${video.id}/stream`}
        className="w-full h-full object-cover"
        muted
        loop
        autoPlay
        playsInline
      />
      <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
    </div>
  );
}

export default function Influencers() {
  const [data, setData] = useState([]);
  const [sampleVideos, setSampleVideos] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    getInfluencers().then(setData);

    api.get("/api/videos").then((res) => {
      const shuffled = [...res.data].sort(() => 0.5 - Math.random());
      setSampleVideos(shuffled.slice(0, 5));
    });
  }, []);

  return (
    <div className="space-y-12">
      {/* Page Title with AI Search Button */}
      <div className="flex items-center justify-between">
        <h1 className="text-4xl font-bold">
          <span className="bg-gradient-to-r from-novaPink to-novaPurple bg-clip-text text-transparent">
            Creators
          </span>
        </h1>
        
        <Link
  to="/app/ai-search"
  className="bg-gradient-to-r from-novaPink to-novaPurple text-white font-semibold py-3 px-6 rounded-xl hover:shadow-glow transition-all flex items-center gap-2 no-underline"
>
  <svg
    xmlns="http://www.w3.org/2000/svg"
    className="h-5 w-5"
    viewBox="0 0 20 20"
    fill="currentColor"
  >
    <path
      fillRule="evenodd"
      d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z"
      clipRule="evenodd"
    />
  </svg>
  Try AI Search
</Link>
      </div>

      {/* -----------------------------
           Centered 3x3 Bento Grid
      ------------------------------ */}
      <div className="flex justify-center">
        <div className="grid grid-cols-3 grid-rows-3 gap-4 aspect-square w-full max-w-4xl">
          {/* (1,1) Video */}
          {sampleVideos[0] && (
            <div className="col-start-1 row-start-1">
              <BentoVideo video={sampleVideos[0]} />
            </div>
          )}

          {/* (2,1) Text */}
          <div className="col-start-2 row-start-1 rounded-3xl bg-gradient-to-br from-novaPurple to-purple-700 flex items-center justify-center">
            <h3 className="text-2xl font-black text-white text-center leading-tight">
              Manage
              <br />
              Talents
            </h3>
          </div>

          {/* (3,1) Video */}
          {sampleVideos[1] && (
            <div className="col-start-3 row-start-1">
              <BentoVideo video={sampleVideos[1]} />
            </div>
          )}

          {/* (1,2) Video */}
          {sampleVideos[2] && (
            <div className="col-start-1 row-start-2">
              <BentoVideo video={sampleVideos[2]} />
            </div>
          )}

          {/* (2,2) Text */}
          <div className="col-start-2 row-start-2 rounded-3xl bg-gradient-to-br from-novaPink to-pink-500 flex items-center justify-center">
            <h3 className="text-2xl font-black text-white text-center leading-tight">
              Track
              <br />
              Trends
            </h3>
          </div>

          {/* (3,2) Video */}
          {sampleVideos[3] && (
            <div className="col-start-3 row-start-2">
              <BentoVideo video={sampleVideos[3]} />
            </div>
          )}

          {/* (1,3) Text */}
          <div className="col-start-1 row-start-3 rounded-3xl bg-gradient-to-br from-purple-500 to-purple-600 flex items-center justify-center">
            <h3 className="text-xl font-black text-white text-center leading-tight">
              compare
              <br />
              performance
            </h3>
          </div>

          {/* (2,3) Video */}
          {sampleVideos[4] && (
            <div className="col-start-2 row-start-3">
              <BentoVideo video={sampleVideos[4]} />
            </div>
          )}

          {/* (3,3) Text */}
          <div className="col-start-3 row-start-3 rounded-3xl bg-gradient-to-br from-pink-400 to-pink-600 flex items-center justify-center">
            <h3 className="text-xl font-black text-white text-center leading-tight">
              All in
              <br />
              One Place
            </h3>
          </div>
        </div>
      </div>

      {/* -----------------------------
           Influencer Grid
      ------------------------------ */}
      <div>
        <h2 className="text-2xl font-bold mb-6 text-novaDark">
          All Creators ({data.length})
        </h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {data.map((inf) => (
            <InfluencerCard
              key={inf.username}
              influencer={inf}
              onClick={() =>
                navigate(`/app/influencer/${inf.username}`)
              }
            />
          ))}
        </div>
      </div>
    </div>
  );
}