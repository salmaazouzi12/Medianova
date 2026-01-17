// api/search.js
import { api } from "./client";

export async function searchAll(query) {
  const res = await api.get("/api/search", {
    params: { q: query },
  });
  return res.data.results;
}
