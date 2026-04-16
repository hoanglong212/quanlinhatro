/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#102a43",
        mist: "#f6f8fb",
        coral: "#ef8354",
        teal: "#0f766e",
        sand: "#fff7ed",
      },
      fontFamily: {
        sans: ['"Space Grotesk"', '"Segoe UI"', "sans-serif"],
        display: ['"IBM Plex Serif"', "serif"],
      },
      boxShadow: {
        glow: "0 24px 80px rgba(16, 42, 67, 0.18)",
      },
    },
  },
  plugins: [],
};

