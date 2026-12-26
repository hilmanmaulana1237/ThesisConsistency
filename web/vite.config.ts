import { loadEnv, type Plugin } from "vite";
import { defineConfig } from "@lovable.dev/vite-tanstack-config";

function loadServerSecretsInDev(): Plugin {
  return {
    name: "thesis-consistency:server-dev-env",
    apply: "serve",
    configResolved(config) {
      const loaded = loadEnv(config.mode, process.cwd(), "");
      for (const key of ["THESIS_CONSISTENCY_API_BASE_URL", "ALLOWED_ORIGIN"]) {
        if (!process.env[key] && loaded[key]) {
          process.env[key] = loaded[key];
        }
      }
    },
  };
}

export default defineConfig({
  plugins: [loadServerSecretsInDev()],
  nitro: {
    preset: process.env["NITRO_PRESET"] || (process.env["VERCEL"] ? "vercel" : "node-server"),
  },
  tanstackStart: {
    server: { entry: "server" },
  },
});
