// hooks/useShortlist.js
import { useEffect, useState } from "react";

export function useShortlist() {
  const [list, setList] = useState([]);

  useEffect(() => {
    const saved = JSON.parse(localStorage.getItem("shortlist") || "[]");
    setList(saved);
  }, []);

  function toggle(username) {
    setList((prev) => {
      const next = prev.includes(username)
        ? prev.filter((u) => u !== username)
        : [...prev, username];
      localStorage.setItem("shortlist", JSON.stringify(next));
      return next;
    });
  }

  return { list, toggle };
}
