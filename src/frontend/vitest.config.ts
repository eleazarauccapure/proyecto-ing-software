import path from "node:path";
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

const projectRoot = path.resolve(__dirname, "../..");
const nm = path.resolve(__dirname, "node_modules");

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@testing-library/jest-dom/vitest": path.resolve(
        nm,
        "@testing-library/jest-dom/vitest.js"
      ),
      "@testing-library/react": path.resolve(nm, "@testing-library/react"),
      "react-router-dom": path.resolve(nm, "react-router-dom"),
      "react-dom": path.resolve(nm, "react-dom"),
      react: path.resolve(nm, "react"),
      vitest: path.resolve(nm, "vitest")
    }
  },
  server: {
    fs: {
      allow: [projectRoot]
    }
  },
  test: {
    environment: "jsdom",
    globals: true,
    root: projectRoot,
    setupFiles: [path.resolve(projectRoot, "tests/frontend/setup.ts")],
    include: ["tests/frontend/**/*.test.{ts,tsx}"]
  }
});
