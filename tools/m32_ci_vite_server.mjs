// Direct child of the Windows CI fictional browser driver only.
import assert from "node:assert/strict";
import path from "node:path";
import { realpathSync } from "node:fs";
import { createServer } from "vite";

const nonce = process.env.M32_CI_VITE_NONCE;
const host = "127.0.0.1";
const port = 14279;
const notify = (type, totals) => new Promise((resolve, reject) => {
  const message = { type, pid: process.pid, nonce, host, port };
  if (totals) message.totals = totals;
  process.send(message,
    error => error ? reject(error) : resolve());
});

// Observe the server before listen. Never retain a request, URL or socket.
// The HTTP server can emit close before the last socket's close callback.
function observeResources(http) {
  const totals = { sockets: 0, closedSockets: 0, responses: 0,
    closedResponses: 0, finished: 0, interrupted: 0 };
  const drained = Promise.withResolvers();
  let stopped = false;
  function check() {
    if (stopped && totals.sockets === totals.closedSockets &&
        totals.responses === totals.closedResponses) drained.resolve();
  }
  http.prependListener("connection", socket => {
    totals.sockets++;
    socket.once("close", () => { totals.closedSockets++; check(); });
  });
  http.prependListener("request", (_request, response) => {
    totals.responses++;
    let finished = false;
    response.once("finish", () => { finished = true; totals.finished++; });
    response.once("close", () => {
      if (!finished) totals.interrupted++;
      totals.closedResponses++;
      check();
    });
  });
  return async () => {
    stopped = true;
    check();
    // The parent applies its existing five-second limit to the entire stop.
    await drained.promise;
    return totals;
  };
}

let server;
let finished = false;
let parentGone = false;
process.once("disconnect", () => {
  parentGone = true;
  if (!finished) {
    process.exitCode = 1;
    // Lost parent: cleanup only. Never report an orderly shutdown.
    if (server) void server.close().catch(() => { process.exitCode = 1; });
  }
});

try {
  assert.ok(process.platform === "win32" && process.env.CI === "true" &&
    process.env.RUNNER_OS === "Windows" && process.connected &&
    typeof nonce === "string" && /^[a-f0-9]{32}$/.test(nonce));
  server = await createServer({
    configFile: path.resolve(import.meta.dirname, "../vite.m32-ci-isolated.config.mts"),
    server: { host, port, strictPort: true },
  });
  assert.ok(!parentGone && server.httpServer);
  assert.equal(realpathSync(server.config.root), realpathSync(process.env.M32_CI_FIXTURE_STAGE));
  assert.ok(server.config.server.host === host && server.config.server.port === port &&
    server.config.server.strictPort && server.config.server.hmr === false);
  const http = server.httpServer;
  const finalTotals = observeResources(http);
  let requested = false;
  let closedAfterRequest = false;
  http.once("close", () => { closedAfterRequest = requested; });
  await server.listen();
  const address = http.address();
  assert.ok(http.listening && address?.address === host && address.port === port);
  const drain = new Promise(resolve => {
    process.once("message", resolve);
    process.once("disconnect", () => resolve(null));
  });
  await notify("M32_CI_VITE_LISTENING");
  const message = await drain;
  assert.deepEqual(message, { type: "M32_CI_VITE_DRAIN", nonce });
  assert.ok(!parentGone && server.httpServer === http && http.listening);
  requested = true;
  // Vite 8.1.7 uses allSettled. Observe the same HTTP server separately.
  await server.close();
  assert.ok(closedAfterRequest && !http.listening && !parentGone);
  await notify("M32_CI_VITE_HTTP_CLOSED", await finalTotals());
  finished = true;
} catch {
  process.exitCode = 1;
  if (server) await server.close().catch(() => {});
} finally {
  if (process.connected) process.disconnect();
}
