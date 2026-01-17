// components/CompareBar.jsx
export default function CompareBar({ selected, onCompare }) {
  if (selected.length < 2) return null;

  return (
    <div className="fixed bottom-4 left-1/2 -translate-x-1/2 bg-black text-white px-6 py-3 rounded flex gap-4 items-center">
      <span>{selected.length} selected</span>
      <button
        onClick={onCompare}
        className="bg-white text-black px-4 py-1 rounded"
      >
        Compare
      </button>
    </div>
  );
}
