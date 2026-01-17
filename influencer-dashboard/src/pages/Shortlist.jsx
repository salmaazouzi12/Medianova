import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import InfluencerCard from "../components/InfluencerCard";
import { api } from "../api/client";

export default function Shortlist() {
  const [favorites, setFavorites] = useState([]);
  const [showExportModal, setShowExportModal] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [exportForm, setExportForm] = useState({
    brandName: "",
    campaignName: "",
    agencyName: "MediaNova Agency",
    notes: ""
  });
  const navigate = useNavigate();

  useEffect(() => {
    loadFavorites();
    
    // Listen for changes to favorites
    const handleStorageChange = () => {
      loadFavorites();
    };
    
    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, []);

  const loadFavorites = () => {
    const saved = localStorage.getItem("medianova-favorites");
    if (saved) {
      setFavorites(JSON.parse(saved));
    }
  };

  const removeFavorite = (username) => {
    const updated = favorites.filter((fav) => fav.username !== username);
    localStorage.setItem("medianova-favorites", JSON.stringify(updated));
    setFavorites(updated);
  };

  const clearAll = () => {
    if (window.confirm("Remove all favorites?")) {
      localStorage.removeItem("medianova-favorites");
      setFavorites([]);
    }
  };

  const handleExportPDF = async () => {
    if (!exportForm.brandName || !exportForm.campaignName) {
      alert("Please fill in Brand Name and Campaign Name");
      return;
    }

    setExporting(true);
    
    try {
      const usernames = favorites.map(f => f.username);
      
      const response = await api.post(
        "/api/export/pitch-deck",
        {
          usernames,
          brand_name: exportForm.brandName,
          campaign_name: exportForm.campaignName,
          agency_name: exportForm.agencyName,
          notes: exportForm.notes
        },
        { responseType: 'blob' }
      );

      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${exportForm.campaignName.replace(/\s+/g, '_')}_Pitch_Deck.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      
      setShowExportModal(false);
      setExportForm({
        brandName: "",
        campaignName: "",
        agencyName: "MediaNova Agency",
        notes: ""
      });
      
      alert("✅ PDF downloaded successfully!");
    } catch (error) {
      console.error("Export error:", error);
      alert("Failed to export PDF. " + (error.response?.data?.detail || error.message));
    } finally {
      setExporting(false);
    }
  };

  const handleExportCSV = async () => {
    try {
      const usernames = favorites.map(f => f.username);
      
      const response = await api.post(
        "/api/export/csv",
        { usernames },
        { responseType: 'blob' }
      );

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'influencers_export.csv');
      document.body.appendChild(link);
      link.click();
      link.remove();
      
      alert("✅ CSV downloaded successfully!");
    } catch (error) {
      console.error("Export error:", error);
      alert("Failed to export CSV");
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-novaDark">Saved Creators</h1>
          <p className="text-gray-600 mt-1">Your shortlisted influencers ({favorites.length})</p>
        </div>
        
        {favorites.length > 0 && (
          <div className="flex gap-3">
            <button
              onClick={handleExportCSV}
              className="px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition-colors flex items-center gap-2"
            >
              📊 Export CSV
            </button>
            <button
              onClick={() => setShowExportModal(true)}
              className="px-4 py-2 bg-gradient-to-r from-novaPink to-novaPurple text-white rounded-lg hover:shadow-glow transition-all flex items-center gap-2"
            >
              📄 Create Pitch Deck
            </button>
            <button
              onClick={clearAll}
              className="px-4 py-2 bg-red-100 hover:bg-red-200 text-red-700 rounded-lg transition-colors"
            >
              Clear All
            </button>
          </div>
        )}
      </div>

      {/* Empty State */}
      {favorites.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-2xl shadow-card">
          <div className="text-6xl mb-4">🤍</div>
          <h2 className="text-xl font-semibold text-gray-700 mb-2">No saved creators yet</h2>
          <p className="text-gray-500 mb-6">
            Click the heart icon on any creator card to save them here
          </p>
          <button
            onClick={() => navigate("/app")}
            className="px-6 py-3 bg-gradient-to-r from-novaPink to-novaPurple text-white rounded-lg hover:shadow-glow transition-all"
          >
            Explore Creators
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {favorites.map((inf) => (
            <div key={inf.username} className="relative">
              {/* Remove Button */}
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  removeFavorite(inf.username);
                }}
                className="absolute top-2 right-2 z-20 w-8 h-8 bg-red-500 hover:bg-red-600 text-white rounded-full flex items-center justify-center shadow-lg transition-all"
                title="Remove from favorites"
              >
                ×
              </button>
              
              <InfluencerCard
                influencer={inf}
                onClick={() => navigate(`/app/influencer/${inf.username}`)}
              />
            </div>
          ))}
        </div>
      )}

      {/* Export Modal */}
      {showExportModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6">
            <h2 className="text-2xl font-bold text-novaDark mb-4">Create Pitch Deck</h2>
            <p className="text-gray-600 text-sm mb-6">
              Generate a professional PDF with your selected {favorites.length} creator{favorites.length !== 1 ? 's' : ''}
            </p>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Brand Name *
                </label>
                <input
                  type="text"
                  value={exportForm.brandName}
                  onChange={(e) => setExportForm({...exportForm, brandName: e.target.value})}
                  placeholder="e.g., Nike"
                  className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-novaPurple focus:border-transparent"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Campaign Name *
                </label>
                <input
                  type="text"
                  value={exportForm.campaignName}
                  onChange={(e) => setExportForm({...exportForm, campaignName: e.target.value})}
                  placeholder="e.g., Summer 2024 Launch"
                  className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-novaPurple focus:border-transparent"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Agency Name
                </label>
                <input
                  type="text"
                  value={exportForm.agencyName}
                  onChange={(e) => setExportForm({...exportForm, agencyName: e.target.value})}
                  placeholder="Your agency name"
                  className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-novaPurple focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Notes (Optional)
                </label>
                <textarea
                  value={exportForm.notes}
                  onChange={(e) => setExportForm({...exportForm, notes: e.target.value})}
                  placeholder="Add any campaign notes or special requirements..."
                  rows={3}
                  className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-novaPurple focus:border-transparent resize-none"
                />
              </div>
            </div>

            <div className="flex gap-3 mt-6">
              <button
                onClick={() => setShowExportModal(false)}
                className="flex-1 px-4 py-3 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition-colors"
                disabled={exporting}
              >
                Cancel
              </button>
              <button
                onClick={handleExportPDF}
                disabled={exporting || !exportForm.brandName || !exportForm.campaignName}
                className="flex-1 px-4 py-3 bg-gradient-to-r from-novaPink to-novaPurple text-white rounded-lg hover:shadow-glow transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {exporting ? "Generating..." : "📄 Generate PDF"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}