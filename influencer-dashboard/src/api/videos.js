import { api } from "./client";

export async function getVideos() {
  const res = await api.get("/api/videos");
  return res.data;
}
