
import { useNavigate } from "react-router-dom";
import logo from "../assets/medianova-logo.png";

export default function AppHeader() {
  const navigate = useNavigate();

  const navItems = [
    { label: "Creators", path: "/app" },
    { label: "Brands", path: "/app/brands" },
    { label: "Hashtags", path: "/app/hashtags" },
    { label: "Benchmark", path: "/app/benchmark" },
    { label: "Saved", path: "/app/shortlist" },
    { label: "AI Search", path: "/app/ai-search" },
  ];

  return (
    <header className="sticky top-0 z-50 bg-white/80 backdrop-blur border-b border-novaPurple/20">
      <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
        <div
          onClick={() => navigate("/app")}
          className="flex items-center gap-3 cursor-pointer"
        >
          <img
            src={logo}
            alt="MediaNova"
            className="h-16 scale-150 origin-left"
          />
        </div>

        <nav className="flex gap-6 text-sm font-semibold text-gray-600">
          {navItems.map((item) => (
            <button
              key={item.label}
              onClick={() => navigate(item.path)}
              className="hover:text-novaPurple transition"
            >
              {item.label}
            </button>
          ))}
        </nav>
      </div>
    </header>
  );
}