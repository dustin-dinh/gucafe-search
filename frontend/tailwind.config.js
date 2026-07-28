/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        coffee: {
          50: "#faf7f2",
          100: "#f2eadf",
          500: "#98633f",
          700: "#68412c",
          900: "#35251d"
        },
        cream: "#fffaf2",
        sage: "#607b64"
      },
      boxShadow: {
        card: "0 14px 40px -24px rgba(53, 37, 29, .45)"
      }
    }
  },
  plugins: []
};
