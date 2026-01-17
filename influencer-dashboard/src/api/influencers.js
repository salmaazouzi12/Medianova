import { api } from "./client";

export async function getInfluencers(params = {}) {
  const res = await api.get("/api/influencers", { params });
  return res.data;
}

export async function getInfluencer(username) {
  const res = await api.get(`/api/influencers/${username}`);
  return res.data;
}

