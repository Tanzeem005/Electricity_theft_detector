import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: "#f0f9ff",
          500: "#0ea5e9",
          900: "#0c4a6e",
        },
        danger: {
          50: "#fef2f2",
          500: "#ef4444",
          900: "#7f1d1d",
        },
        warning: {
          50: "#fffbeb",
          500: "#f59e0b",
          900: "#78350f",
        },
        success: {
          50: "#f0fdf4",
          500: "#22c55e",
          900: "#15803d",
        },
      },
    },
  },
  plugins: [],
};

export default config;
