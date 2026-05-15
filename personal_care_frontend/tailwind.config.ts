import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  // All theme customization is now in globals.css via @theme {} (Tailwind v4 style)
  theme: { extend: {} },
  plugins: [],
};

export default config;
