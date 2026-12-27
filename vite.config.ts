import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
// @ts-expect-error process is provided by Node during Vite configuration.
import process from "node:process";

// Never copy an arbitrary environment value into the listener or HMR.
const requestedHost = process.env.TAURI_DEV_HOST;
// Keep the normal browser origin unchanged. Only the listener is numeric.
const host = "127.0.0.1";
const allowedHost = !requestedHost || requestedHost === host || requestedHost === "localhost";

export default defineConfig(() => ({
  plugins: [
    react(),
    {
      // The lab belongs to the isolated CI stage. Never serve its entry or
      // bootstrap through the normal development server, even via /@fs/.
      name: "fabulaxiom-block-lab-entry",
      apply: "serve",
      enforce: "pre",
      configureServer(server) {
        server.middlewares.use((req, res, next) => {
          let path: string;
          try {
            const { url } = req as { url?: string };
            path = decodeURIComponent((url ?? "").split(/[?#]/, 1)[0])
              .replace(/\\/g, "/");
          } catch {
            res.writeHead(400, { "Cache-Control": "no-store" });
            res.end();
            return;
          }
          if (!/(?:^|\/)(?:m32-browser-lab|m32browserlab)(?:[. /:;?#]|$)/i.test(path)) {
            next();
            return;
          }
          res.writeHead(404, {
            "Cache-Control": "no-store",
            "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'; base-uri 'none'",
            "X-Content-Type-Options": "nosniff",
          });
          res.end();
        });
      },
    } satisfies Plugin,
    {
      name: "fabulaxiom-local-dev-host",
      apply: "serve",
      configResolved(config) {
        // Check the final bind as well: --host can override the file.
        const bind = config.server.host;
        if (!allowedHost || bind !== host) {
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
    hmr: requestedHost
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
