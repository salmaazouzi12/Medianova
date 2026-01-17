// pages/Compare.jsx
import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { getInfluencer } from "../api/influencers";

export default function Compare() {
  const [params] = useSearchParams();
  const users = params.getAll("u");
  const [data, setData] = useState([]);

  useEffect(() => {
    Promise.all(users.map(getInfluencer)).then(setData);
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Compare Influencers</h1>

      <div className="grid grid-cols-3 gap-6">
        {data.map((inf) => (
          <div key={inf.username} className="border rounded p-4">
            <h2 className="font-bold mb-2">@{inf.username}</h2>
            <p>Followers: {inf.followers}</p>
            <p>Videos: {inf.video_count}</p>
            <p>Avg ER: {inf.average_engagement_rate}%</p>
          </div>
        ))}
      </div>
    </div>
  );
}
