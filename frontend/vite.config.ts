import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
const publicDemo = process.env.VITE_PUBLIC_DEMO === "true";
export default defineConfig({
  base:
    process.env.GITHUB_PAGES === "true"
      ? "/caremetrics-healthcare-intelligence/"
      : "/",
  plugins: [
    react(),
    tailwindcss(),
    {
      name: "static-demo-policy",
      apply: "build",
      transformIndexHtml(html) {
        if (!publicDemo) return html;
        const policy =
          "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; media-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'";
        return html.replace(
          "<head>",
          `<head><meta http-equiv="Content-Security-Policy" content="${policy}">`,
        );
      },
    },
  ],
  server: {
    host: "127.0.0.1",
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/docs": "http://127.0.0.1:8000",
      "/openapi.json": "http://127.0.0.1:8000",
    },
  },
});
