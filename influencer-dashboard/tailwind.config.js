/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        novaPink: "#ff5fa2",
        novaPurple: "#a855f7",
        novaBlue: "#38bdf8",
        novaDark: "#0f172a",
        novaSoft: "#f7f7fb",
      },
      boxShadow: {
        card: "0 10px 30px rgba(0,0,0,0.08)",
        glow: "0 0 25px rgba(168,85,247,0.35)",
      },
      borderRadius: {
        xl: "1rem",
        "2xl": "1.5rem",
      },
    },
  },
  plugins: [],
};

