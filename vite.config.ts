import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
// @ts-expect-error process is provided by Node during Vite configuration.
import process from "node:process";

// Never copy an arbitrary environment value into the listener or HMR.
const requestedHost = process.env.TAURI_DEV_HOST;
const host = requestedHost === "127.0.0.1" || requestedHost === "localhost"
  ? requestedHost : false;

export default defineConfig(() => ({
  plugins: [
    react(),
    {
      name: "fabulaxiom-local-dev-host",
      apply: "serve",
      configResolved(config) {
        // Check the final bind as well: --host can override the file.
        const bind = config.server.host;
        if ((requestedHost && !host) ||
            (bind !== false && bind !== "127.0.0.1" && bind !== "localhost")) {
          throw new Error("M32_VITE_NONLOCAL_HOST_REFUSED");
        }
      },
    } satisfies Plugin,
  ],
  clearScreen: false,
  server: {
    port: 1420,
    strictPort: true,
    host,
    hmr: host
      ? {
          protocol: "ws",
          host,
          port: 1421,
        }
      : undefined,
    watch: {
      ignored: ["**/src-tauri/**"],
    },
  },
}));
