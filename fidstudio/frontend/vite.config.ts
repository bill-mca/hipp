import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// Backend (FastAPI) runs on :8000; proxy /api so the app is a single `npm run dev`.
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: process.env.FIDSTUDIO_API ?? "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
});
