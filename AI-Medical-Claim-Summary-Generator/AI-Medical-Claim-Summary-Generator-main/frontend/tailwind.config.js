/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        jade: {
          DEFAULT: "#127C71",
          light: "#159488",
          dark: "#0C5A52",
          tint: "#E4F3F1",
        },
        ink: {
          DEFAULT: "#1F2937",
          soft: "#4B5563",
          faint: "#9CA3AF",
        },
        paper: "#FAFAF7",
        amber: {
          DEFAULT: "#D97706",
          tint: "#FEF3E2",
        },
        rose: {
          DEFAULT: "#DC2626",
          tint: "#FDEAEA",
        },
        line: "#E5E7EB",
      },
      fontFamily: {
        display: ["Lexend", "system-ui", "sans-serif"],
        sans: ["Lexend", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(31, 41, 55, 0.05), 0 1px 10px rgba(31, 41, 55, 0.04)",
      },
      borderRadius: {
        sm: "8px",
        DEFAULT: "12px",
        lg: "16px",
      },
    },
  },
  plugins: [],
};
