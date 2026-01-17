import { useNavigate } from "react-router-dom";
import logo from "../assets/medianova-logo.png";

export default function Landing() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-white">
      {/* Hero Section - No Header */}
      <section className="max-w-7xl mx-auto px-6 py-20">
        <div className="flex items-center gap-12">
          {/* Hero Content */}
          <div className="flex-1">
            <h1 className="text-7xl font-black leading-tight mb-8">
              <span className="text-novaPink">DISCOVER</span>,{" "}
              <span className="text-novaPurple">ANALYZE</span>
              <br />
              AND <span className="text-pink-500">COLLABORATE</span>
              <br />
              WITH CREATORS!
            </h1>

            <p className="text-xl text-gray-600 mb-12 max-w-2xl">
              MediaNova helps brands explore creator performance, compare engagement, 
              analyze brand collaborations, and shortlist influencers — all in one place.
            </p>

            {/* Action Buttons - Navigation */}
            <div className="flex gap-3">
              <button
                onClick={() => navigate("/app")}
                className="px-5 py-2 bg-black text-white rounded-lg font-semibold text-sm hover:bg-gray-800 transition"
              >
                Explore Creators
              </button>
              <button
                onClick={() => navigate("/app/brands")}
                className="px-5 py-2 border-2 border-black text-black rounded-lg font-semibold text-sm hover:bg-black hover:text-white transition"
              >
                For Brands
              </button>
            </div>
          </div>

          {/* Logo on Right - aligned with text */}
          <div className="flex-shrink-0">
            <img src={logo} alt="MediaNova" className="h-[400px] w-[400px] object-contain" />
          </div>
        </div>
      </section>

      {/* Bento Grid Features - Only cards with text */}
      <section className="max-w-7xl mx-auto px-6 pb-20">
        <div className="grid grid-cols-3 gap-4">
          {/* Card 1 - Creators */}
          <div 
            onClick={() => navigate("/app")}
            className="bg-purple-600 rounded-3xl p-6 h-48 flex flex-col justify-center cursor-pointer hover:scale-[1.02] transition-transform"
          >
            <h3 className="text-2xl font-black text-white">
              Explore<br />Thousands<br />of Creators
            </h3>
          </div>

          {/* Card 2 - Brand Collabs */}
          <div 
            onClick={() => navigate("/app/brands")}
            className="bg-gradient-to-br from-novaPink to-pink-500 rounded-3xl p-6 h-48 flex items-center justify-center cursor-pointer hover:scale-[1.02] transition-transform"
          >
            <h3 className="text-2xl font-black text-white text-center">
              Analyze<br />Brand<br />Collabs
            </h3>
          </div>

          {/* Card 3 - Performance */}
          <div 
            onClick={() => navigate("/app/benchmark")}
            className="bg-gradient-to-br from-novaPurple to-purple-700 rounded-3xl p-6 h-48 flex items-center justify-center cursor-pointer hover:scale-[1.02] transition-transform"
          >
            <h3 className="text-2xl font-black text-white text-center">
              Track<br />Performance
            </h3>
          </div>
        </div>
      </section>

      {/* Second Feature Row */}
      <section className="max-w-7xl mx-auto px-6 pb-20">
        <div className="grid grid-cols-3 gap-4">
          {/* Hashtags */}
          <div 
            onClick={() => navigate("/app/hashtags")}
            className="bg-gradient-to-br from-purple-400 to-purple-600 rounded-3xl p-6 h-48 flex items-center justify-center cursor-pointer hover:scale-[1.02] transition-transform"
          >
            <h3 className="text-2xl font-black text-white text-center">
              Discover<br />Trending<br />Hashtags
            </h3>
          </div>

          {/* Benchmark */}
          <div 
            onClick={() => navigate("/app/benchmark")}
            className="bg-gradient-to-br from-pink-400 to-pink-600 rounded-3xl p-6 h-48 flex items-center justify-center cursor-pointer hover:scale-[1.02] transition-transform"
          >
            <h3 className="text-2xl font-black text-white text-center">
              Compare<br />Influencers
            </h3>
          </div>

          {/* Shortlist */}
          <div 
            onClick={() => navigate("/app/shortlist")}
            className="bg-pink-500 rounded-3xl p-6 h-48 flex items-center justify-center cursor-pointer hover:scale-[1.02] transition-transform"
          >
            <h3 className="text-2xl font-black text-white text-center">
              Save &<br />Manage<br />Shortlists
            </h3>
          </div>
        </div>
      </section>

      {/* Footer CTA */}
      <section className="bg-gradient-to-r from-novaPink to-novaPurple py-20">
        <div className="max-w-4xl mx-auto px-6 text-center">
          <h2 className="text-5xl font-black text-white mb-6">
            Ready to find your perfect creators?
          </h2>
          <p className="text-xl text-white/90 mb-8">
            Start exploring Tunisia's top influencers and make data-driven decisions.
          </p>
          <button
            onClick={() => navigate("/app")}
            className="px-12 py-5 bg-white text-novaPurple rounded-xl font-bold text-xl hover:shadow-2xl transition-all"
          >
            Get Started Free
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-gray-200 py-12">
        <div className="max-w-7xl mx-auto px-6 text-center text-gray-600">
          <img src={logo} alt="MediaNova" className="h-12 mx-auto mb-4" />
          <p className="text-sm">
            © 2026 MediaNova. Empowering brands to connect with authentic creators.
          </p>
        </div>
      </footer>
    </div>
  );
}