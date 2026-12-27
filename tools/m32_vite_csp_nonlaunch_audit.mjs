/**
 * M3.2 fail-closed preflight evidence: Vite 8 config RESOLUTION only.
 * CI child processes evaluate trusted vite.config.ts; no createServer,
 * no listen(), no Vite/ Tauri executable, no WebView2 or SQLite.
 * This is NOT a Windows runtime exposure scan or launch authorization.
 */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { spawnSync } from "node:child_process";
import process from "node:process";

const root = resolve(import.meta.dirname, "..");
const mode = process.argv[2];

function file(path) { return readFileSync(resolve(root, path), "utf8"); }
function json(path) { return JSON.parse(file(path)); }

function assessHost(host, port, strictPort, hmr) {
  const violations = [];
  if (host !== "127.0.0.1") violations.push("M32_EXACT_IPV4_BIND_NOT_PROVEN");
  if (port !== 1420 || strictPort !== true) violations.push("M32_PORT_DRIFT");
  if (hmr && (hmr.host !== "127.0.0.1" || hmr.port !== 1421 || hmr.protocol !== "ws")) {
    violations.push("M32_HMR_HOST_OR_PORT_DRIFT");
  }
  return violations;
}

function assessDocumentIsolation(tauri, overlay, normalHTML, labHTML) {
  const issues = [];
  const security = { ...tauri.app.security, ...overlay.app.security };
  if (security.csp == null && security.devCsp == null) {
    issues.push("M32_CSP_UNCONFIGURED");
  }
  // Both entry files still exist under the same root. A route veto is not isolation.
  if (normalHTML.includes('/src/main.tsx') && labHTML.includes('/src/m32BrowserLab.tsx')) {
    issues.push("M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT");
  }
  if (overlay.build.devUrl !== "http://127.0.0.1:1420/m32-browser-lab.html") {
    issues.push("M32_TAURI_URL_DRIFT");
  }
  if (JSON.stringify(overlay.app.security.capabilities) !== JSON.stringify(["default"])) {
    issues.push("M32_CAPABILITY_DRIFT");
  }
  return issues;
}

// Exercise the actual resolved dev hook with a recording middleware stack.
// No Vite server, listener or application. This does not prove root isolation.
function checkLabGuard(config) {
  const guards = config.plugins.filter(p => p.name === "fabulaxiom-block-lab-entry");
  assert.equal(guards.length, 1);
  const [guard] = guards;
  assert.equal(guard.enforce, "pre");
  const handlers = [];
  guard.configureServer({ middlewares: { use(fn) { handlers.push(fn); } } });
  assert.equal(handlers.length, 1);
  function exercise(url) {
    const calls = [];
    handlers[0]({ url }, {
      writeHead(status, headers) { calls.push({ status, headers }); },
      end(...args) { assert.equal(args.length, 0); calls.push("end"); },
    }, () => calls.push("next"));
    return calls;
  }
  for (const url of ["/", "/index.html", "/src/main.tsx?ref=m32-browser-lab.html"]) {
    assert.deepEqual(exercise(url), ["next"]);
  }
  for (const url of ["/m32-browser-lab.html", "/m32-browser-lab?import",
    "/src/m32BrowserLab.tsx?raw", "/src/m32BrowserLab.css",
    "/@fs/C:/stage/M32-BROWSER-LAB.HTML", "/src%2Fm32BrowserLab%2Etsx"]) {
    assert.deepEqual(exercise(url), [{
      status: 404,
      headers: {
        "Cache-Control": "no-store",
        "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'; base-uri 'none'",
        "X-Content-Type-Options": "nosniff",
      },
    }, "end"]);
  }
}

async function probe() {
  // Vite resolveConfig runs config evaluation, NOT createServer/listen.
  const { resolveConfig } = await import("vite");
  let config;
  try {
    config = await resolveConfig({
      configFile: resolve(root, "vite.config.ts"),
      envFile: false,
      logLevel: "silent",
    }, "serve", "development");
  } catch (error) {
    // Only the explicit host veto counts. A broken config or dependency fails CI.
    if (process.env.TAURI_DEV_HOST !== "0.0.0.0" ||
        !(error instanceof Error) || error.message !== "M32_VITE_NONLOCAL_HOST_REFUSED") {
      throw error;
    }
    process.stdout.write("M32_VITE_CONFIG_RESOLVED_JSON=" +
      JSON.stringify({ refused: error.message }) + "\n");
    return;
  }
  checkLabGuard(config);
  // A CLI override can change the final bind after the environment check.
  const binds = config.plugins.filter(p => p.name === "fabulaxiom-local-dev-host");
  assert.equal(binds.length, 1);
  assert.throws(() => binds[0].configResolved({ server: { host: true } }),
    { message: "M32_VITE_NONLOCAL_HOST_REFUSED" });
  // Vite can expose the resolved socket options through ws or hmr.
  // An implicit same-server socket has no separate host or port.
  const ws = config.server.ws || {};
  const legacy = config.server.hmr || {};
  const socket = {
    host: ws.host ?? legacy.host,
    port: ws.port ?? legacy.port,
    protocol: ws.protocol ?? legacy.protocol,
  };
  const data = {
    host: config.server.host,
    port: config.server.port,
    strictPort: config.server.strictPort,
    hmr: Object.values(socket).some(value => value !== undefined) ? socket : null,
    open: config.server.open,
  };
  process.stdout.write("M32_VITE_CONFIG_RESOLVED_JSON=" + JSON.stringify(data) + "\n");
}

function runProbe(host) {
  const env = { ...process.env };
  if (host === null) delete env.TAURI_DEV_HOST;
  else env.TAURI_DEV_HOST = host;
  const child = spawnSync(process.execPath, [resolve(root, "tools/m32_vite_csp_nonlaunch_audit.mjs"), "--probe"], {
    cwd: root, env, encoding: "utf8", shell: false, windowsHide: true, timeout: 45000,
  });
  assert.equal(child.status, 0, "nonlaunch Vite config resolve failed");
  const line = child.stdout.split(/\r?\n/).find(x => x.startsWith("M32_VITE_CONFIG_RESOLVED_JSON="));
  assert.ok(line, "missing Vite resolved config output");
  return JSON.parse(line.slice("M32_VITE_CONFIG_RESOLVED_JSON=".length));
}

function parent() {
  assert.equal(process.env.CI?.toLowerCase(), "true", "STOP: only disposable CI runner permitted");
  assert.equal(process.env.RUNNER_OS, "Windows", "STOP: Windows runner required");
  // Pure negative-control cases test the policy itself, independent of Vite.
  assert.deepEqual(assessHost("127.0.0.1", 1420, true, null), []);
  for (const host of [false, "localhost", "0.0.0.0", "::", "192.0.2.10", true]) {
    assert.ok(assessHost(host, 1420, true, null).includes("M32_EXACT_IPV4_BIND_NOT_PROVEN"));
  }
  assert.ok(assessHost("127.0.0.1", 1421, true, null).includes("M32_PORT_DRIFT"));
  assert.ok(assessHost("127.0.0.1", 1420, false, null).includes("M32_PORT_DRIFT"));
  assert.ok(assessHost("127.0.0.1", 1420, true, {
    host: "0.0.0.0", port: 1421, protocol: "ws",
  }).includes("M32_HMR_HOST_OR_PORT_DRIFT"));

  // Each probe starts a new Node process so TAURI_DEV_HOST cannot be cached
  // when vite.config.ts is evaluated. None starts a dev server or socket.
  const noEnv = runProbe(null);
  const loopback = runProbe("127.0.0.1");
  const alias = runProbe("localhost");
  const wildcard = runProbe("0.0.0.0");
  assert.equal(noEnv.hmr, null, "default must not request a separate HMR listener");
  assert.deepEqual(wildcard, { refused: "M32_VITE_NONLOCAL_HOST_REFUSED" });
  for (const config of [noEnv, loopback, alias]) {
    assert.deepEqual(assessHost(config.host, config.port, config.strictPort, config.hmr), []);
  }
  for (const config of [loopback, alias]) {
    assert.deepEqual(config.hmr, { host: "127.0.0.1", port: 1421, protocol: "ws" });
  }

  const base = json("src-tauri/tauri.conf.json");
  const overlay = json("src-tauri/tauri.m32-synthetic-preview.conf.json");
  assert.equal(base.build.devUrl, "http://localhost:1420");
  assert.notEqual(new URL(base.build.devUrl).origin, new URL(overlay.build.devUrl).origin);
  const findings = assessDocumentIsolation(base, overlay, file("index.html"), file("m32-browser-lab.html"));
  assert.ok(findings.includes("M32_CSP_UNCONFIGURED"), "unexpected CSP policy changed; requalify");
  assert.ok(findings.includes("M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT"),
    "normal page cohosting model changed: requalify");
  assert.ok(!findings.includes("M32_TAURI_URL_DRIFT"));
  assert.ok(!findings.includes("M32_CAPABILITY_DRIFT"));

  // A passing AUDIT intentionally leaves the launch gate STOP.
  process.stdout.write("M32_VITE_CONFIG_RESOLUTION_SOURCE_ONLY_PASS: 4 independent Vite config evaluations\n");
  process.stdout.write("M32_091_VITE_EXACT_IPV4_CONFIG_ONLY_PASS\n");
  process.stdout.write("M32_091_VITE_WILDCARD_REFUSED_SOURCE_ONLY_PASS\n");
  process.stdout.write("M32_091_NORMAL_VITE_LAB_ENTRY_REFUSED_HOOK_ONLY_PASS\n");
  process.stdout.write("M32_SECURITY_PREFLIGHT_STOP: M32_CSP_UNCONFIGURED; M32_NORMAL_APP_COHOSTED_IN_VITE_ROOT\n");
  process.stdout.write("TAURI_RUNTIME_NOT_TESTED; OPERATOR_ACCEPTANCE_NOT_PERFORMED; REAL_G3_STOP_UNAVAILABLE\n");
}

if (mode === "--probe") {
  await probe();
} else if (mode === "--audit") {
  parent();
} else {
  throw Error("STOP: explicit --audit / internal --probe required");
}
