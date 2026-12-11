import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
      "/storage": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes("preload-helper") || id.includes("commonjsHelpers")) {
            return "vendor_react";
          }
          if (!id.includes("node_modules")) return undefined;
          if (
            id.includes("/react/") ||
            id.includes("\\react\\") ||
            id.includes("/react-dom/") ||
            id.includes("\\react-dom\\") ||
            id.includes("/react-router") ||
            id.includes("\\react-router") ||
            id.includes("/scheduler/") ||
            id.includes("\\scheduler\\") ||
            id.includes("/use-sync-external-store/") ||
            id.includes("\\use-sync-external-store\\") ||
            id.includes("@babel/runtime")
          ) {
            return "vendor_react";
          }
          if (id.includes("@react-three")) {
            return "vendor_r3f";
          }
          if (id.includes("node_modules/three/") || id.includes("node_modules\\three\\")) {
            return "vendor_three_core";
          }
          if (id.includes("pdfjs-dist") || id.includes("page-flip")) {
            return "vendor_pdf";
          }
          if (id.includes("echarts") || id.includes("zrender")) {
            return "vendor_charts";
          }
          return undefined;
        },
      },
    },
  },
});
