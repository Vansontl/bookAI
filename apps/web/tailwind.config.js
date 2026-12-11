/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          primary: "var(--brand-primary, #0B4F8A)",
          secondary: "var(--brand-secondary, #1E3A5F)",
          accent: "var(--brand-accent, #0EA5E9)",
        },
      },
      fontFamily: {
        sans: ["Inter", "Segoe UI", "Roboto", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
