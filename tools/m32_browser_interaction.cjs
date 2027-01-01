"use strict";

/* Isolated REAL Chromium interaction suite for invented Fabulaxiom M3.2 data.
 * Windows CI only. The launched Vite page is NOT production App.tsx.
 * Playwright is installed into RUNNER_TEMP, never into this repository.
 * No original database access, IPC, network destination outside loopback.
 */
const assert = require("node:assert/strict");
const path = require("node:path");
const { createHash, randomBytes } = require("node:crypto");
const { createOwnedReadyGate } = require("./m32_ci_owned_child_ready.cjs");
const { spawn, spawnSync } = require("node:child_process");
const { setTimeout: sleep } = require("node:timers/promises");
const { stageFictionOnly } = require("./m32_ci_fixture_stage.cjs");

const root = path.resolve(__dirname, "..");
const playwrightPath = process.env.FABULAXIOM_M32_PLAYWRIGHT_MODULE;
if (!playwrightPath || !path.isAbsolute(playwrightPath)) {
  throw new Error("Expected explicit ephemeral absolute Playwright module directory");
}
const { chromium } = require(playwrightPath);
const stage = stageFictionOnly();
const staticMode = process.env.M32_CI_PRECOMPILED === "1";
const port = "14279";
const url = "http://127.0.0.1:" + port + "/m32-browser-lab.html";
const cases = [];
// Retain bounded diagnostics only. A page error or a URL can contain a draft.
let failures = 0;
let outsideRequests = 0;
let blockedSockets = 0;
let phase = "startup";
const env = { ...process.env, M32_CI_FIXTURE_STAGE: stage };
const staticNonce = staticMode ? randomBytes(16).toString("hex") : null;
const viteNonce = staticMode ? null : randomBytes(16).toString("hex");
if (staticMode) env.M32_CI_READY_NONCE = staticNonce;
else env.M32_CI_VITE_NONCE = viteNonce;
if (staticMode) {
  const build = spawnSync(process.execPath, [
    path.join(root, "node_modules", "vite", "bin", "vite.js"),
    "build", "--config", path.join(root, "vite.m32-ci-isolated.config.mts"),
  ], { cwd: root, env, shell: false, encoding: "utf8",
    windowsHide: true, timeout: 120000, maxBuffer: 10 * 1024 * 1024 });
  assert.equal(build.status, 0, "STOP: fictional-only Vite build failed");
  console.log("M32_CI_PRECOMPILED_FICTION_ONLY_BUILD_PASS");
}
const server = spawn(
  process.execPath,
  staticMode
    ? [path.join(root, "tools", "m32_ci_precompiled_server.cjs")]
    : [path.join(root, "tools", "m32_ci_vite_server.mjs")],
  { cwd: root, stdio: ["ignore", "pipe", "pipe", "ipc"],
    shell: false, windowsHide: true, env },
);
server.on("error", () => { failures++; });
// Consume the private pipe without logging raw Vite or child output.
server.stderr.resume();
const serverClosed = new Promise(resolve =>
  server.once("close", (code, signal) => resolve({ code, signal })));
// Vite must acknowledge both boundaries on this child's private channel.
// A late, duplicate or out-of-order message vetoes the entire run.
let viteState = "starting";
let viteTotals;
if (!staticMode) server.on("message", message => {
  const type = viteState === "starting" ? "M32_CI_VITE_LISTENING"
    : viteState === "stopping" ? "M32_CI_VITE_HTTP_CLOSED" : null;
  try {
    assert.ok(type && Number.isSafeInteger(server.pid) && server.pid > 0);
    const expected = { type, pid: server.pid, nonce: viteNonce,
      host: "127.0.0.1", port: 14279 };
    if (viteState === "stopping") {
      const { sockets, closedSockets, responses, closedResponses, finished, interrupted } =
        message.totals;
      const counts = { sockets, closedSockets, responses, closedResponses, finished, interrupted };
      assert.ok(Object.values(counts).every(n => Number.isSafeInteger(n) && n >= 0));
      assert.ok(sockets > 0 && closedSockets === sockets && responses > 0 &&
        closedResponses === responses && finished > 0 && finished + interrupted === responses);
      expected.totals = counts;
    }
    assert.deepEqual(message, expected);
    if (viteState === "stopping") viteTotals = expected.totals;
    viteState = viteState === "starting" ? "listening" : "closed";
  } catch {
    viteState = "invalid";
    failures++;
  }
});
async function stopFixtureServer() {
  let timeout;
  try {
    if (staticMode) {
      // Keep reading the private channel until the child closes its end.
      // Parent-side disconnect can leave ChildProcess 'close' pending after exit.
      assert.ok(server.connected && server.exitCode === null && server.signalCode === null,
        "STOP: static child already disconnected");
      server.send({ type: "M32_CI_STATIC_DRAIN", nonce: staticNonce });
    } else {
      assert.ok(viteState === "listening" && server.connected &&
        server.exitCode === null && server.signalCode === null,
        "STOP: Vite child exited before drain");
      viteState = "stopping";
      server.send({ type: "M32_CI_VITE_DRAIN", nonce: viteNonce });
    }
    const result = await Promise.race([
      serverClosed,
      new Promise((_, reject) => {
        timeout = setTimeout(() => {
          if (staticMode) {
            console.error("M32_091_STATIC_CLOSE_TIMEOUT",
              "drained=" + staticDrained, "exited=" + (server.exitCode !== null),
              "connected=" + server.connected);
          }
          reject(new Error("STOP: fixture child close unconfirmed"));
        }, 5000);
      }),
    ]);
    if (staticMode) {
      assert.ok(result.code === 0 && result.signal === null && staticDrained && !server.connected,
        "STOP: missing clean static HTTP shutdown");
      assert.ok(staticBalanced, "STOP: static socket or response closure unconfirmed");
      console.log("M32_091_STATIC_SOCKETS_AND_RESPONSES_BALANCED_PASS");
      console.log("M32_091_STATIC_HTTP_DRAIN_AND_EXIT_PASS");
    } else {
      assert.ok(result.code === 0 && result.signal === null && viteState === "closed" &&
        !server.connected && !failures, "STOP: Vite HTTP closure or child exit unconfirmed");
      console.log("M32_091_VITE_HTTP_CLOSE_AND_EXIT_PASS");
    }
  } finally {
    clearTimeout(timeout);
    // Last-resort cleanup of this child only. A timeout still fails the run.
    if (server.exitCode === null && server.signalCode === null) server.kill();
  }
}
const ownedReady = staticMode ? createOwnedReadyGate(server.pid, staticNonce) : null;
if (staticMode) server.on("message", msg => ownedReady.observe(msg));
// The fixture-only child logs its RAM pinning marker. Pipe it through the
// Chromium CI driver so acceptance never relies on hidden subprocess output.
let staticPinMarkerSeen = false;
let staticDrained = false;
let staticBalanced = false;
let staticPinOutput = "";
server.stdout.on("data", chunk => {
  if (!staticMode) return;
  staticPinOutput += chunk.toString("utf8");
  if (staticPinOutput.includes("M32_CI_STATIC_BYTES_PINNED_PASS")) {
    staticPinMarkerSeen = true;
  }
  if (staticPinOutput.includes("M32_091_STATIC_HTTP_DRAINED")) staticDrained = true;
  if (staticPinOutput.includes("M32_091_STATIC_SOCKETS_AND_RESPONSES_BALANCED")) staticBalanced = true;
  if (staticPinOutput.length > 16000) staticPinOutput = staticPinOutput.slice(-8000);
});

async function awaitLocalServer() {
  for (let n = 0; n < 70; n += 1) {
    if (server.exitCode !== null || server.signalCode !== null || failures) {
      throw new Error("STOP: own fixture child exited or failed before browser test");
    }
    if (staticMode) {
      const witness = ownedReady.status();
      if (witness.error) throw new Error("STOP: child IPC witness invalid: " + witness.error);
      if (!witness.ready) { await sleep(350); continue; }
    } else if (viteState !== "listening") {
      await sleep(350);
      continue;
    }
    try {
      const response = await fetch(url, { redirect: "error", signal: AbortSignal.timeout(900) });
      await response.body?.cancel();
      if (response.ok) {
        if (!server.connected || server.exitCode !== null || server.signalCode !== null ||
            !(staticMode ? ownedReady.status().ready : viteState === "listening")) {
          throw Error("STOP: own server no longer owns a live IPC witness");
        }
        return;
      }
    } catch {
      // A short, bounded loopback-only probe during Vite startup.
    }
    await sleep(350);
  }
  throw new Error("Synthetic Vite server did not start on loopback");
}

async function assertNormalAppNotServed() {
  const normal = [
    "/", "/index.html", "/src/main.tsx", "/src/App.tsx",
    "/@fs/" + path.join(root, "index.html").replaceAll("\\", "/"),
    "/@fs/" + path.join(root, "src", "App.tsx").replaceAll("\\", "/"),
  ];
  for (const suffix of normal) {
    const response = await fetch("http://127.0.0.1:" + port + suffix, {
      redirect: "manual", signal: AbortSignal.timeout(5000),
    });
    await response.body?.cancel();
    assert.notEqual(response.status, 200,
      "STOP: normal App content reachable through isolated Vite root at " + suffix);
  }
  if (staticMode) {
    for (const headers of [
      { Host: "evil.invalid:14279" },
      { Origin: "https://evil.invalid" },
      { "X-Forwarded-Host": "evil.invalid" },
      { "Sec-Fetch-Site": "cross-site" },
    ]) {
      // Use raw Node HTTP to send exact adversarial Host/Origin bytes.
      // fetch() may normalize or silently replace restricted Host headers.
      const forbidden = await new Promise((resolve, reject) => {
        const http = require("node:http");
        const request = http.request(url, { method: "GET", headers, timeout: 5000 }, response => {
          response.resume();
          response.on("end", () => resolve(response.statusCode));
        });
        request.on("error", reject);
        request.on("timeout", () => request.destroy(new Error("HTTP veto timeout")));
        request.end();
      });
      assert.equal(forbidden, 403,
        "STOP: static server accepted hostile HTTP authority: " + JSON.stringify(headers));
    }
    console.log("M32_CI_HTTP_AUTHORITY_DENIAL_PASS: 4 real loopback HTTP vetoes");
    // Raw TCP is essential: node:http clients may normalize security headers.
    // Node's parser may reject a malformed duplicate first (400); the fixture
    // policy must reject any duplicate that reaches request handling (403).
    const net = require("node:net");
    async function rawStatus(lines) {
      return await new Promise((resolve, reject) => {
        let settled = false;
        const socket = net.createConnection({ host: "127.0.0.1", port: 14279 });
        const done = (error, status) => {
          if (settled) return;
          settled = true;
          socket.destroy();
          if (error) reject(error); else resolve(status);
        };
        let buffer = "";
        socket.setTimeout(5000, () => done(new Error("raw HTTP veto timeout")));
        socket.on("connect", () => socket.write(
          "GET /m32-browser-lab.html HTTP/1.1\r\n" +
          lines.join("\r\n") + "\r\nConnection: close\r\n\r\n"));
        socket.on("data", bytes => {
          buffer += bytes.toString("latin1");
          if (buffer.includes("\r\n")) {
            const match = /^HTTP\/1\.[01] ([0-9]{3})/.exec(buffer);
            done(match ? null : new Error("missing HTTP status"), match && Number(match[1]));
          }
        });
        socket.on("error", error => done(error));
        socket.on("close", () => {
          if (!settled) done(new Error("server closed without status"));
        });
      });
    }
    const casesRaw = [
      ["Host: 127.0.0.1:14279", "hOsT: evil.invalid:14279"],
      ["Host: 127.0.0.1:14279", "Origin: http://127.0.0.1:14279",
        "origin: https://evil.invalid"],
      ["Host: 127.0.0.1:14279", "Sec-Fetch-Site: same-origin",
        "sec-fetch-site: cross-site"],
    ];
    for (const headers of casesRaw) {
      const status = await rawStatus(headers);
      assert.ok(status === 400 || status === 403,
        "STOP: ambiguous raw HTTP request accepted: " + status);
    }
    console.log("M32_CI_HTTP_RAW_DUPLICATE_DENIAL_PASS: 3 real loopback raw header vetoes");

  }
  const allowed = await fetch(url, { redirect: "error", signal: AbortSignal.timeout(5000) });
  assert.equal(allowed.status, 200, "STOP: fictional lab unavailable");
  const csp = allowed.headers.get("content-security-policy");
  assert.ok(csp, "STOP: fictional HTML served WITHOUT CSP");
  const expectedCsp = [
    "default-src 'none'",
    staticMode ? "script-src 'self'" : "script-src 'self' 'unsafe-inline'",
    staticMode ? "style-src 'self'" : "style-src 'self' 'unsafe-inline'",
    "connect-src 'none'", "img-src 'self' data:", "font-src 'self'",
    "object-src 'none'", "frame-src 'none'", "frame-ancestors 'none'",
    "base-uri 'none'", "form-action 'none'", "worker-src 'none'", "manifest-src 'none'",
  ].join("; ");
  assert.equal(csp, expectedCsp, "STOP: fictional CSP differs from the exact policy");
  assert.ok(!csp.includes("https:") && !csp.includes("http:") &&
    !csp.includes("wss:") && !csp.includes("0.0.0.0"),
    "STOP: non-loopback or broad origin in lab CSP");
  assert.equal(allowed.headers.get("x-content-type-options"), "nosniff");
  assert.equal(allowed.headers.get("referrer-policy"), "no-referrer");
  if (staticMode) {
    assert.ok(!csp.includes("unsafe-inline") && !csp.includes("unsafe-eval"),
      "STOP: static bundle CSP must forbid inline code and eval");
    console.log("M32_CI_PRECOMPILED_NO_INLINE_CSP_HEADER_PASS");
  } else {
    console.log("M32_CI_CSP_HEADER_SOURCE_PASS: no connect; dev inline concession");
  }
  const htmlBytes = Buffer.from(await allowed.arrayBuffer());
  const html = htmlBytes.toString("utf8");
  if (staticMode) {
    const actual = createHash("sha256").update(htmlBytes).digest("hex");
    assert.equal(allowed.headers.get("x-m32-local-sha256"), actual,
      "STOP: static HTML bytes do not match the pinned local digest");
    const jsRef = html.match(/\/assets\/[A-Za-z0-9_.-]+\.js/);
    assert.ok(jsRef, "STOP: no compiled JS source in fictional HTML");
    const jsResponse = await fetch("http://127.0.0.1:" + port + jsRef[0], {
      redirect: "error", signal: AbortSignal.timeout(5000),
    });
    assert.equal(jsResponse.status, 200, "STOP: compiled script absent");
    const scriptBody = Buffer.from(await jsResponse.arrayBuffer());
    assert.equal(jsResponse.headers.get("x-m32-local-sha256"),
      createHash("sha256").update(scriptBody).digest("hex"),
      "STOP: served JS bytes and local digest mismatch");
    console.log("M32_CI_STATIC_HTTP_DIGEST_PASS: pinned fictional HTML and JS consistent");
  }
  assert.ok(staticMode ? /\/assets\/[^"']+\.js/.test(html)
    : html.includes("m32BrowserLab.tsx"), "STOP: unexpected HTML entry");
  assert.ok(!html.includes('src/main.tsx'), "STOP: production entry leaked");
  console.log("M32_CI_VITE_NORMAL_ROUTES_DENIED_PASS: " + normal.length + " routes");
}

// Measure only the direct, IPC-confirmed server on the disposable hosted
// runner. A start stamp is compared as text, never rounded to a JS number.
// The sampler logs neither process identity nor command lines or paths.
const hostedWindows = process.platform === "win32" && process.env.GITHUB_ACTIONS === "true"
  && process.env.RUNNER_ENVIRONMENT === "github-hosted";
const sampleCases = [1, 60, 119];
const serverSamples = [];

// Observe the existing offline command cycle on the hosted Windows runner.
// These totals include the whole renderer and automation overhead. Never
// inspect DOM content, enumerate listeners, force GC or take a heap snapshot.
const rendererSamples = [];
const rendererStages = ["initial", "paged", "closed", "reset"];
async function observeP3Resources(context, page, action) {
  if (!hostedWindows) return action(async () => {});
  // Attach before the offline window. Keep the existing request, socket,
  // console and CSP checks active throughout the command cycle.
  phase = "case-84-attach";
  const session = await context.newCDPSession(page);
  try {
    phase = "case-84-enable";
    await session.send("Performance.enable");
    phase = "case-84-enter";
    await action(async stage => {
      const expected = rendererStages[rendererSamples.length];
      phase = "case-84-order";
      assert.ok(expected && stage === expected);
      // One protocol response per boundary. Only fixed labels and numeric
      // counters can reach the log, never protocol errors or page data.
      phase = "case-84-read-" + expected;
      const { metrics } = await session.send("Performance.getMetrics");
      function counter(name) {
        phase = "case-84-" + expected + "-" + name;
        const matches = metrics.filter(item => item.name === name);
        assert.equal(matches.length, 1);
        const value = matches[0].value;
        assert.ok(Number.isSafeInteger(value) && value >= 0);
        return value;
      }
      rendererSamples.push({
        stage: expected,
        usedSize: counter("JSHeapUsedSize"),
        totalSize: counter("JSHeapTotalSize"),
        documents: counter("Documents"),
        nodes: counter("Nodes"),
        jsEventListeners: counter("JSEventListeners"),
      });
      phase = "case-84-after-" + expected;
    });
  } finally {
    try {
      await session.detach();
    } catch {
      phase = "case-84-detach";
      throw new Error("STOP M32-091: Chromium session detach failed");
    }
  }
}
let serverStart;
function sampleServerChild(caseNumber) {
  if (!hostedWindows || !sampleCases.includes(caseNumber)) return;
  const pid = server.pid;
  assert.ok(Number.isSafeInteger(pid) && pid > 0 && server.connected &&
    server.exitCode === null && server.signalCode === null);
  if (staticMode) assert.deepEqual(ownedReady.status(), { ready: true, error: null });
  else assert.equal(viteState, "listening");
  const result = spawnSync("pwsh.exe", ["-NoLogo", "-NoProfile", "-NonInteractive", "-Command",
    `$ErrorActionPreference = 'Stop'
    $child = [System.Diagnostics.Process]::GetProcessById(${pid})
    try {
      if ($child.HasExited) { exit 1 }
      $stamp = $child.StartTime.ToUniversalTime().Ticks
      $child.Refresh()
      $handles = $child.HandleCount
      $privateBytes = $child.PrivateMemorySize64
      if ($child.HasExited) { exit 1 }
      [Console]::WriteLine(('{0},{1},{2}' -f $stamp,$handles,$privateBytes))
    } finally { $child.Dispose() }`],
    { windowsHide: true, shell: false, timeout: 10000, maxBuffer: 4096, encoding: "utf8" });
  assert.ok(result.status === 0 && !result.error && !result.stderr.trim(),
    "STOP M32-091: direct child metrics unavailable");
  const values = /^([1-9]\d{0,18}),([1-9]\d*),([1-9]\d*)$/.exec(result.stdout.trim());
  assert.ok(values, "STOP M32-091: malformed child metrics");
  const [, stamp, handles, bytes] = values;
  if (serverStart === undefined) serverStart = stamp;
  assert.ok(stamp === serverStart && Number.isSafeInteger(Number(handles)) &&
    Number.isSafeInteger(Number(bytes)), "STOP M32-091: inconsistent child metrics");
  serverSamples.push({ caseNumber, handles: Number(handles), privateBytes: Number(bytes) });
}

async function run() {
  let browser;
  try {
    await awaitLocalServer();
    if (staticMode) {
      assert.deepEqual(ownedReady.status(), { ready: true, error: null },
        "STOP: no confirmed direct child process listening");
      console.log("M32_CI_OWNED_STATIC_CHILD_READY_PASS: direct child IPC after listen; CI-local only");
      for (let i = 0; i < 25 && !staticPinMarkerSeen; i += 1) {
        await sleep(50);
      }
      assert.ok(staticPinMarkerSeen,
        "STOP: static server did not emit RAM pinning evidence");
      console.log("M32_CI_STATIC_BYTES_PINNED_PASS: child startup evidence observed by Chromium driver");
    }
    await assertNormalAppNotServed();
    browser = await chromium.launch({ headless: true });
    phase = "isolation";
    const context = await browser.newContext({ serviceWorkers: "block" });
    const origin = new URL(url).origin;
    // The existing CSP challenge must still be vetoed by Chromium itself.
    // Reaching either fallback below counts as failure, even if aborted.
    await context.route(target => target.origin !== origin, route => {
      outsideRequests++;
      return route.abort("blockedbyclient");
    });
    // Both fixtures disable HMR. Even a loopback socket is unexpected.
    await context.routeWebSocket(() => true, socket => {
      blockedSockets++;
      outsideRequests++;
      return socket.close();
    });
    // Keep only totals. Snapshot after navigation to exclude fixture assets
    // while still catching a same-origin request during an interaction.
    const counts = { requests: 0, sockets: 0, console: 0 };
    context.on("request", req => {
      counts.requests++;
      if (!req.url().startsWith(origin + "/")) outsideRequests++;
    });
    context.on("console", () => { counts.console++; });
    const page = await context.newPage();
    page.on("websocket", () => { counts.sockets++; });
    page.on("pageerror", () => { failures++; });
    // A CSP veto can happen before Playwright sees a request. Count these
    // events from document creation, including startup before networkidle.
    // Keep only the count in this document, never a URL or a draft.
    await page.addInitScript(() => {
      let blocked = 0;
      document.addEventListener("securitypolicyviolation", event => {
        if (event.effectiveDirective === "connect-src") blocked++;
      }, true);
      Object.defineProperty(window, "__m32BlockedConnections", { get: () => blocked });
    });
    async function blockedConnections() {
      return page.evaluate(async () => {
        await new Promise(resolve => setTimeout(resolve, 0));
        return window.__m32BlockedConnections;
      });
    }
    const first = () => page.getByRole("combobox", { name: "Premier événement" });
    const second = () => page.getByRole("combobox", { name: "Deuxième événement" });
    async function fresh() {
      await page.goto(url, { waitUntil: "networkidle" });
      if (cases.length === 0) {
        phase = "case-1-client";
        const offlineClient = await page.evaluate(() => window.__m32OfflineViteClient);
        assert.equal(offlineClient, staticMode ? undefined : true,
          "STOP: unexpected Vite client mode");
        if (!staticMode) console.log("M32_091_VITE_CLIENT_AUTOCONNECT_REMOVED_PASS");
        phase = "case-1";
      }
      assert.equal(await page.locator("#m32-browser-lab-root").count(), 1);
      assert.equal(await first().inputValue(), "");
      assert.equal(await second().inputValue(), "");
    }
    async function caseRun(name, action) {
      phase = "case-" + (cases.length + 1);
      await fresh();
      // Same network-idle boundary before each selected case acts.
      sampleServerChild(cases.length + 1);
      const before = { ...counts };
      await action();
      assert.equal(await blockedConnections(), 0, "STOP: unexpected connect-src violation");
      for (const key of Object.keys(before)) {
        if (counts[key] !== before[key]) {
          phase = "case-" + (cases.length + 1) + "-" + key;
          throw new Error("STOP: unexpected browser activity during action");
        }
      }
      if (failures || outsideRequests) throw new Error("STOP: browser or isolation failure");
      cases.push(name);
      console.log("M32_BROWSER_CASE_PASS " + name);
    }
    await caseRun("01-no-default-pair", async () => {
      assert.equal(await page.getByText("Choisissez les deux événements", { exact: false }).count(), 1);
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).count(), 0);
      assert.equal(await first().count(), 1);
      assert.equal(await second().count(), 1);
    });
    await caseRun("02-direct-human-witness", async () => {
      await first().selectOption("A");
      await second().selectOption("B");
      assert.equal(await page.getByText("Avant : précédence humaine explicite ou transitive").isVisible(), true);
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).getByText("Le messager arrive", { exact: false }).count(), 1);
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).getByText("La porte s'ouvre", { exact: false }).count(), 0);
    });
    await caseRun("03-transitive-human-witness", async () => {
      await first().selectOption("A");
      await second().selectOption("C");
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).count(), 1);
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).getByText("Le messager arrive", { exact: false }).count(), 1);
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).getByText("La porte s'ouvre", { exact: false }).count(), 1);
      assert.equal(await page.getByText("Avant : précédence humaine explicite ou transitive").isVisible(), true);
    });
    await caseRun("04-reverse-after", async () => {
      await first().selectOption("C");
      await second().selectOption("A");
      assert.equal(await page.getByText("Après : précédence humaine explicite ou transitive").isVisible(), true);
    });
    await caseRun("05-identical-source", async () => {
      await first().selectOption("B");
      await second().selectOption("B");
      assert.equal(await page.getByText("Même assertion : identité exacte", { exact: false }).count(), 1);
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).count(), 0);
    });
    await caseRun("06-incomparable-revoked-edge", async () => {
      await first().selectOption("A");
      await second().selectOption("D");
      assert.equal(await page.getByText("Ordre indéterminé", { exact: false }).count(), 1);
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).count(), 0);
    });
    await caseRun("07-change-selection-refreshes-proof", async () => {
      await first().selectOption("A");
      await second().selectOption("C");
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).getByText("La porte s'ouvre", { exact: false }).count(), 1);
      await second().selectOption("B");
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).getByText("La porte s'ouvre", { exact: false }).count(), 0);
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).getByText("Le messager arrive", { exact: false }).count(), 1);
    });
    await caseRun("08-clearing-explicit-choice", async () => {
      await first().selectOption("A");
      await second().selectOption("C");
      await second().selectOption("");
      assert.equal(await second().inputValue(), "");
      assert.equal(await page.getByText("Choisissez les deux événements", { exact: false }).count(), 1);
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).count(), 0);
    });
    await caseRun("09-retired-identities-unselectable", async () => {
      assert.equal(await first().locator('option[value="retired"]').count(), 0);
      assert.equal(await second().locator('option[value="escape-demo"]').count(), 0);
      assert.equal(await page.getByText("Révoquée (historique)", { exact: false }).count() > 0, true);
    });
    await caseRun("10-keyboard-focus-and-native-arrow", async () => {
      await first().focus();
      assert.equal(await first().evaluate(el => el === document.activeElement), true);
      // Test Tab navigation while the native select popup is CLOSED.
      // Opening/committing a Windows native-select dropdown before pressing
      // Tab may consume Tab to dismiss the popup rather than advance focus.
      await page.keyboard.press("Tab");
      assert.equal(await second().evaluate(el => el === document.activeElement), true);
      await second().press("ArrowDown");
      await second().press("Enter");
      assert.equal(await second().inputValue(), "A");
      await first().press("ArrowDown");
      await first().press("Enter");
      assert.equal(await first().inputValue(), "A");
      assert.equal(await page.getByText("Même assertion : identité exacte", { exact: false }).count(), 1);
    });
    await caseRun("11-fictional-scenario-switch-resets-state", async () => {
      await first().selectOption("A");
      await second().selectOption("C");
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      assert.equal(await first().inputValue(), "");
      assert.equal(await second().inputValue(), "");
      assert.equal(await first().locator('option[value="K"]').count(), 1);
      assert.equal(await first().locator('option[value="A"]').count(), 0);
      assert.equal(await page.getByRole("region", { name: "Justification des précédences" }).count(), 0);
    });
    await caseRun("12-return-to-original-stays-unselected", async () => {
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      await first().selectOption("K");
      await second().selectOption("L");
      await page.getByRole("button", { name: "Revenir au premier univers fictif" }).click();
      assert.equal(await first().inputValue(), "");
      assert.equal(await second().inputValue(), "");
      assert.equal(await first().locator('option[value="A"]').count(), 1);
    });
    await caseRun("13-active-cycle-refuses-all-content", async () => {
      await page.getByRole("button", { name: "Charger un cycle fictif invalide" }).click();
      assert.equal(await page.getByRole("alert", { name: "Consultation M3.2 refusée" }).count(), 1);
      assert.equal(await page.getByText("Troisième cloche").count(), 0);
      assert.equal(await page.getByRole("combobox").count(), 0);
      assert.equal(await page.getByText("Le messager arrive", { exact: false }).count(), 0);
    });
    await caseRun("14-script-like-fixture-text-escaped", async () => {
      assert.equal(await page.locator("script:has-text('not executable()')").count(), 0);
      assert.equal(await page.getByText("<script>not executable()</script>", { exact: false }).count(), 1);
    });

    async function explore() {
      await page.getByRole("button", { name: "Afficher l'explorateur fictif" }).click();
      assert.equal(await page.getByRole("region", { name: "Explorateur M3.2 fictif filtrable" }).count(), 1);
    }
    const searchField = () => page.getByRole("searchbox", { name: "Filtrer les événements" });
    const statuses = () => page.getByRole("combobox", { name: "Filtre de statut" });
    const filteredList = () => page.getByRole("list", { name: "Événements filtrés" });
    await caseRun("15-explorer-first-page-eight-visible-ids", async () => {
      await explore();
      assert.equal(await filteredList().getByRole("listitem").count(), 8);
      assert.equal(await page.getByText("25 assertions correspondantes", { exact: false }).count(), 1);
      assert.equal(await page.getByText("Page 1 sur 4", { exact: false }).count(), 1);
      assert.equal(await first().inputValue(), "");
    });
    await caseRun("16-search-id-select-second-only", async () => {
      await explore();
      await searchField().fill(" n17 ");
      assert.equal(await filteredList().getByRole("listitem").count(), 1);
      await page.getByRole("button", { name: "Choisir N17 comme deuxième événement" }).click();
      assert.equal(await second().inputValue(), "N17");
      assert.equal(await first().inputValue(), "");
      assert.equal(await page.getByRole("region", { name: "Résumé de justification de comparaison" }).count(), 0);
    });
    await caseRun("17-page-navigation-and-query-reset", async () => {
      await explore();
      await page.getByRole("button", { name: "Page suivante" }).click();
      assert.equal(await page.getByText("Page 2 sur 4", { exact: false }).count(), 1);
      await searchField().fill("N19");
      assert.equal(await page.getByText("Page 1 sur 1", { exact: false }).count(), 1);
      assert.equal(await filteredList().getByRole("listitem").count(), 1);
      assert.equal(await page.getByRole("button", { name: "Page précédente" }).isDisabled(), true);
    });
    await caseRun("18-historical-filter-retains-display-denies-selection", async () => {
      await explore();
      await statuses().selectOption("historical");
      assert.equal(await filteredList().getByRole("listitem").count(), 2);
      assert.equal(await filteredList().getByRole("button").count(), 0);
      assert.equal(await filteredList().getByText("retired", { exact: false }).count() > 0, true);
    });
    await caseRun("19-fictional-title-query-does-not-confuse-id", async () => {
      await explore();
      await searchField().fill("Troisième");
      assert.equal(await filteredList().getByRole("listitem").count(), 1);
      assert.equal(await page.getByRole("button", { name: "Choisir A comme premier événement" }).count(), 1);
      assert.equal(await page.getByRole("button", { name: "Choisir B comme premier événement" }).count(), 0);
    });
    await caseRun("20-select-across-filters-and-retain-edge-witness", async () => {
      await explore();
      await searchField().fill("Troisième");
      await page.getByRole("button", { name: "Choisir A comme premier événement" }).click();
      await searchField().fill("C");
      await page.getByRole("button", { name: "Choisir C comme deuxième événement" }).click();
      const proof = page.getByRole("region", { name: "Résumé de justification de comparaison" });
      assert.equal(await proof.getByRole("list", { name: "Chaîne de précédence sélectionnée" }).getByRole("listitem").count(), 2);
      assert.equal(await proof.getByText("Le messager arrive", { exact: false }).count(), 1);
      assert.equal(await proof.getByText("La porte s'ouvre", { exact: false }).count(), 1);
      await searchField().fill("N19");
      assert.equal(await first().inputValue(), "A");
      assert.equal(await second().inputValue(), "C");
      assert.equal(await proof.getByText("La porte s'ouvre", { exact: false }).count(), 1);
    });
    await caseRun("21-clear-selection-removes-proof-but-not-filter", async () => {
      await explore();
      await page.getByRole("button", { name: "Choisir A comme premier événement" }).click();
      await page.getByRole("button", { name: "Choisir C comme deuxième événement" }).click();
      await second().selectOption("");
      assert.equal(await page.getByRole("region", { name: "Résumé de justification de comparaison" }).count(), 0);
      assert.equal(await first().inputValue(), "A");
    });
    await caseRun("22-fictional-universe-switch-resets-all-filters-and-pair", async () => {
      await explore();
      await searchField().fill("Troisième");
      await page.getByRole("button", { name: "Choisir A comme premier événement" }).click();
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      assert.equal(await searchField().inputValue(), "");
      assert.equal(await first().inputValue(), "");
      assert.equal(await second().inputValue(), "");
      assert.equal(await filteredList().getByRole("listitem").count(), 2);
    });
    await caseRun("23-cycle-veto-before-list-or-selections", async () => {
      await explore();
      await page.getByRole("button", { name: "Charger un cycle fictif invalide" }).click();
      assert.equal(await page.getByRole("alert", { name: "Explorateur M3.2 refusé" }).count(), 1);
      assert.equal(await filteredList().count(), 0);
      assert.equal(await page.getByRole("combobox", { name: "Premier événement" }).count(), 0);
    });

    await caseRun("24-accessible-search-landmark-and-live-status", async () => {
      await explore();
      assert.equal(await page.getByRole("search", {
        name: "Recherche dans la chronologie fictive",
      }).count(), 1);
      assert.equal(await page.getByRole("status", { name: "Résultat du filtrage" }).count(), 1);
      assert.equal(await page.getByRole("status", { name: "Événements choisis" }).count(), 1);
      assert.equal(await page.getByRole("status", { name: "Événements choisis" })
        .getAttribute("aria-atomic"), "true");
    });
    await caseRun("25-pressed-state-reflects-two-explicit-choices", async () => {
      await explore();
      const a = page.getByRole("button", { name: "Choisir A comme premier événement" });
      const b = page.getByRole("button", { name: "Choisir B comme deuxième événement" });
      assert.equal(await a.getAttribute("aria-pressed"), "false");
      assert.equal(await b.getAttribute("aria-pressed"), "false");
      await a.click();
      await b.click();
      assert.equal(await a.getAttribute("aria-pressed"), "true");
      assert.equal(await b.getAttribute("aria-pressed"), "true");
      assert.equal(await page.getByRole("status", { name: "Événements choisis" })
        .innerText().then(s => s.includes("Premier : A") && s.includes("deuxième : B")), true);
    });
    await caseRun("26-announces-changing-query-count-without-taking-focus", async () => {
      await explore();
      await searchField().focus();
      await searchField().fill("N19");
      const result = page.getByRole("status", { name: "Résultat du filtrage" });
      assert.equal(await result.innerText().then(s => s.includes("1 assertions correspondantes")), true);
      assert.equal(await searchField().evaluate(el => el === document.activeElement), true);
      await searchField().fill("not-an-event");
      assert.equal(await result.innerText().then(s => s.includes("0 assertions correspondantes")), true);
      assert.equal(await searchField().evaluate(el => el === document.activeElement), true);
    });
    await caseRun("27-visible-keyboard-focus-and-44px-targets", async () => {
      await explore();
      await searchField().focus();
      const focus = await searchField().evaluate(el => {
        const styles = getComputedStyle(el);
        return { kind: styles.outlineStyle, width: parseFloat(styles.outlineWidth) };
      });
      assert.equal(focus.kind, "solid");
      assert.equal(focus.width >= 3, true);
      const controls = [
        searchField(),
        statuses(),
        page.getByRole("button", { name: "Choisir A comme premier événement" }),
        page.getByRole("button", { name: "Page suivante" }),
      ];
      for (const control of controls) {
        const height = await control.evaluate(el => el.getBoundingClientRect().height);
        assert.equal(height >= 44, true);
      }
    });
    await caseRun("28-mobile-375px-explorer-does-not-overflow-its-panel", async () => {
      await page.setViewportSize({ width: 375, height: 800 });
      await explore();
      const panel = page.getByRole("region", { name: "Explorateur M3.2 fictif filtrable" });
      const width = await panel.evaluate(el => ({
        scroll: el.scrollWidth, client: el.clientWidth,
      }));
      assert.equal(width.scroll <= width.client + 2, true,
        "Explorer panel overflow on narrow mobile viewport: " + JSON.stringify(width));
      assert.equal(await searchField().isVisible(), true);
      await page.setViewportSize({ width: 1280, height: 720 });
    });
    await caseRun("29-history-filter-preserves-current-pair-announcements", async () => {
      await explore();
      await page.getByRole("button", { name: "Choisir A comme premier événement" }).click();
      await page.getByRole("button", { name: "Choisir C comme deuxième événement" }).click();
      const status = page.getByRole("status", { name: "Événements choisis" });
      await statuses().selectOption("historical");
      assert.equal(await status.innerText().then(s => s.includes("Premier : A") && s.includes("deuxième : C")), true);
      assert.equal(await filteredList().getByRole("button").count(), 0);
      const witness = page.getByRole("region", { name: "Résumé de justification de comparaison" });
      assert.equal(await witness.getByRole("list", { name: "Chaîne de précédence sélectionnée" })
        .getByRole("listitem").count(), 2);
    });
    await caseRun("30-manual-fictional-anchor-added-without-persistence", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      assert.equal(await lab.count(), 1);
      await lab.getByRole("button", { name: "Ajouter l'ancre" }).click();
      assert.ok(await lab.getByText("fiction-draft-0001", { exact: false }).count() >= 1);
      assert.equal(await lab.getByRole("status").filter({ hasText: "Ancre fictive créée" }).count(), 1);
    });
    await caseRun("31-manual-fictitious-cycle-rejected-before-commit", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Événement antérieur" }).selectOption("C");
      await lab.getByRole("combobox", { name: "Événement postérieur" }).selectOption("A");
      await lab.getByRole("textbox", { name: "Justification humaine fictive" }).fill("Cycle fictif refusé");
      await lab.getByRole("button", { name: "Ajouter avant/après" }).click();
      assert.ok((await lab.getByRole("alert").innerText()).includes("cycle temporel"));
      assert.equal(await lab.getByText("Cycle fictif refusé", { exact: true }).count(), 0);
    });
    await caseRun("32-invalid-cycle-fixture-refuses-manual-form", async () => {
      await page.getByRole("button", { name: "Charger un cycle fictif invalide" }).click();
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      assert.equal(await page.getByRole("heading", { name: "Atelier fictif refusé" }).count(), 1);
      assert.equal(await page.getByRole("button", { name: "Ajouter l'ancre" }).count(), 0);
    });
    await caseRun("33-explicit-historical-scene-revision-select-and-create", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Scène inventée à citer (facultatif)" }).selectOption("s1");
      await lab.getByRole("combobox", { name: "Révision exacte et immuable de cette scène" })
        .selectOption("invented-rev-B");
      await lab.getByRole("button", { name: "Ajouter l'ancre" }).click();
      assert.equal(await lab.getByText("Ancre fictive créée").count(), 1);
      assert.equal(await lab.getByText("révision : invented-rev-B", { exact: false }).count(), 1);
      assert.equal(await lab.getByText("révision : invented-rev-A", { exact: false }).count(), 1);
    });
    await caseRun("34-second-fiction-universe-has-no-foreign-revision-choices", async () => {
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      assert.equal(await lab.getByRole("combobox", { name: "Scène inventée à citer (facultatif)" })
        .locator("option").count(), 1);
      assert.equal(await lab.getByRole("combobox", { name: "Révision exacte et immuable de cette scène" }).count(), 0);
      assert.equal(await lab.getByText("invented-rev-A", { exact: false }).count(), 0);
    });
    await caseRun("35-conflict-preview-shows-existing-human-edges-before-click", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Événement antérieur" }).selectOption("C");
      await lab.getByRole("combobox", { name: "Événement postérieur" }).selectOption("A");
      const preview = lab.getByRole("status", { name: "Vérification avant/après fictive" });
      assert.ok((await preview.innerText()).includes("cycle temporel"));
      assert.ok((await preview.innerText()).includes("human-ab"));
      assert.ok((await preview.innerText()).includes("human-bc"));
      assert.equal(await lab.getByRole("alert").count(), 0);
    });
    await caseRun("36-explicit-revocation-updates-correction-preflight", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Correction : remplacer une ancre active" }).selectOption("A");
      const preview = lab.getByRole("status", { name: "Vérification de correction fictive" });
      assert.ok((await preview.innerText()).includes("human-ab"));
      assert.ok((await preview.innerText()).includes("invented-rev-A"));
      await lab.getByRole("combobox", { name: "Relation à révoquer (historique conservé)" })
        .selectOption("human-ab");
      await lab.getByRole("textbox", { name: "Justification de révocation fictive" }).fill("Révocation humaine fictive");
      await lab.getByRole("button", { name: "Révoquer explicitement" }).click();
      assert.ok((await preview.innerText()).includes("Correction possible"));
      assert.ok(!(await preview.innerText()).includes("Révoquer explicitement les liens actifs"));
    });
    await caseRun("37-second-novel-historical-revision-selected-without-world-order", async () => {
      await page.getByRole("button", { name: "Revenir au premier univers fictif" }).click();
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      assert.ok((await lab.innerText()).includes("romans différents du même Univers"));
      await lab.getByRole("combobox", { name: "Scène inventée à citer (facultatif)" }).selectOption("s2");
      await lab.getByRole("combobox", { name: "Révision exacte et immuable de cette scène" })
        .selectOption("invented-rev-C");
      await lab.getByRole("button", { name: "Ajouter l'ancre" }).click();
      assert.equal(await lab.getByText("révision : invented-rev-C", { exact: false }).count(), 1);
      assert.ok((await lab.innerText()).includes("Ordre de révélation au lecteur"));
    });
    await caseRun("38-two-novels-filter-revisions-by-immutable-scene-identity", async () => {
      await page.getByRole("button", { name: "Revenir au premier univers fictif" }).click();
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      const scene = lab.getByRole("combobox", { name: "Scène inventée à citer (facultatif)" });
      await scene.selectOption("s2");
      const revisions = lab.getByRole("combobox", { name: "Révision exacte et immuable de cette scène" });
      assert.equal(await revisions.locator("option").count(), 2);
      assert.equal(await revisions.locator('option[value="invented-rev-A"]').count(), 0);
      await scene.selectOption("s1");
      assert.equal(await revisions.locator('option[value="invented-rev-C"]').count(), 0);
      assert.equal(await revisions.locator('option[value="invented-rev-B"]').count(), 1);
      assert.equal(await revisions.inputValue(), "");
    });
    await caseRun("39-three-orders-intra-novel-narration-only", async () => {
      await page.getByRole("button", { name: "Revenir au premier univers fictif" }).click();
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Première scène à comparer" }).selectOption("s1");
      await lab.getByRole("combobox", { name: "Deuxième scène à comparer" }).selectOption("s3");
      const explanation = lab.getByRole("status", { name: "Comparaison des trois ordres fictifs" });
      assert.ok((await explanation.innerText()).includes("première scène précède la seconde"));
      assert.ok((await explanation.innerText()).includes("Chronologie du monde : indéterminée"));
      assert.ok((await explanation.innerText()).includes("Révélation au lecteur : non renseignée"));
    });
    await caseRun("40-three-orders-distinct-novels-have-no-shared-manuscript-order", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Première scène à comparer" }).selectOption("s1");
      await lab.getByRole("combobox", { name: "Deuxième scène à comparer" }).selectOption("s2");
      const explanation = lab.getByRole("status", { name: "Comparaison des trois ordres fictifs" });
      assert.ok((await explanation.innerText()).includes("indéterminé entre romans distincts"));
      assert.ok((await explanation.innerText()).includes("Révélation au lecteur : non renseignée"));
    });
    await caseRun("41-three-orders-empty-fictional-universe-has-no-foreign-scenes", async () => {
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      assert.equal(await lab.getByRole("combobox", { name: "Première scène à comparer" })
        .locator("option").count(), 1);
      assert.equal(await lab.getByRole("combobox", { name: "Deuxième scène à comparer" })
        .locator("option").count(), 1);
      assert.ok((await lab.getByRole("status", { name: "Comparaison des trois ordres fictifs" })
        .innerText()).includes("Choisir deux scènes fictives"));
    });
    await caseRun("42-existing-human-witness-transitive-two-edges", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Première ancre à consulter" }).selectOption("A");
      await lab.getByRole("combobox", { name: "Deuxième ancre à consulter" }).selectOption("C");
      const proof = lab.getByRole("region", { name: "Comparaison M3.2 isolée" });
      assert.ok((await proof.innerText()).includes("Avant : précédence humaine explicite ou transitive"));
      assert.ok((await proof.innerText()).includes("human-ab"));
      assert.ok((await proof.innerText()).includes("human-bc"));
      assert.ok((await proof.innerText()).includes("Le messager arrive"));
    });
    await caseRun("43-revoked-edge-is-not-world-precedence-proof", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Première ancre à consulter" }).selectOption("A");
      await lab.getByRole("combobox", { name: "Deuxième ancre à consulter" }).selectOption("D");
      const proof = lab.getByRole("region", { name: "Comparaison M3.2 isolée" });
      assert.ok((await proof.innerText()).includes("Ordre indéterminé"));
      assert.ok(!(await proof.innerText()).includes("retired-ad"));
      await lab.getByRole("combobox", { name: "Première ancre à consulter" }).selectOption("C");
      await lab.getByRole("combobox", { name: "Deuxième ancre à consulter" }).selectOption("A");
      assert.ok((await proof.innerText()).includes("Après : précédence humaine explicite ou transitive"));
      assert.ok((await proof.innerText()).includes("human-ab"));
    });
    await caseRun("44-proof-refreshes-on-explicit-revocation-without-inventing-time", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Première ancre à consulter" }).selectOption("A");
      await lab.getByRole("combobox", { name: "Deuxième ancre à consulter" }).selectOption("B");
      const proof = lab.getByRole("region", { name: "Comparaison M3.2 isolée" });
      assert.ok((await proof.innerText()).includes("human-ab"));
      await lab.getByRole("combobox", { name: "Relation à révoquer (historique conservé)" })
        .selectOption("human-ab");
      await lab.getByRole("textbox", { name: "Justification de révocation fictive" })
        .fill("Révocation volontaire du lien humain");
      await lab.getByRole("button", { name: "Révoquer explicitement" }).click();
      assert.ok((await proof.innerText()).includes("Ordre indéterminé"));
      assert.ok(!(await proof.innerText()).includes("human-ab"));
      assert.ok((await lab.innerText()).includes("ordre de révélation non renseigné"));
    });
    await caseRun("45-corrected-anchor-never-remains-active-world-proof", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Première ancre à consulter" }).selectOption("C");
      await lab.getByRole("combobox", { name: "Deuxième ancre à consulter" }).selectOption("D");
      assert.ok((await lab.getByRole("region", { name: "Comparaison M3.2 isolée" })
        .innerText()).includes("Ordre indéterminé"));
      await lab.getByRole("combobox", { name: "Correction : remplacer une ancre active" })
        .selectOption("D");
      const reason = lab.getByRole("textbox", { name: "Motif humain du remplacement fictif" });
      const preview = lab.getByRole("button", { name: "Prévisualiser la correction sans l'appliquer" });
      const journal = lab.getByRole("region", { name: "Journal des modifications fictives" });
      const reviewed=lab.getByRole("status",{name:"Avant après correction d'ancre fictive"});
      const auditBefore = await journal.innerText();
      await preview.click();
      assert.ok((await lab.getByRole("alert").innerText()).includes("Motif humain"));
      assert.equal(await reviewed.count(), 0);
      await reason.fill("Hypothèse abandonnée");
      await preview.click();
      await reviewed.getByRole("button", { name: "Abandonner la prévisualisation de correction" }).click();
      assert.equal(await reviewed.count(), 0);
      assert.equal(await reason.inputValue(), "");
      assert.equal(await journal.innerText(), auditBefore);
      const confirmedReason = "Relecture de la date fictive de D";
      await reason.fill(confirmedReason);
      await preview.click();
      assert.ok((await reviewed.innerText()).includes(confirmedReason));
      assert.ok((await reviewed.innerText()).includes("Version historique conservée"));
      assert.ok((await reviewed.innerText()).includes("Libellé historique"));
      assert.ok((await reviewed.innerText()).includes("précision historique"));
      assert.ok((await reviewed.innerText()).includes("Libellé proposé"));
      assert.ok((await reviewed.innerText()).includes("précision proposée"));
      await reviewed.getByRole("button",{name:"Confirmer la correction fictive en RAM"}).click();
      const audit = journal.getByRole("listitem");
      assert.equal(await audit.count(), 1);
      assert.ok((await audit.innerText()).includes(confirmedReason));
      assert.ok(!(await audit.innerText()).includes("Hypothèse abandonnée"));
      assert.ok((await lab.innerText()).includes("Sélection historique"));
      assert.equal(await lab.getByRole("region", { name: "Comparaison M3.2 isolée" }).count(), 0);
      await lab.getByRole("combobox", { name: "Deuxième ancre à consulter" })
        .selectOption("fiction-draft-0001");
      assert.ok((await lab.getByRole("region", { name: "Comparaison M3.2 isolée" })
        .innerText()).includes("Ordre indéterminé"));
    });
    await caseRun("46-switching-fictional-universe-clears-world-proof-selection", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      let lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Première ancre à consulter" }).selectOption("A");
      await lab.getByRole("combobox", { name: "Deuxième ancre à consulter" }).selectOption("B");
      assert.ok((await lab.getByRole("region", { name: "Comparaison M3.2 isolée" })
        .innerText()).includes("human-ab"));
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      assert.ok((await lab.innerText()).includes("fiction-world-two"));
      assert.equal(await lab.getByRole("combobox", { name: "Première ancre à consulter" })
        .locator('option[value="A"]').count(), 0);
      assert.equal(await lab.getByRole("region", { name: "Comparaison M3.2 isolée" }).count(), 0);
      await lab.getByRole("combobox", { name: "Première ancre à consulter" }).selectOption("K");
      await lab.getByRole("combobox", { name: "Deuxième ancre à consulter" }).selectOption("L");
      assert.ok((await lab.getByRole("region", { name: "Comparaison M3.2 isolée" })
        .innerText()).includes("Ordre indéterminé"));
      await page.getByRole("button", { name: "Revenir au premier univers fictif" }).click();
      lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      assert.equal(await lab.getByRole("region", { name: "Comparaison M3.2 isolée" }).count(), 0);
      assert.equal(await lab.getByRole("combobox", { name: "Première ancre à consulter" })
        .locator('option[value="K"]').count(), 0);
    });
    await caseRun("47-revocation-impact-preview-does-not-revoke-human-link", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      const impact = lab.getByRole("status", { name: "Prévisualisation de révocation fictive" });
      await lab.getByRole("combobox", { name: "Relation à révoquer (historique conservé)" })
        .selectOption("human-ab");
      assert.ok((await impact.innerText()).includes("ordre indéterminé"));
      assert.ok((await impact.innerText()).includes("ne révoque rien"));
      await lab.getByRole("combobox", { name: "Première ancre à consulter" })
        .selectOption("A");
      await lab.getByRole("combobox", { name: "Deuxième ancre à consulter" })
        .selectOption("B");
      assert.ok((await lab.getByRole("region", { name: "Comparaison M3.2 isolée" })
        .innerText()).includes("human-ab"));
    });
    await caseRun("48-alternate-authored-route-survives-hypothetical-direct-revocation", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Événement antérieur" }).selectOption("A");
      await lab.getByRole("combobox", { name: "Événement postérieur" }).selectOption("C");
      await lab.getByRole("textbox", { name: "Justification humaine fictive" })
        .fill("raccourci humain AC");
      await lab.getByRole("button", { name: "Ajouter avant/après" }).click();
      await lab.getByRole("combobox", { name: "Relation à révoquer (historique conservé)" })
        .selectOption("fiction-draft-0001");
      const impact = lab.getByRole("status", { name: "Prévisualisation de révocation fictive" });
      assert.ok((await impact.innerText()).includes("autre chemin humain actif"));
      assert.ok((await impact.innerText()).includes("human-ab"));
      assert.ok((await impact.innerText()).includes("human-bc"));
      assert.ok((await lab.innerText()).includes("ordre de révélation non renseigné"));
    });

    await caseRun("49-exact-revision-proof-needs-unique-current-anchor", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Première scène à comparer" }).selectOption("s1");
      await lab.getByRole("combobox", { name: "Deuxième scène à comparer" }).selectOption("s2");
      await lab.getByRole("combobox", { name: "Révision exacte de la première scène pour le temps du monde" }).selectOption("invented-rev-A");
      await lab.getByRole("combobox", { name: "Révision exacte de la deuxième scène pour le temps du monde" }).selectOption("invented-rev-C");
      const proof = lab.getByRole("status", { name: "Résultat du temps du monde lié aux révisions" });
      assert.ok((await proof.innerText()).includes("ancre courante unique"));
    });
    await caseRun("50-two-revisions-cross-novel-world-human-proof-only", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      await lab.getByRole("combobox", { name: "Scène inventée à citer (facultatif)" }).selectOption("s2");
      await lab.getByRole("combobox", { name: "Révision exacte et immuable de cette scène" }).selectOption("invented-rev-C");
      await lab.getByRole("button", { name: "Ajouter l'ancre" }).click();
      await lab.getByRole("combobox", { name: "Événement antérieur" }).selectOption("A");
      await lab.getByRole("combobox", { name: "Événement postérieur" }).selectOption("fiction-draft-0001");
      await lab.getByRole("textbox", { name: "Justification humaine fictive" }).fill("ordre humain");
      await lab.getByRole("button", { name: "Ajouter avant/après" }).click();
      await lab.getByRole("combobox", { name: "Première scène à comparer" }).selectOption("s1");
      await lab.getByRole("combobox", { name: "Deuxième scène à comparer" }).selectOption("s2");
      await lab.getByRole("combobox", { name: "Révision exacte de la première scène pour le temps du monde" }).selectOption("invented-rev-A");
      await lab.getByRole("combobox", { name: "Révision exacte de la deuxième scène pour le temps du monde" }).selectOption("invented-rev-C");
      const proof = lab.getByRole("status", { name: "Résultat du temps du monde lié aux révisions" });
      assert.ok((await proof.innerText()).includes("Temps du monde établi"));
      assert.ok((await proof.innerText()).includes("fiction-draft-0002"));
      assert.ok((await lab.getByRole("status", { name: "Comparaison des trois ordres fictifs" })
        .innerText()).includes("indéterminé entre romans distincts"));
      assert.ok((await proof.innerText()).includes("Révélation au lecteur non renseignée"));
    });
    await caseRun("51-fictional-correction-history-readonly-three-generations", async () => {
      await page.getByRole("button", { name: "Afficher l'historique fictif des corrections" }).click();
      const history = page.getByRole("region", {
        name: "Historique fictif des corrections chronologiques",
      });
      assert.equal(await history.getByRole("listitem").count(), 3);
      assert.ok((await history.innerText()).includes("fiction-chain-2"));
      assert.ok((await history.innerText()).includes("correction retirée"));
      assert.ok((await history.innerText()).includes("Correction active : fiction-chain-2"));
      assert.ok((await history.innerText()).includes("Corrige explicitement fiction-successor"));
      assert.ok((await history.innerText()).includes("Corrige explicitement fiction-chain-1"));
      assert.ok((await history.innerText()).includes("ancienne assertion A avant B"));
      assert.ok((await history.innerText()).includes("Aucun ordre global déduit"));
      assert.equal(await history.getByRole("button").count(), 0);
    });
    await caseRun("52-fictional-correction-history-other-world-no-leak", async () => {
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      await page.getByRole("button", { name: "Afficher l'historique fictif des corrections" }).click();
      const history = page.getByRole("region", {
        name: "Historique fictif des corrections chronologiques",
      });
      assert.ok((await history.innerText()).includes("Aucune correction fictive"));
      assert.ok(!(await history.innerText()).includes("fiction-chain-2"));
    });
    await caseRun("53-fictional-correction-history-cycle-fails-closed", async () => {
      await page.getByRole("button", { name: "Charger un cycle fictif invalide" }).click();
      await page.getByRole("button", { name: "Afficher l'historique fictif des corrections" }).click();
      const alert = page.getByRole("alert", { name: "Historique fictif rejeté" });
      assert.equal(await alert.count(), 1);
      assert.ok((await alert.innerText()).includes("Historique de corrections refusé"));
      assert.equal(await page.getByText("fiction-chain-2", { exact: true }).count(), 0);
    });
    const eventForm = () => page.getByRole("form", { name: "Formulaire d'événement fictif" });
    const eventRegion = () => page.getByRole("region", {
      name: "Atelier manuel fictif d'événements M3.2",
    });
    async function openEventForm() {
      await page.getByRole("button", { name: "Ouvrir le carnet d'événements fictifs" }).click();
      assert.equal(await eventRegion().count(), 1);
    }
    async function createInventedEvent(title = "Rencontre fictive") {
      await eventForm().getByRole("textbox", { name: "Titre de l'événement (obligatoire)" })
        .fill(title);
      await eventForm().getByRole("button", { name: "Créer en mémoire" }).click();
    }
    await caseRun("54-fictional-event-form-empty-safe", async () => {
      await openEventForm();
      assert.ok((await eventRegion().innerText()).includes("Aucun enregistrement"));
      assert.ok((await eventRegion().innerText()).includes("Événements courants (0)"));
      assert.equal(await eventRegion().getByRole("listitem").count(), 0);
    });
    await caseRun("55-fictional-event-human-create-no-inferred-time", async () => {
      await openEventForm();
      await createInventedEvent();
      assert.equal(await eventRegion().getByRole("listitem").count(), 1);
      assert.ok((await eventRegion().innerText()).includes("Rencontre fictive"));
      assert.ok((await eventRegion().innerText()).includes("1 versions"));
      assert.ok((await eventRegion().getByRole("status").innerText()).includes("Aucune sauvegarde"));
    });
    await caseRun("56-fictional-event-human-amend-retains-version", async () => {
      await openEventForm();
      await createInventedEvent();
      await eventRegion().getByRole("button", { name: /Corriger ou retirer/ }).click();
      await eventForm().getByRole("textbox", { name: "Titre de l'événement (obligatoire)" })
        .fill("Rencontre amendée");
      await eventForm().getByRole("textbox", {
        name: "Justification de correction ou de retrait",
      }).fill("Rédaction historique");
      await eventForm().getByRole("button", { name: "Créer une nouvelle version fictive en mémoire" }).click();
      assert.ok((await eventRegion().innerText()).includes("Rencontre amendée"));
      assert.ok((await eventRegion().innerText()).includes("version 2"));
      assert.ok((await eventRegion().innerText()).includes("2 versions"));
    });
    await caseRun("57-fictional-event-human-withdraw-tombstone", async () => {
      await openEventForm();
      await createInventedEvent();
      await eventRegion().getByRole("button", { name: /Corriger ou retirer/ }).click();
      await eventForm().getByRole("textbox", {
        name: "Justification de correction ou de retrait",
      }).fill("Retrait humain explicite");
      await eventForm().getByRole("button", {
        name: "Retirer en conservant l'historique",
      }).click();
      assert.ok((await eventRegion().innerText()).includes("Événements courants (0)"));
      assert.ok((await eventRegion().innerText()).includes("2 versions"));
      assert.equal(await eventRegion().getByRole("listitem").count(), 0);
    });
    await caseRun("58-fictional-event-explicit-historical-revision", async () => {
      await openEventForm();
      await eventForm().getByRole("textbox", { name: "Titre de l'événement (obligatoire)" })
        .fill("Révision liée");
      await eventForm().getByRole("combobox", {
        name: "Ancre temporelle explicitement choisie",
      }).selectOption("A");
      await eventForm().getByRole("combobox", {
        name: "Révision historique explicitement choisie",
      }).selectOption("invented-rev-A");
      await eventForm().getByRole("button", { name: "Créer en mémoire" }).click();
      assert.ok((await eventRegion().innerText()).includes("Événements courants (1)"));
      assert.ok((await eventRegion().innerText()).includes("Révision liée"));
    });
    await caseRun("59-fictional-event-refuses-ambiguous-source", async () => {
      await openEventForm();
      await eventForm().getByRole("textbox", { name: "Titre de l'événement (obligatoire)" })
        .fill("Révision non prouvée");
      await eventForm().getByRole("combobox", {
        name: "Ancre temporelle explicitement choisie",
      }).selectOption("A");
      await eventForm().getByRole("button", { name: "Créer en mémoire" }).click();
      assert.equal(await eventRegion().getByRole("alert").count(), 1);
      assert.ok((await eventRegion().innerText()).includes("Événements courants (0)"));
    });
    await caseRun("60-fictional-event-world-switch-clears-previous", async () => {
      await openEventForm();
      await createInventedEvent("Secret du premier univers");
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      assert.ok((await eventRegion().innerText()).includes("fiction-world-two"));
      assert.ok((await eventRegion().innerText()).includes("Événements courants (0)"));
      assert.ok(!(await eventRegion().innerText()).includes("Secret du premier univers"));
    });
    await caseRun("61-fictional-event-inert-hostile-label", async () => {
      await openEventForm();
      await createInventedEvent("<script>window.__fictionInjected=1</script>");
      assert.equal(await eventRegion().locator("script").count(), 0);
      assert.equal(await page.evaluate(() => Boolean(window.__fictionInjected)), false);
      assert.ok((await eventRegion().innerText()).includes("<script>"));
    });
    await caseRun("62-fictional-event-cycle-is-rejected", async () => {
      await page.getByRole("button", { name: "Charger un cycle fictif invalide" }).click();
      await page.getByRole("button", { name: "Ouvrir le carnet d'événements fictifs" }).click();
      assert.equal(await page.getByRole("alert", { name: "" }).count(), 1);
      assert.ok((await page.getByRole("alert").innerText()).includes("Cycle fictif refusé"));
      assert.equal(await eventRegion().count(), 0);
    });
    const picker = () => page.getByRole("region", {
      name: "Laboratoire de sélection de versions fictives",
    });
    const eventSelect = () => picker().getByRole("combobox", { name: "Événement fictif à comparer" });
    const fromSelect = () => picker().getByRole("combobox", { name: "Version fictive de départ" });
    const toSelect = () => picker().getByRole("combobox", { name: "Version fictive d'arrivée" });
    async function openPicker() {
      await page.getByRole("button", { name: "Comparer deux versions fictives (laboratoire)" }).click();
      assert.equal(await picker().count(), 1);
    }
    await caseRun("63-pair-picker-starts-empty", async () => {
      await openPicker();
      assert.equal(await eventSelect().inputValue(), "");
      assert.equal(await fromSelect().isDisabled(), true);
      assert.equal(await toSelect().isDisabled(), true);
      assert.equal(await picker().getByRole("region", { name: "Comparaison fictive demandée explicitement" }).count(), 0);
    });
    await caseRun("64-pair-picker-middle-to-final-exact", async () => {
      await openPicker();
      await eventSelect().selectOption("fiction-world-one-event-0001");
      await fromSelect().selectOption("2");
      await toSelect().selectOption("3");
      const result = picker().getByRole("region", { name: "Comparaison fictive demandée explicitement" });
      assert.ok((await result.innerText()).includes("version 2 vers version 3"));
      assert.ok((await result.innerText()).includes("avant = Deuxième version inventée"));
      assert.ok((await result.innerText()).includes("après = <script>fiction-inerte</script>"));
    });
    await caseRun("65-pair-picker-refuses-inverted-and-resets-stale-target", async () => {
      await openPicker();
      await eventSelect().selectOption("fiction-world-one-event-0001");
      await fromSelect().selectOption("1");
      await toSelect().selectOption("2");
      assert.equal(await picker().getByRole("region", { name: "Comparaison fictive demandée explicitement" }).count(), 1);
      await fromSelect().selectOption("2");
      assert.equal(await toSelect().inputValue(), "");
      assert.equal(await toSelect().locator('option[value="1"]').count(), 0);
      assert.equal(await toSelect().locator('option[value="2"]').count(), 0);
      assert.equal(await picker().getByRole("region", { name: "Comparaison fictive demandée explicitement" }).count(), 0);
    });
    await caseRun("66-pair-picker-withdrawal-preserves-history", async () => {
      await openPicker();
      await eventSelect().selectOption("fiction-world-one-event-0002");
      await fromSelect().selectOption("1");
      await toSelect().selectOption("2");
      const result = picker().getByRole("region", { name: "Comparaison fictive demandée explicitement" });
      assert.ok((await result.innerText()).includes("Aucun écart de contenu"));
      assert.ok((await result.innerText()).includes("withdrawn"));
    });
    await caseRun("67-pair-picker-changing-event-clears-both-versions", async () => {
      await openPicker();
      await eventSelect().selectOption("fiction-world-one-event-0001");
      await fromSelect().selectOption("1");
      await toSelect().selectOption("3");
      await eventSelect().selectOption("fiction-world-one-event-0002");
      assert.equal(await fromSelect().inputValue(), "");
      assert.equal(await toSelect().inputValue(), "");
      assert.equal(await picker().getByRole("region", { name: "Comparaison fictive demandée explicitement" }).count(), 0);
    });
    await caseRun("68-pair-picker-switch-world-restarts-isolated-selection", async () => {
      await openPicker();
      await eventSelect().selectOption("fiction-world-one-event-0001");
      await fromSelect().selectOption("1");
      await toSelect().selectOption("3");
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      assert.equal(await eventSelect().inputValue(), "");
      assert.ok((await picker().innerText()).includes("fiction-world-two"));
      assert.ok(!(await picker().innerText()).includes("fiction-world-one-event"));
    });
    await caseRun("69-pair-picker-cycle-fails-closed", async () => {
      await page.getByRole("button", { name: "Charger un cycle fictif invalide" }).click();
      await page.getByRole("button", { name: "Comparer deux versions fictives (laboratoire)" }).click();
      assert.equal(await picker().count(), 0);
      assert.ok((await page.getByRole("alert").innerText()).includes("Cycle fictif refusé"));
    });
    await caseRun("70-pair-picker-script-looking-label-inert", async () => {
      await openPicker();
      await eventSelect().selectOption("fiction-world-one-event-0001");
      await fromSelect().selectOption("2");
      await toSelect().selectOption("3");
      assert.equal(await picker().locator("script").count(), 0);
      assert.equal(await page.evaluate(() => Boolean(window.__fictionInjected)), false);
      assert.ok((await picker().innerText()).includes("<script>fiction-inerte</script>"));
    });
    const liveComparisonButton = () => eventRegion().getByRole("button", {
      name: "Comparer les versions créées dans cet atelier fictif",
    });
    const livePicker = () => eventRegion().getByRole("region", {
      name: "Laboratoire de sélection de versions fictives",
    });
    const liveEvent = () => livePicker().getByRole("combobox", {
      name: "Événement fictif à comparer",
    });
    const liveFrom = () => livePicker().getByRole("combobox", {
      name: "Version fictive de départ",
    });
    const liveTo = () => livePicker().getByRole("combobox", {
      name: "Version fictive d'arrivée",
    });
    async function amendLive(title) {
      await eventRegion().getByRole("button", { name: /Corriger ou retirer/ }).click();
      await eventForm().getByRole("textbox", { name: "Titre de l'événement (obligatoire)" })
        .fill(title);
      await eventForm().getByRole("textbox", {
        name: "Justification de correction ou de retrait",
      }).fill("Correction humaine inventée");
      await eventForm().getByRole("button", { name: "Créer une nouvelle version fictive en mémoire" }).click();
    }
    await caseRun("71-live-workshop-comparison-hidden-until-author-requests", async () => {
      await openEventForm();
      assert.equal(await liveComparisonButton().getAttribute("aria-expanded"), "false");
      assert.equal(await livePicker().count(), 0);
      await liveComparisonButton().click();
      assert.equal(await livePicker().count(), 1);
      assert.equal(await liveEvent().inputValue(), "");
      assert.equal(await liveFrom().isDisabled(), true);
      assert.equal(await liveTo().isDisabled(), true);
    });
    await caseRun("72-live-workshop-create-amend-compare-exact-own-versions", async () => {
      await openEventForm();
      await createInventedEvent("Version A inventée");
      await amendLive("Version B inventée");
      await liveComparisonButton().click();
      await liveEvent().selectOption("fiction-world-one-event-0001");
      await liveFrom().selectOption("1");
      await liveTo().selectOption("2");
      const diff = livePicker().getByRole("region", { name: "Comparaison fictive demandée explicitement" });
      assert.ok((await diff.innerText()).includes("avant = Version A inventée"));
      assert.ok((await diff.innerText()).includes("après = Version B inventée"));
    });
    await caseRun("73-live-workshop-new-amendment-updates-available-version-pair", async () => {
      await openEventForm();
      await createInventedEvent("Version A inventée");
      await amendLive("Version B inventée");
      await liveComparisonButton().click();
      await liveEvent().selectOption("fiction-world-one-event-0001");
      await liveFrom().selectOption("1");
      await liveTo().selectOption("2");
      await amendLive("Version C inventée");
      assert.equal(await liveFrom().inputValue(), "1");
      assert.equal(await liveTo().inputValue(), "2");
      await liveFrom().selectOption("2");
      assert.equal(await liveTo().inputValue(), "");
      await liveTo().selectOption("3");
      const diff = livePicker().getByRole("region", { name: "Comparaison fictive demandée explicitement" });
      assert.ok((await diff.innerText()).includes("avant = Version B inventée"));
      assert.ok((await diff.innerText()).includes("après = Version C inventée"));
    });
    await caseRun("74-live-workshop-withdrawal-keeps-historical-comparison", async () => {
      await openEventForm();
      await createInventedEvent("Retrait fictif");
      await eventRegion().getByRole("button", { name: /Corriger ou retirer/ }).click();
      await eventForm().getByRole("textbox", {
        name: "Justification de correction ou de retrait",
      }).fill("Motif de retrait inventé");
      await eventForm().getByRole("button", {
        name: "Retirer en conservant l'historique",
      }).click();
      await liveComparisonButton().click();
      await liveEvent().selectOption("fiction-world-one-event-0001");
      await liveFrom().selectOption("1");
      await liveTo().selectOption("2");
      assert.ok((await livePicker().innerText()).includes("Aucun écart de contenu"));
      assert.ok((await livePicker().innerText()).includes("withdrawn"));
      assert.ok((await eventRegion().innerText()).includes("Événements courants (0)"));
    });
    await caseRun("75-live-workshop-world-switch-remounts-without-stale-data", async () => {
      await openEventForm();
      await createInventedEvent("Secret du premier univers");
      await liveComparisonButton().click();
      await liveEvent().selectOption("fiction-world-one-event-0001");
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      assert.ok((await eventRegion().innerText()).includes("fiction-world-two"));
      assert.equal(await livePicker().count(), 0);
      assert.ok(!(await eventRegion().innerText()).includes("Secret du premier univers"));
      await liveComparisonButton().click();
      assert.equal(await liveEvent().inputValue(), "");
      assert.equal(await liveEvent().locator("option[value^='fiction-world-one']").count(), 0);
    });
    await caseRun("76-live-workshop-comparison-escapes-user-looking-script", async () => {
      await openEventForm();
      await createInventedEvent("Départ inventé");
      await amendLive("<script>window.__fictionInjected=1</script>");
      await liveComparisonButton().click();
      await liveEvent().selectOption("fiction-world-one-event-0001");
      await liveFrom().selectOption("1");
      await liveTo().selectOption("2");
      assert.equal(await livePicker().locator("script").count(), 0);
      assert.equal(await page.evaluate(() => Boolean(window.__fictionInjected)), false);
      assert.ok((await livePicker().getByRole("region", {
        name: "Comparaison fictive demandée explicitement",
      }).innerText()).includes("<script>window.__fictionInjected=1</script>"));
    });
    const oldVersionSelect = () => eventForm().getByRole("combobox", {
      name: "Version passée à reprendre",
    });
    const copyOldVersion = () => eventForm().getByRole("button", {
      name: "Préparer la correction depuis cette version",
    });
    await caseRun("77-historical-copy-not-offered-for-never-amended-event", async () => {
      await openEventForm();
      await createInventedEvent("Première version");
      await eventRegion().getByRole("button", { name: /Corriger ou retirer/ }).click();
      assert.equal(await oldVersionSelect().count(), 0);
      assert.equal(await copyOldVersion().count(), 0);
    });
    await caseRun("78-historical-copy-prefills-only-without-saving", async () => {
      await openEventForm();
      await createInventedEvent("Version A inventée");
      await amendLive("Version B inventée");
      await eventRegion().getByRole("button", { name: /Corriger ou retirer/ }).click();
      assert.equal(await oldVersionSelect().inputValue(), "");
      await oldVersionSelect().selectOption("1");
      await copyOldVersion().click();
      assert.equal(await eventForm().getByRole("textbox", {
        name: "Titre de l'événement (obligatoire)",
      }).inputValue(), "Version A inventée");
      assert.equal(await eventForm().getByRole("textbox", {
        name: "Justification de correction ou de retrait",
      }).inputValue(), "");
      assert.ok((await eventRegion().innerText()).includes("2 versions"));
      assert.ok((await eventRegion().getByRole("status").innerText()).includes(
        "validation explicite"));
    });
    await caseRun("79-historical-copy-needs-explicit-human-reason-and-new-version", async () => {
      await openEventForm();
      await createInventedEvent("Version A inventée");
      await amendLive("Version B inventée");
      await eventRegion().getByRole("button", { name: /Corriger ou retirer/ }).click();
      await oldVersionSelect().selectOption("1");
      await copyOldVersion().click();
      assert.equal(await eventForm().getByRole("textbox", {
        name: "Justification de correction ou de retrait",
      }).getAttribute("required") !== null, true);
      await eventForm().getByRole("textbox", {
        name: "Justification de correction ou de retrait",
      }).fill("Retour manuel explicite à la version 1");
      await eventForm().getByRole("button", { name: "Créer une nouvelle version fictive en mémoire" }).click();
      assert.ok((await eventRegion().innerText()).includes("version 3"));
      assert.ok((await eventRegion().innerText()).includes("3 versions"));
      await liveComparisonButton().click();
      await liveEvent().selectOption("fiction-world-one-event-0001");
      await liveFrom().selectOption("2");
      await liveTo().selectOption("3");
      assert.ok((await livePicker().getByRole("region", {
        name: "Comparaison fictive demandée explicitement",
      }).innerText()).includes("après = Version A inventée"));
    });
    await caseRun("80-historical-copy-reset-when-selecting-another-event", async () => {
      await openEventForm();
      await createInventedEvent("Version A inventée");
      await amendLive("Version B inventée");
      await createInventedEvent("Autre événement");
      await eventRegion().getByRole("button", { name: /Corriger ou retirer fiction-world-one-event-0001/ }).click();
      await oldVersionSelect().selectOption("1");
      await eventRegion().getByRole("button", { name: /Corriger ou retirer fiction-world-one-event-0002/ }).click();
      assert.equal(await oldVersionSelect().count(), 0);
      assert.equal(await eventForm().getByRole("textbox", {
        name: "Titre de l'événement (obligatoire)",
      }).inputValue(), "Autre événement");
    });
    await caseRun("81-withdrawn-event-cannot-be-restored-by-historical-copy", async () => {
      await openEventForm();
      await createInventedEvent("Version A inventée");
      await amendLive("Version B inventée");
      await eventRegion().getByRole("button", { name: /Corriger ou retirer/ }).click();
      await eventForm().getByRole("textbox", {
        name: "Justification de correction ou de retrait",
      }).fill("Retrait humain");
      await eventForm().getByRole("button", {
        name: "Retirer en conservant l'historique",
      }).click();
      assert.equal(await oldVersionSelect().count(), 0);
      assert.ok((await eventRegion().innerText()).includes("Événements courants (0)"));
      assert.ok((await eventRegion().innerText()).includes("3 versions"));
    });
    await caseRun("82-historical-copy-renders-script-shaped-title-inert", async () => {
      await openEventForm();
      await createInventedEvent("<script>window.__fictionInjected=1</script>");
      await amendLive("Texte de correction sûr");
      await eventRegion().getByRole("button", { name: /Corriger ou retirer/ }).click();
      await oldVersionSelect().selectOption("1");
      await copyOldVersion().click();
      assert.equal(await eventForm().getByRole("textbox", {
        name: "Titre de l'événement (obligatoire)",
      }).inputValue(), "<script>window.__fictionInjected=1</script>");
      assert.equal(await eventRegion().locator("script").count(), 0);
      assert.equal(await page.evaluate(() => Boolean(window.__fictionInjected)), false);
    });

    // P3a product slice: new UI is itself fictional and never enters App.tsx.
    await caseRun("83-p3a-typed-anchor-relation-and-historical-revision", async () => {
      await page.getByRole("button", { name: "Ouvrir P3a — commandes fictives typées" }).click();
      const workshop = page.getByRole("region", {
        name: "P3a atelier de commandes de chronologie fictive",
      });
      const form = page.getByRole("form", { name: "Commande temporelle fictive" });
      assert.ok((await workshop.innerText()).includes("ne communique pas avec Rust"));
      await form.getByRole("combobox", { name: /Révision narrative historique/ })
        .selectOption("invented-rev-A");
      await form.getByRole("combobox", { name: /Lien temporel facultatif/ })
        .selectOption("existing_before_new");
      await form.getByRole("combobox", { name: /Ancre existante explicitement choisie/ })
        .selectOption("A");
      await form.getByRole("textbox", { name: "Justification humaine du lien" })
        .fill("Un témoin inventé situe l'ancre A avant celle-ci");
      await form.getByRole("button", { name: "Exécuter la commande fictive en mémoire" })
        .click();
      const outcome = workshop.getByRole("region", { name: "Résultat des commandes fictives" });
      assert.ok((await outcome.innerText()).includes("1 commande(s)"));
      assert.ok((await outcome.innerText()).includes("fiction-draft-0001"));
      assert.ok((await outcome.innerText()).includes("invented-rev-A"));
      assert.ok((await outcome.innerText()).includes("Un témoin inventé"));
      assert.ok((await workshop.getByRole("status").innerText()).includes("aucune écriture SQLite"));
      // P3e real Chromium witness: a blocked correction cannot silently
      // revoke a link. After a human reasoned revocation, both obsolete
      // assertions and the immutable source revision remain inspectable.
      const correct = workshop.getByRole("form", {
        name: "Correction d'ancre temporelle fictive",
      });
      await correct.getByRole("combobox", {
        name: "Ancre en vigueur à remplacer",
      }).selectOption("fiction-draft-0001");
      assert.ok((await correct.innerText()).includes("Il faut révoquer explicitement"));
      await correct.getByRole("button", {
        name: "Remplacer l'ancre fictive et conserver l'historique",
      }).click();
      assert.ok((await workshop.getByRole("alert").innerText()).includes("révoquer explicitement"));
      assert.ok((await outcome.innerText()).includes("1 commande(s)"));
      const revoke = workshop.getByRole("form", {
        name: "Révocation de lien temporel fictif",
      });
      await revoke.getByRole("combobox", {
        name: "Relation en vigueur à révoquer",
      }).selectOption("fiction-draft-0002");
      await revoke.getByRole("textbox", {
        name: "Justification de la révocation",
      }).fill("L'auteur fictif retire explicitement ce lien");
      await revoke.getByRole("button", {
        name: "Révoquer explicitement le lien fictif",
      }).click();
      assert.ok((await workshop.getByRole("status").innerText()).includes("historique conservé"));
      assert.ok((await outcome.innerText()).includes("2 commande(s)"));
      await correct.getByRole("combobox", {
        name: "Nouvelle nature du temps",
      }).selectOption("relative");
      await correct.getByRole("button", {
        name: "Remplacer l'ancre fictive et conserver l'historique",
      }).click();
      assert.ok((await workshop.getByRole("status").innerText()).includes("ancienne version"));
      assert.ok((await outcome.innerText()).includes("3 commande(s)"));
      assert.ok((await outcome.innerText()).includes("fiction-draft-0003"));
      const historical = workshop.getByRole("region", {
        name: "P3e historique consultable des décisions fictives",
      });
      const oldAnchors = historical.getByRole("list", {
        name: "Ancres fictives archivées",
      });
      const oldLinks = historical.getByRole("list", {
        name: "Relations fictives archivées",
      });
      const audit = historical.getByRole("list", {
        name: "Journal fictif des actions acceptées",
      });
      assert.ok((await oldAnchors.innerText()).includes("fiction-draft-0001"));
      assert.ok((await oldAnchors.innerText()).includes("invented-rev-A"));
      assert.ok((await oldLinks.innerText()).includes("fiction-draft-0002"));
      assert.ok((await oldLinks.innerText()).includes("Un témoin inventé"));
      assert.ok((await audit.innerText()).includes("precedence_revoked"));
      assert.ok((await audit.innerText()).includes("anchor_superseded"));
      assert.equal(await audit.getByRole("listitem").count(), 4);
      // P4b: independently enter the isolated P4a human review.
      // No P3 in-memory state is exported to production or shared across modes.
      await page.getByRole("button", { name: "Ouvrir P4a — revue humaine fictive" }).click();
      const review = page.getByRole("region", { name: "P4a revue humaine fictive isolée" });
      assert.ok((await review.innerText()).includes("fiction-world-one"));
      assert.ok((await review.innerText()).includes("confirmées en mémoire : 0"));
      await review.getByRole("button", { name: "Prévisualiser sans modifier" }).click();
      const delta = review.getByRole("region", { name: "Différence fictive avant après" });
      assert.ok((await delta.innerText()).includes("fiction-draft-0001"));
      assert.ok((await review.innerText()).includes("confirmées en mémoire : 0"));
      const decisionLog = review.getByRole("region", {
        name: "Journal des confirmations fictives en mémoire",
      });
      assert.equal(await decisionLog.getByRole("listitem").count(), 0);
      await delta.getByRole("button", { name: "Annuler la prévisualisation fictive" }).click();
      assert.equal(await review.getByRole("region", { name: "Différence fictive avant après" }).count(), 0);
      assert.equal(await decisionLog.getByRole("listitem").count(), 0);
      assert.ok((await review.getByRole("status").innerText()).includes("Prévisualisation annulée"));
      await review.getByRole("button", { name: "Prévisualiser sans modifier" }).click();
      await delta.getByRole("button", { name: "Confirmer en mémoire fictive uniquement" }).click();
      assert.ok((await review.getByRole("status").innerText())
        .includes("confirmation humaine motivée obligatoire"));
      assert.ok((await review.innerText()).includes("confirmées en mémoire : 0"));
      await delta.getByRole("textbox", { name: "Motif humain de confirmation" })
        .fill("L'auteur fictif confirme cet ordre");
      await delta.getByRole("button", { name: "Confirmer en mémoire fictive uniquement" }).click();
      assert.ok((await review.innerText()).includes("confirmées en mémoire : 1"));
      assert.equal(await decisionLog.getByRole("listitem").count(), 1);
      assert.ok((await decisionLog.innerText()).includes("L'auteur fictif confirme cet ordre"));
      assert.ok((await decisionLog.innerText()).includes("fiction-world-one"));
      assert.ok((await decisionLog.innerText()).includes("ni signature, ni sauvegarde"));
      assert.equal(await review.getByRole("region", { name: "Différence fictive avant après" }).count(), 0);
      // The old direct relation must now be refused, not silently duplicated.
      await review.getByRole("button", { name: "Prévisualiser sans modifier" }).click();
      assert.ok((await review.getByRole("status").innerText())
        .includes("Relation directe déjà déclarée"));
      // P4d: select a distinct command in the SAME fictional session.
      // Selection cannot reuse a staged approval; confirmation stays explicit.
      const chooser = review.getByRole("combobox", { name: "Commande fictive à réviser" });
      await chooser.selectOption("alternate");
      assert.equal(await review.getByRole("region", {
        name: "Différence fictive avant après",
      }).count(), 0);
      await review.getByRole("button", { name: "Prévisualiser sans modifier" }).click();
      const secondPreview = review.getByRole("region", {
        name: "Différence fictive avant après",
      });
      assert.ok((await secondPreview.innerText()).includes("human-ab"));
      assert.ok((await review.innerText()).includes("confirmées en mémoire : 1"));
      await secondPreview.getByRole("textbox", { name: "Motif humain de confirmation" })
        .fill("Retirer l'ancienne relation inventée");
      await secondPreview.getByRole("button", {
        name: "Confirmer en mémoire fictive uniquement",
      }).click();
      assert.ok((await review.innerText()).includes("confirmées en mémoire : 2"));
      assert.equal(await decisionLog.getByRole("listitem").count(), 2);
      assert.ok((await decisionLog.innerText()).includes("L'auteur fictif confirme cet ordre"));
      assert.ok((await decisionLog.innerText()).includes("Retirer l'ancienne relation inventée"));
      assert.ok((await decisionLog.innerText()).includes("revoke_precedence"));
      assert.ok((await decisionLog.innerText()).includes("fiction-world-one"));
    });
    // Same observation window for commands, keyboard history and manual
    // corrections. Count events only, never inspect console data or URLs.
    async function withOfflineAudit(action) {
      const before = { ...counts };
      try {
        await context.setOffline(true);
        assert.equal(await page.evaluate(() => navigator.onLine), false);
        await action();
        if (phase.startsWith("case-84-")) phase = "case-84-offline-check";
        assert.equal(await page.evaluate(() => navigator.onLine), false);
        assert.equal(await blockedConnections(), 0, "STOP: offline connect-src violation");
        if (phase === "case-84-offline-check") phase = "case-84-offline-counts";
        assert.deepEqual(counts, before);
      } finally {
        await context.setOffline(false);
      }
    }
    await caseRun("84-p3a-refused-incomplete-relation-rolls-back", () =>
      observeP3Resources(context, page, sample => withOfflineAudit(() => commandCycle(sample))));
    async function commandCycle(sample) {
      await page.getByRole("button", { name: "Ouvrir P3a — commandes fictives typées" }).click();
      const workshop = page.getByRole("region", {
        name: "P3a atelier de commandes de chronologie fictive",
      });
      const form = page.getByRole("form", { name: "Commande temporelle fictive" });
      const timeKind = form.getByRole("combobox", { name: "Nature du temps dans le monde" });
      const calendar = form.getByRole("textbox", { name: "Calendrier inventé" });
      const label = form.getByRole("textbox", { name: "Étiquette du temps exact fictif" });
      const direction = form.getByRole("combobox", { name: /Lien temporel facultatif/ });
      const anchor = form.getByRole("combobox", { name: /Ancre existante explicitement choisie/ });
      const reason = form.getByRole("textbox", { name: "Justification humaine du lien" });
      const submit = form.getByRole("button", { name: "Exécuter la commande fictive en mémoire" });
      const reset = form.getByRole("button", { name: "Réinitialiser les données fictives" });
      const closeSession = form.getByRole("button", { name: "Fermer la session fictive" });
      const result = workshop.getByRole("region", { name: "Résultat des commandes fictives" });
      const committed = workshop.getByRole("list", { name: "Journal fictif des actions acceptées" });
      const initialResult = await result.innerText();
      await sample("initial");

      await timeKind.selectOption("approximate");
      const precision = form.getByRole("textbox", { name: "Précision fictive" });
      await precision.fill("Vers la troisième cloche");
      await timeKind.selectOption("exact");
      await calendar.fill("Calendrier des marées");
      await label.fill("Troisième cloche");
      await direction.selectOption("new_before_existing");
      await anchor.selectOption("A");
      await reason.fill("   ");
      await submit.click();

      const alert = workshop.getByRole("alert");
      assert.equal(await alert.count(), 1);
      assert.match(await alert.innerText(), /Saisissez une justification du lien/);
      assert.equal(await result.innerText(), initialResult);
      assert.equal(await committed.getByRole("listitem").count(), 0);
      assert.equal(await label.inputValue(), "Troisième cloche");
      assert.equal(await anchor.inputValue(), "A");

      await reason.fill("Le messager vient de partir");
      await submit.click();
      assert.equal(await alert.count(), 0);
      assert.match(await result.innerText(), /1 commande\(s\)/);
      assert.match(await result.innerText(), /Le messager vient de partir/);

      const beforeClose = await result.innerText();
      const beforeCloseJournal = await committed.innerText();
      assert.ok(beforeCloseJournal.includes("Le messager vient de partir"),
        "STOP: accepted action missing from the in-memory journal");
      const samples = workshop.getByRole("region", { name: "Événements fictifs en lecture seule" });
      const readEvents = samples.getByRole("button", { name: "Lire les événements fictifs" });
      const sampleNames = samples.getByRole("listitem");
      await page.setViewportSize({ width: 375, height: 480 });
      try {
        for (const [name, expected] of [
          ["Lire les événements fictifs", ["Arrivée des voiliers", "Ouverture des écluses"]],
          ["Page suivante", ["Fête des lanternes"]],
          ["Revenir au début", ["Arrivée des voiliers", "Ouverture des écluses"]],
        ]) {
          const action = samples.getByRole("button", { name, exact: true });
          await action.scrollIntoViewIfNeeded();
          const rect = await action.boundingBox();
          assert.ok(rect && rect.x >= 0 && rect.x + rect.width <= 375 &&
            rect.y >= 0 && rect.y + rect.height <= 480, name);
          await action.click();
          await samples.getByText(expected[0], { exact: true }).waitFor();
          assert.deepEqual(await sampleNames.allTextContents(), expected);
        }
      } finally {
        await page.setViewportSize({ width: 1280, height: 720 });
      }
      assert.equal(await result.innerText(), beforeClose);
      assert.equal(await committed.innerText(), beforeCloseJournal);
      assert.ok(await closeSession.isVisible());
      assert.ok(await reset.isVisible());
      await sample("paged");
      await closeSession.click();
      assert.match(await workshop.getByRole("status").innerText(), /Session fictive fermée/);
      assert.ok(await closeSession.isDisabled());
      assert.equal(await samples.count(), 0);
      assert.equal(await result.innerText(), beforeClose);
      assert.equal(await committed.innerText(), beforeCloseJournal);
      await sample("closed");
      await submit.click();
      assert.match(await alert.innerText(), /Session fictive fermée/);
      assert.equal(await result.innerText(), beforeClose);
      assert.equal(await committed.innerText(), beforeCloseJournal);
      assert.equal(await label.inputValue(), "Troisième cloche");

      await reset.click();
      assert.match(await workshop.getByRole("status").innerText(), /réinitialisées/);
      assert.ok(await readEvents.isEnabled());
      assert.equal(await sampleNames.count(), 0);
      await sample("reset");
      await readEvents.click();
      await samples.getByText("Arrivée des voiliers", { exact: true }).waitFor();
      assert.equal(await result.innerText(), initialResult);
      assert.equal(await committed.getByRole("listitem").count(), 0);
      assert.equal(await timeKind.inputValue(), "unknown");
      assert.equal(await direction.inputValue(), "none");
      await timeKind.selectOption("exact");
      assert.equal(await calendar.inputValue(), "");
      assert.equal(await label.inputValue(), "");
      await timeKind.selectOption("approximate");
      assert.equal(await precision.inputValue(), "");
      assert.ok(await closeSession.isEnabled());
      await timeKind.selectOption("unknown");
      await submit.click();
      assert.equal(await alert.count(), 0);
      assert.match(await result.innerText(), /1 commande\(s\)/);
    }
    await caseRun("85-p3a-second-universe-has-no-historical-revision-leak", async () => {
      await withOfflineAudit(async () => {
        await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
        await page.getByRole("button", { name: "Ouvrir P3a — commandes fictives typées" }).click();
        const workshop = page.getByRole("region", {
          name: "P3a atelier de commandes de chronologie fictive",
        });
        const form = page.getByRole("form", { name: "Commande temporelle fictive" });
        assert.ok((await workshop.innerText()).includes("fiction-world-two"));
        const otherSamples = workshop.getByRole("region", { name: "Événements fictifs en lecture seule" });
        await otherSamples.getByRole("button", { name: "Lire les événements fictifs" }).click();
        await otherSamples.getByText("Traversée du col", { exact: true }).waitFor();
        assert.deepEqual(await otherSamples.getByRole("listitem").allTextContents(), ["Traversée du col"]);
        assert.equal(await otherSamples.getByRole("button", { name: "Page suivante" }).count(), 0);
        assert.equal(await form.getByRole("combobox", {
          name: /Révision narrative historique/,
        }).locator("option").count(), 1);
        await form.getByRole("button", { name: "Exécuter la commande fictive en mémoire" })
          .click();
        assert.ok((await workshop.getByRole("region", {
          name: "Résultat des commandes fictives",
        }).innerText()).includes("1 commande(s)"));
        assert.equal(await workshop.getByText("invented-rev-A").count(), 0);
      });
      console.log("M32_091_WORKSHOP_OFFLINE_NO_CONSOLE_PASS " + (staticMode ? "precompiled" : "vite"));
      console.log("M32_068_WORKSHOP_EVENT_PAGES_FIXTURE_PASS " + (staticMode ? "precompiled" : "vite"));
      console.log("M32_091_P3_COMMAND_JOURNAL_OFFLINE_NO_CONSOLE_PASS " +
        (staticMode ? "precompiled" : "vite"));
      // A second fictional universe stays isolated during staged review.
      await page.getByRole("button", { name: "Ouvrir P4a — revue humaine fictive" }).click();
      const review = page.getByRole("region", { name: "P4a revue humaine fictive isolée" });
      assert.ok((await review.innerText()).includes("fiction-world-two"));
      await review.getByRole("button", { name: "Prévisualiser sans modifier" }).click();
      const delta = review.getByRole("region", { name: "Différence fictive avant après" });
      assert.ok((await delta.innerText()).includes("Révisions source conservées : aucune"));
      assert.equal(await delta.getByText("invented-rev-A").count(), 0);
      await delta.getByRole("textbox", { name: "Motif humain de confirmation" })
        .fill("Deuxième univers fictif");
      await delta.getByRole("button", { name: "Confirmer en mémoire fictive uniquement" }).click();
      assert.ok((await review.innerText()).includes("confirmées en mémoire : 1"));
      const secondLog = review.getByRole("region", {
        name: "Journal des confirmations fictives en mémoire",
      });
      assert.equal(await secondLog.getByRole("listitem").count(), 1);
      assert.ok((await secondLog.innerText()).includes("Deuxième univers fictif"));
      assert.equal(await secondLog.getByText("invented-rev-A").count(), 0);
      // Corrupt cyclic fixture must not render a staged approval surface.
      await page.getByRole("button", { name: "Charger un cycle fictif invalide" }).click();
      assert.ok((await page.getByRole("alert").innerText()).includes("Cycle fictif refusé pour la revue P4a"));
      assert.equal(await page.getByRole("region", { name: "P4a revue humaine fictive isolée" }).count(), 0);
    });
    await caseRun("86-p3f-two-invented-novels-immutable-revision-witness", async () => {
      await page.getByRole("button", { name: "Revenir au premier univers fictif" }).click();
      await page.getByRole("button", {
        name: "Voir deux romans et leurs sources historiques fictives",
      }).click();
      const review = page.getByRole("region", {
        name: "Revue chronologique de deux romans fictifs",
      });
      const sources = review.getByRole("list", { name: "Sources historiques fictives des romans" });
      assert.equal(await sources.getByRole("listitem").count(), 2);
      const sourceText = await sources.innerText();
      for (const label of ["novel-1", "novel-2", "invented-rev-A",
        "invented-rev-B", "invented-rev-C", "invented-rev-D"]) {
        assert.ok(sourceText.includes(label), label);
      }
      assert.equal(await review.getByRole("heading", {
        name: "Assertions communes aux deux ancres (2)",
      }).count(), 1);
      assert.equal(await review.getByText("old-cross-novel").count(), 1);
      assert.equal(await review.getByText("new-cross-novel").count(), 1);
      assert.equal(await review.getByText("unchanged-unrelated").count(), 0);
      assert.equal(await review.getByRole("button", { name: /Confirmer|Enregistrer|Supprimer/ }).count(), 0);
      assert.ok((await review.innerText()).includes("aucune liaison Rust") === false);
      assert.ok((await review.innerText()).includes("sans liaison Rust"));
    });
    await caseRun("87-p3f-direct-directions-stay-distinct-for-two-novels", async () => {
      // caseRun reloads a NEW page before every case; enter this screen explicitly.
      await page.getByRole("button", {
        name: "Voir deux romans et leurs sources historiques fictives",
      }).click();
      const review = page.getByRole("region", { name: "Revue chronologique de deux romans fictifs" });
      await review.getByRole("button", { name: "Directions du premier roman" }).click();
      assert.equal(await review.getByRole("heading", { name: "Retirées depuis l’ancre (1)" }).count(), 1);
      assert.equal(await review.getByRole("heading", { name: "Ajoutées vers l’ancre (1)" }).count(), 1);
      assert.equal(await review.getByRole("heading", { name: "Retirées vers l’ancre (0)" }).count(), 1);
      await review.getByRole("button", { name: "Directions du second roman" }).click();
      assert.equal(await review.getByRole("heading", { name: "Retirées vers l’ancre (1)" }).count(), 1);
      assert.equal(await review.getByRole("heading", { name: "Ajoutées depuis l’ancre (1)" }).count(), 1);
      assert.equal(await review.getByRole("heading", { name: "Retirées depuis l’ancre (0)" }).count(), 1);
      await review.getByRole("button", { name: "Comparer les assertions communes" }).click();
      assert.equal(await review.getByRole("heading", {
        name: "Assertions communes aux deux ancres (2)",
      }).count(), 1);
      assert.equal(await review.getByRole("button", { name: "Comparer les assertions communes" })
        .getAttribute("aria-pressed"), "true");
    });
    await caseRun("88-p3f-foreign-and-cyclic-fixture-refused-without-source-leak", async () => {
      await page.getByRole("button", {
        name: "Voir deux romans et leurs sources historiques fictives",
      }).click();
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      assert.ok((await page.getByRole("alert").innerText())
        .includes("Revue inter-romans fictive refusée pour cet Univers"));
      assert.equal(await page.getByText("invented-rev-A").count(), 0);
      assert.equal(await page.getByRole("region", {
        name: "Revue chronologique de deux romans fictifs",
      }).count(), 0);
      await page.getByRole("button", { name: "Charger un cycle fictif invalide" }).click();
      assert.equal(await page.getByText("invented-rev-C").count(), 0);
      await page.getByRole("button", { name: "Revenir au premier univers fictif" }).click();
      const review = page.getByRole("region", { name: "Revue chronologique de deux romans fictifs" });
      assert.equal(await review.getByRole("heading", {
        name: "Assertions communes aux deux ancres (2)",
      }).count(), 1);
      assert.equal(await review.getByRole("button", { name: "Comparer les assertions communes" })
        .getAttribute("aria-pressed"), "true");
    });
    // P3ag — real Chromium interaction witnesses for unmounted fictional P3af UI.
    // Both dev and strict-CSP compiled copies execute this same suite on synthetic RAM.
    await caseRun("89-p3ag-two-explicit-pairs-changed-and-unchanged-then-ram-confirm", async () => {
      await page.getByRole("button", { name: "Préparer un lot de précédences humaines fictives" }).click();
      const lab=page.getByRole("region", { name: "Lot de précédences humaines fictives M3.2" });
      await lab.getByRole("combobox", { name: "Relation courante à révoquer" }).selectOption("human-bc");
      await lab.getByRole("textbox", { name: "Motif humain de révocation" })
        .fill("Retirer le lien humain B avant C");
      await lab.getByRole("button", { name: "Préparer cette révocation ou correction fictive" }).click();
      for(const [left,right] of [["A","C"],["A","B"]]) {
        await lab.getByRole("combobox", { name: "Première ancre à comparer" }).selectOption(left);
        await lab.getByRole("combobox", { name: "Seconde ancre à comparer" }).selectOption(right);
        await lab.getByRole("button", { name: /Ajouter cette paire aux comparaisons explicites/ }).click();
      }
      assert.ok((await lab.innerText()).includes("Paires choisies par l'auteur (2/8)"));
      await lab.getByRole("button", { name: "Vérifier toute la correction sans l'appliquer" }).click();
      const review=lab.getByRole("region", { name: "Impacts sur les paires choisies explicitement" });
      assert.equal(await review.getByRole("listitem").count(), 2);
      const output=await review.innerText();
      for(const piece of ["A / C","A / B","1 relations modifiées","1 témoins modifiés",
        "avant before, après incomparable","avant before, après before"]) {
        assert.ok(output.includes(piece), "Missing explicit multi-pair impact: "+piece);
      }
      await lab.getByRole("button", { name: "Confirmer explicitement toute la correction en mémoire" }).click();
      assert.equal(await review.count(),0);
      assert.ok((await lab.innerText()).includes("Aucune sauvegarde"));
      assert.equal(await page.getByText("Sauvegarde réussie").count(),0);
    });
    await caseRun("90-p3ag-reversed-duplicate-pair-refused-without-extra-selection", async () => {
      await page.getByRole("button", { name: "Préparer un lot de précédences humaines fictives" }).click();
      const lab=page.getByRole("region", { name: "Lot de précédences humaines fictives M3.2" });
      await lab.getByRole("combobox", { name: "Première ancre à comparer" }).selectOption("A");
      await lab.getByRole("combobox", { name: "Seconde ancre à comparer" }).selectOption("C");
      await lab.getByRole("button", { name: /Ajouter cette paire aux comparaisons explicites/ }).click();
      await lab.getByRole("combobox", { name: "Première ancre à comparer" }).selectOption("C");
      await lab.getByRole("combobox", { name: "Seconde ancre à comparer" }).selectOption("A");
      await lab.getByRole("button", { name: /Ajouter cette paire aux comparaisons explicites/ }).click();
      assert.ok((await lab.getByRole("alert").innerText()).includes("doublonnée"));
      assert.ok((await lab.innerText()).includes("Paires choisies par l'auteur (1/8)"));
      assert.equal(await lab.getByRole("button", { name: "Confirmer explicitement toute la correction en mémoire" }).count(),0);
    });
    await caseRun("91-p3ag-remove-selected-pair-invalidates-stale-repair-preview", async () => {
      await page.getByRole("button", { name: "Préparer un lot de précédences humaines fictives" }).click();
      const lab=page.getByRole("region", { name: "Lot de précédences humaines fictives M3.2" });
      await lab.getByRole("combobox", { name: "Relation courante à révoquer" }).selectOption("human-bc");
      await lab.getByRole("textbox", { name: "Motif humain de révocation" }).fill("Raison fictive");
      await lab.getByRole("button", { name: "Préparer cette révocation ou correction fictive" }).click();
      await lab.getByRole("combobox", { name: "Première ancre à comparer" }).selectOption("A");
      await lab.getByRole("combobox", { name: "Seconde ancre à comparer" }).selectOption("C");
      await lab.getByRole("button", { name: /Ajouter cette paire aux comparaisons explicites/ }).click();
      await lab.getByRole("button", { name: "Vérifier toute la correction sans l'appliquer" }).click();
      assert.equal(await lab.getByRole("region", { name: "Impacts sur les paires choisies explicitement" }).count(),1);
      assert.equal(await lab.getByRole("button", { name: "Confirmer explicitement toute la correction en mémoire" }).count(),1);
      await lab.getByRole("button", { name: "Retirer cette paire" }).click();
      assert.equal(await lab.getByRole("region", { name: "Impacts sur les paires choisies explicitement" }).count(),0);
      assert.equal(await lab.getByRole("button", { name: "Confirmer explicitement toute la correction en mémoire" }).count(),0);
    });
    await caseRun("92-p3ag-universe-switch-discards-fictional-pair-selection", async () => {
      await page.getByRole("button", { name: "Préparer un lot de précédences humaines fictives" }).click();
      const lab=page.getByRole("region", { name: "Lot de précédences humaines fictives M3.2" });
      await lab.getByRole("combobox", { name: "Première ancre à comparer" }).selectOption("A");
      await lab.getByRole("combobox", { name: "Seconde ancre à comparer" }).selectOption("C");
      await lab.getByRole("button", { name: /Ajouter cette paire aux comparaisons explicites/ }).click();
      await page.getByRole("button", { name: "Charger un autre univers fictif" }).click();
      assert.ok((await lab.innerText()).includes("fiction-world-two"));
      assert.ok((await lab.innerText()).includes("Paires choisies par l'auteur (0/8)"));
      const opts=await lab.getByRole("combobox", { name: "Première ancre à comparer" })
        .locator("option").allTextContents();
      assert.ok(opts.includes("K") && opts.includes("L"));
      assert.ok(!opts.includes("A") && !opts.includes("C"));
      assert.equal(await lab.getByRole("region", { name: "Impacts sur les paires choisies explicitement" }).count(),0);
    });

    // P3ai: REAL Chromium 93-97 on staged new fictional precedences.
    // No mounted App.tsx, original SQLite, Tauri IPC or external network.
    await caseRun("93-p3ai-new-relation-batch-selects-two-pair-impacts", async()=>{
      await page.getByRole("button", { name: "Préparer un lot de précédences humaines fictives" }).click();
      const lab=page.getByRole("region",{name:"Lot de précédences humaines fictives M3.2"});
      await lab.getByRole("combobox",{name:"Événement antérieur"}).selectOption("C");
      await lab.getByRole("combobox",{name:"Événement postérieur"}).selectOption("D");
      await lab.getByRole("textbox",{name:"Justification de l'ordre humain"})
        .fill("C avant D est déclaré explicitement");
      await lab.getByRole("button",{name:"Ajouter au lot fictif"}).click();
      for(const [left,right] of [["A","D"],["A","B"]]){
        await lab.getByRole("combobox",{name:"Première ancre du lot à comparer"}).selectOption(left);
        await lab.getByRole("combobox",{name:"Seconde ancre du lot à comparer"}).selectOption(right);
        await lab.getByRole("button",{name:"Ajouter cette paire au lot de créations fictives"}).click();
      }
      assert.ok((await lab.innerText()).includes("Paires du lot choisies (2/8)"));
      await lab.getByRole("button",{name:"Vérifier le lot complet sans l'appliquer"}).click();
      const section=lab.getByRole("region",{name:"Impact avant après des nouvelles relations fictives"});
      assert.equal(await section.getByRole("listitem").count(),2);
      const body=await section.innerText();
      for(const value of ["A / D","A / B","1 relations modifiées","1 témoins modifiés",
        "avant incomparable, après before","avant before, après before"]){
        assert.ok(body.includes(value),"Missing authored creation impact: "+value);
      }
      await lab.getByRole("button",{name:"Confirmer explicitement tout le lot en mémoire"}).click();
      assert.equal(await section.count(),0);
      assert.ok((await lab.innerText()).includes("Lot fictif appliqué en mémoire seulement."));
      assert.equal(await page.getByText("Sauvegarde réussie").count(),0);
    });
    await caseRun("94-p3ai-new-creation-cycle-is-refused-even-with-independent-pair", async()=>{
      await page.getByRole("button",{name:"Préparer un lot de précédences humaines fictives"}).click();
      const lab=page.getByRole("region",{name:"Lot de précédences humaines fictives M3.2"});
      await lab.getByRole("combobox",{name:"Événement antérieur"}).selectOption("C");
      await lab.getByRole("combobox",{name:"Événement postérieur"}).selectOption("A");
      await lab.getByRole("textbox",{name:"Justification de l'ordre humain"}).fill("Cycle interdit");
      await lab.getByRole("button",{name:"Ajouter au lot fictif"}).click();
      await lab.getByRole("combobox",{name:"Première ancre du lot à comparer"}).selectOption("D");
      await lab.getByRole("combobox",{name:"Seconde ancre du lot à comparer"}).selectOption("A");
      await lab.getByRole("button",{name:"Ajouter cette paire au lot de créations fictives"}).click();
      await lab.getByRole("button",{name:"Vérifier le lot complet sans l'appliquer"}).click();
      assert.ok((await lab.getByRole("alert").innerText()).toLowerCase().includes("cycle"));
      assert.equal(await lab.getByRole("region",{name:"Impact avant après des nouvelles relations fictives"}).count(),0);
      assert.equal(await lab.getByRole("button",{name:"Confirmer explicitement tout le lot en mémoire"}).count(),0);
    });
    await caseRun("95-p3ai-reversed-created-batch-pair-refused",async()=>{
      await page.getByRole("button",{name:"Préparer un lot de précédences humaines fictives"}).click();
      const lab=page.getByRole("region",{name:"Lot de précédences humaines fictives M3.2"});
      for(const [left,right] of [["A","D"],["D","A"]]){
        await lab.getByRole("combobox",{name:"Première ancre du lot à comparer"}).selectOption(left);
        await lab.getByRole("combobox",{name:"Seconde ancre du lot à comparer"}).selectOption(right);
        await lab.getByRole("button",{name:"Ajouter cette paire au lot de créations fictives"}).click();
      }
      assert.ok((await lab.getByRole("alert").innerText()).includes("doublonnée"));
      assert.ok((await lab.innerText()).includes("Paires du lot choisies (1/8)"));
      assert.equal(await lab.getByRole("button",{name:"Confirmer explicitement tout le lot en mémoire"}).count(),0);
    });
    await caseRun("96-p3ai-remove-batch-pair-invalidates-creation-preview",async()=>{
      await page.getByRole("button",{name:"Préparer un lot de précédences humaines fictives"}).click();
      const lab=page.getByRole("region",{name:"Lot de précédences humaines fictives M3.2"});
      await lab.getByRole("combobox",{name:"Événement antérieur"}).selectOption("C");
      await lab.getByRole("combobox",{name:"Événement postérieur"}).selectOption("D");
      await lab.getByRole("textbox",{name:"Justification de l'ordre humain"}).fill("Relation de test");
      await lab.getByRole("button",{name:"Ajouter au lot fictif"}).click();
      await lab.getByRole("combobox",{name:"Première ancre du lot à comparer"}).selectOption("A");
      await lab.getByRole("combobox",{name:"Seconde ancre du lot à comparer"}).selectOption("D");
      await lab.getByRole("button",{name:"Ajouter cette paire au lot de créations fictives"}).click();
      await lab.getByRole("button",{name:"Vérifier le lot complet sans l'appliquer"}).click();
      assert.equal(await lab.getByRole("region",{name:"Impact avant après des nouvelles relations fictives"}).count(),1);
      await lab.getByRole("button",{name:"Retirer la paire du lot"}).click();
      assert.equal(await lab.getByRole("region",{name:"Impact avant après des nouvelles relations fictives"}).count(),0);
      assert.equal(await lab.getByRole("button",{name:"Confirmer explicitement tout le lot en mémoire"}).count(),0);
    });
    await caseRun("97-p3ai-universe-switch-discards-staged-new-batch-pair",async()=>{
      await page.getByRole("button",{name:"Préparer un lot de précédences humaines fictives"}).click();
      const lab=page.getByRole("region",{name:"Lot de précédences humaines fictives M3.2"});
      await lab.getByRole("combobox",{name:"Première ancre du lot à comparer"}).selectOption("A");
      await lab.getByRole("combobox",{name:"Seconde ancre du lot à comparer"}).selectOption("D");
      await lab.getByRole("button",{name:"Ajouter cette paire au lot de créations fictives"}).click();
      await page.getByRole("button",{name:"Charger un autre univers fictif"}).click();
      assert.ok((await lab.innerText()).includes("fiction-world-two"));
      assert.ok((await lab.innerText()).includes("Paires du lot choisies (0/8)"));
      const options=await lab.getByRole("combobox",{name:"Première ancre du lot à comparer"})
        .locator("option").allTextContents();
      assert.ok(options.includes("K") && options.includes("L"));
      assert.ok(!options.includes("A") && !options.includes("D"));
    });
    await caseRun("98-p3aj-changing-date-kind-invalidates-stale-anchor-review",async()=>{
      await page.getByRole("button",{name:"Ouvrir l'atelier manuel fictif"}).click();
      const lab=page.getByRole("region",{name:"Atelier manuel M3.2 exclusivement fictif"});
      await lab.getByRole("combobox",{name:"Correction : remplacer une ancre active"})
        .selectOption("D");
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await lab.getByRole("button",{name:"Prévisualiser la correction sans l'appliquer"}).click();
      assert.equal(await lab.getByRole("status",{name:"Avant après correction d'ancre fictive"}).count(),1);
      await lab.getByRole("combobox",{name:"Type de date"}).selectOption("exact");
      assert.equal(await lab.getByRole("status",{name:"Avant après correction d'ancre fictive"}).count(),0);
      assert.equal(await lab.getByRole("button",
        {name:"Confirmer la correction fictive en RAM"}).count(),0);
    });
    await caseRun("99-p3am-explicit-fictional-source-detach-reviews-before-confirm",async()=>{
      await page.getByRole("button",{name:"Ouvrir l'atelier manuel fictif"}).click();
      const lab=page.getByRole("region",{name:"Atelier manuel M3.2 exclusivement fictif"});
      const detach=lab.getByRole("checkbox",
        {name:"Détacher explicitement la source historique de la version proposée"});
      assert.equal(await detach.isDisabled(),true);
      await lab.getByRole("combobox",{name:"Correction : remplacer une ancre active"})
        .selectOption("D");
      assert.equal(await detach.isEnabled(),true);
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await lab.getByRole("button",{name:"Prévisualiser la correction sans l'appliquer"}).click();
      assert.equal(await lab.getByRole("status",
        {name:"Avant après correction d'ancre fictive"}).count(),1);
      await detach.check();
      assert.equal(await lab.getByRole("status",
        {name:"Avant après correction d'ancre fictive"}).count(),0);
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await lab.getByRole("button",{name:"Prévisualiser la correction sans l'appliquer"}).click();
      const review=lab.getByRole("status",
        {name:"Avant après correction d'ancre fictive"});
      assert.ok((await review.innerText()).includes("source envisagée"));
      await review.getByRole("button",
        {name:"Confirmer la correction fictive en RAM"}).click();
      assert.equal(await review.count(),0);
      assert.ok((await lab.innerText()).includes("aucune sauvegarde"));
    });
    await caseRun("100-p3an-selecting-scene-cancels-source-detach",async()=>{
      await page.getByRole("button",{name:"Ouvrir l'atelier manuel fictif"}).click();
      const lab=page.getByRole("region",{name:"Atelier manuel M3.2 exclusivement fictif"});
      await lab.getByRole("combobox",{name:"Correction : remplacer une ancre active"})
        .selectOption("D");
      const detach=lab.getByRole("checkbox",
        {name:"Détacher explicitement la source historique de la version proposée"});
      await detach.check();
      assert.equal(await detach.isChecked(),true);
      await lab.getByRole("combobox",{name:"Scène inventée à citer (facultatif)"})
        .selectOption("s1");
      assert.equal(await detach.isChecked(),false);
      await lab.getByRole("combobox",{name:"Révision exacte et immuable de cette scène"})
        .selectOption("invented-rev-B");
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await lab.getByRole("button",{name:"Prévisualiser la correction sans l'appliquer"}).click();
      const reviewed=lab.getByRole("status",{name:"Avant après correction d'ancre fictive"});
      assert.ok((await reviewed.innerText()).includes("invented-rev-B"));
    });
    await caseRun("101-p3an-detaching-clears-new-scene-and-immutable-revision",async()=>{
      await page.getByRole("button",{name:"Ouvrir l'atelier manuel fictif"}).click();
      const lab=page.getByRole("region",{name:"Atelier manuel M3.2 exclusivement fictif"});
      const scene=lab.getByRole("combobox",{name:"Scène inventée à citer (facultatif)"});
      await scene.selectOption("s2");
      await lab.getByRole("combobox",{name:"Révision exacte et immuable de cette scène"})
        .selectOption("invented-rev-C");
      await lab.getByRole("combobox",{name:"Correction : remplacer une ancre active"})
        .selectOption("D");
      const detach=lab.getByRole("checkbox",
        {name:"Détacher explicitement la source historique de la version proposée"});
      await detach.check();
      assert.equal(await scene.inputValue(),"");
      assert.equal(await lab.getByRole("combobox",
        {name:"Révision exacte et immuable de cette scène"}).count(),0);
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await lab.getByRole("button",{name:"Prévisualiser la correction sans l'appliquer"}).click();
      const reviewed=lab.getByRole("status",{name:"Avant après correction d'ancre fictive"});
      assert.ok((await reviewed.innerText()).includes("source envisagée"));
      assert.ok(!(await reviewed.innerText()).includes("invented-rev-C"));
      await reviewed.getByRole("button",{name:"Confirmer la correction fictive en RAM"}).click();
      assert.ok((await lab.innerText()).includes("aucune sauvegarde"));
    });

    await caseRun("102-p3ao-provenance-review-invalidates-old-preview",async()=>{
      await page.getByRole("button",{name:"Ouvrir l'atelier manuel fictif"}).click();
      const lab=page.getByRole("region",{name:"Atelier manuel M3.2 exclusivement fictif"});
      await lab.getByRole("combobox",{name:"Correction : remplacer une ancre active"})
        .selectOption("D");
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await lab.getByRole("button",{name:"Prévisualiser la correction sans l'appliquer"}).click();
      const reviewed=lab.getByRole("status",{name:"Avant après correction d'ancre fictive"});
      const first=await reviewed.getByText("Décision de provenance :", {exact:false}).innerText();
      await lab.getByRole("combobox",{name:"Scène inventée à citer (facultatif)"})
        .selectOption("s2");
      await lab.getByRole("combobox",{name:"Révision exacte et immuable de cette scène"})
        .selectOption("invented-rev-C");
      assert.equal(await reviewed.count(),0);
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await lab.getByRole("button",{name:"Prévisualiser la correction sans l'appliquer"}).click();
      const next=await reviewed.getByText("Décision de provenance :", {exact:false}).innerText();
      assert.ok(next.includes("provenance"));
      assert.notEqual(next,first);
      assert.ok((await reviewed.innerText()).includes("aucune"));
    });

    await caseRun("103-p3ap-changing-anchor-target-clears-proposed-source-and-review",async()=>{
      await page.getByRole("button",{name:"Ouvrir l'atelier manuel fictif"}).click();
      const lab=page.getByRole("region",{name:"Atelier manuel M3.2 exclusivement fictif"});
      const target=lab.getByRole("combobox",{name:"Correction : remplacer une ancre active"});
      const scene=lab.getByRole("combobox",{name:"Scène inventée à citer (facultatif)"});
      const preview=lab.getByRole("button",{name:"Prévisualiser la correction sans l'appliquer"});
      const reviewed=lab.getByRole("status",{name:"Avant après correction d'ancre fictive"});
      await target.selectOption("D");
      await scene.selectOption("s1");
      const revision=lab.getByRole("combobox",{name:"Révision exacte et immuable de cette scène"});
      await revision.selectOption("invented-rev-B");
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await preview.click();
      assert.ok((await reviewed.innerText()).includes("invented-rev-B"));
      await target.selectOption("C");
      assert.equal(await scene.inputValue(),"");
      assert.equal(await revision.count(),0);
      assert.equal(await reviewed.count(),0);
      // C has active fictional precedences: its correction correctly remains
      // blocked. Return to D to prove the prior source was not silently reused.
      await target.selectOption("D");
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await preview.click();
      assert.equal(await reviewed.count(),1);
      assert.ok(!(await reviewed.innerText()).includes("invented-rev-B"));
      assert.ok((await lab.innerText()).includes("Aucune version historique n'est modifiée"));
    });
    await caseRun("104-p3aq-confirmed-fictional-correction-clears-stale-controls",async()=>{
      await page.getByRole("button",{name:"Ouvrir l'atelier manuel fictif"}).click();
      const lab=page.getByRole("region",{name:"Atelier manuel M3.2 exclusivement fictif"});
      const target=lab.getByRole("combobox",{name:"Correction : remplacer une ancre active"});
      const scene=lab.getByRole("combobox",{name:"Scène inventée à citer (facultatif)"});
      const preview=lab.getByRole("button",{name:"Prévisualiser la correction sans l'appliquer"});
      await target.selectOption("D");
      await scene.selectOption("s1");
      const revision=lab.getByRole("combobox",{name:"Révision exacte et immuable de cette scène"});
      await revision.selectOption("invented-rev-B");
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await preview.click();
      const reviewed=lab.getByRole("status",{name:"Avant après correction d'ancre fictive"});
      assert.ok((await reviewed.innerText()).includes("invented-rev-B"));
      await reviewed.getByRole("button",{name:"Confirmer la correction fictive en RAM"}).click();
      assert.equal(await target.inputValue(),"");
      assert.equal(await scene.inputValue(),"");
      assert.equal(await revision.count(),0);
      assert.equal(await reviewed.count(),0);
      assert.equal(await preview.isDisabled(),true);
      assert.equal(await lab.getByRole("checkbox",
        {name:"Détacher explicitement la source historique de la version proposée"}).isDisabled(),true);
      const journal=lab.getByRole("region",{name:"Journal des modifications fictives"});
      assert.ok((await journal.innerText()).includes("anchor_superseded"));
      assert.ok((await lab.innerText()).includes("Correction fictive confirmée en mémoire ; aucune sauvegarde"));
    });
    await caseRun("105-p3ar-refused-action-invalidates-fictitious-anchor-review",async()=>{
      await page.getByRole("button",{name:"Ouvrir l'atelier manuel fictif"}).click();
      const lab=page.getByRole("region",{name:"Atelier manuel M3.2 exclusivement fictif"});
      const target=lab.getByRole("combobox",{name:"Correction : remplacer une ancre active"});
      const preview=lab.getByRole("button",{name:"Prévisualiser la correction sans l'appliquer"});
      const reviewed=lab.getByRole("status",{name:"Avant après correction d'ancre fictive"});
      await target.selectOption("D");
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await preview.click();
      assert.equal(await reviewed.count(),1);
      const journal=lab.getByRole("region",{name:"Journal des modifications fictives"});
      const auditBefore=await journal.innerText();
      // No before/after selection or reason: the independent fictive edge
      // action must fail closed without changing the RAM baseline.
      await lab.getByRole("button",{name:"Ajouter avant/après"}).click();
      assert.equal(await journal.innerText(),auditBefore);
      assert.equal(await reviewed.count(),0);
      assert.equal(await lab.getByRole("button",
        {name:"Confirmer la correction fictive en RAM"}).count(),0);
      assert.equal(await target.inputValue(),"D");
      assert.equal(await lab.getByRole("alert").count(),1);
      await lab.getByRole("textbox",{name:"Motif humain du remplacement fictif"}).fill("Motif de correction inventé");
      await preview.click();
      assert.equal(await reviewed.count(),1);
      assert.equal(await lab.getByRole("alert").count(),0);
      assert.ok((await lab.innerText()).includes(
        "Prévisualisation fictive seulement ; aucune correction appliquée."));
      assert.ok(!(await lab.innerText()).includes("Sauvegarde réussie"));
    });
    await caseRun("106-p3as-show-authored-correction-blockers-before-explicit-revocation",async()=>{
      await page.getByRole("button",{name:"Ouvrir l'atelier manuel fictif"}).click();
      const lab=page.getByRole("region",{name:"Atelier manuel M3.2 exclusivement fictif"});
      const correction=lab.getByRole("status",{name:"Vérification de correction fictive"});
      const blockers=lab.getByRole("status",
        {name:"Relations humaines actives empêchant la correction"});
      await lab.getByRole("combobox",{name:"Correction : remplacer une ancre active"})
        .selectOption("A");
      assert.equal(await blockers.count(),1);
      assert.ok((await blockers.innerText()).includes("human-ab"));
      assert.ok((await blockers.innerText()).includes("A"));
      assert.ok((await blockers.innerText()).includes("B"));
      assert.ok((await blockers.innerText()).includes("aucune révocation automatique"));
      assert.ok((await correction.innerText()).includes("révoquer explicitement"));
      const audit=lab.getByRole("region",{name:"Journal des modifications fictives"});
      const before=await audit.innerText();
      await lab.getByRole("combobox",{name:"Relation à révoquer (historique conservé)"})
        .selectOption("human-ab");
      assert.equal(await audit.innerText(),before);
      await lab.getByRole("textbox",{name:"Justification de révocation fictive"})
        .fill("Décision de révocation fictive explicite");
      await lab.getByRole("button",{name:"Révoquer explicitement"}).click();
      assert.equal(await blockers.count(),0);
      assert.ok((await correction.innerText()).includes("Correction possible"));
      assert.ok((await audit.innerText()).includes("precedence_revoked"));
      assert.ok((await lab.innerText()).includes("aucune sauvegarde") ||
        (await lab.innerText()).includes("simulation sans sauvegarde"));
    });
    await caseRun("107-p3at-stage-only-and-require-revocation-reason",async()=>{
      await page.getByRole("button",{name:"Ouvrir l'atelier manuel fictif"}).click();
      const lab=page.getByRole("region",{name:"Atelier manuel M3.2 exclusivement fictif"});
      await lab.getByRole("combobox",{name:"Correction : remplacer une ancre active"}).selectOption("A");
      const blockers=lab.getByRole("status",
        {name:"Relations humaines actives empêchant la correction"});
      const audit=lab.getByRole("region",{name:"Journal des modifications fictives"});
      const auditBefore=await audit.innerText();
      await lab.getByRole("textbox",{name:"Justification humaine fictive"})
        .fill("Motif ancien réservé à la création");
      await blockers.getByRole("button",
        {name:"Préparer la révocation de human-ab (sans l'appliquer)"}).click();
      assert.equal(await lab.getByRole("combobox",
        {name:"Relation à révoquer (historique conservé)"}).inputValue(),"human-ab");
      const why=lab.getByRole("textbox",{name:"Justification de révocation fictive"});
      assert.equal(await why.inputValue(),"");
      assert.equal(await audit.innerText(),auditBefore);
      assert.equal(await blockers.count(),1);
      await lab.getByRole("button",{name:"Révoquer explicitement"}).click();
      assert.equal(await lab.getByRole("alert").count(),1);
      assert.equal(await audit.innerText(),auditBefore);
      await why.fill("Motif humain distinct, explicitement saisi");
      await lab.getByRole("button",{name:"Révoquer explicitement"}).click();
      assert.equal(await blockers.count(),0);
      assert.ok((await audit.innerText()).includes("precedence_revoked"));
      assert.equal(await why.inputValue(),"");
      assert.ok((await lab.innerText()).includes("simulation sans sauvegarde"));
    });
    await caseRun("108-p3aw-restaging-requires-a-fresh-human-reason",async()=>{
      await page.getByRole("button",{name:"Ouvrir P4a — revue humaine fictive"}).click();
      const review=page.getByRole("region",{name:"P4a revue humaine fictive isolée"});
      const stage=review.getByRole("button",{name:"Prévisualiser sans modifier"});
      await stage.click();
      const approval=review.getByRole("textbox",{name:"Motif humain de confirmation"});
      await approval.fill("Motif ancien à ne jamais réutiliser");
      await stage.click();
      assert.equal(await approval.inputValue(),"",
        "Restaging silently retained an earlier human confirmation reason");
      await review.getByRole("button",{name:"Confirmer en mémoire fictive uniquement"}).click();
      assert.ok((await review.getByRole("status").innerText())
        .includes("confirmation humaine motivée obligatoire"));
      assert.ok((await review.innerText()).includes("confirmées en mémoire : 0"));
      await approval.fill("Motif nouveau pour cette proposition fictive");
      await review.getByRole("button",{name:"Confirmer en mémoire fictive uniquement"}).click();
      assert.ok((await review.innerText()).includes("confirmées en mémoire : 1"));
      const journal=review.getByRole("region",{name:"Journal des confirmations fictives en mémoire"});
      assert.equal(await journal.getByRole("listitem").count(),1);
      assert.ok((await journal.innerText()).includes("Motif nouveau pour cette proposition fictive"));
      assert.ok(!(await journal.innerText()).includes("Motif ancien"));
      const chooser=review.getByRole("combobox",{name:"Commande fictive à réviser"});
      await chooser.selectOption("alternate");
      await stage.click();
      await approval.fill("Motif réservé à une autre prévisualisation");
      await stage.click();
      assert.equal(await approval.inputValue(),"");
      assert.equal(await journal.getByRole("listitem").count(),1);
      assert.ok((await review.innerText()).includes("ni signature, ni sauvegarde"));
    });
    await caseRun("109-fictional-event-revisions-match-explicit-active-anchor",async()=>{
      await openEventForm();
      const form=eventForm();
      const anchor=form.getByRole("combobox",{name:"Ancre temporelle explicitement choisie"});
      const revision=form.getByRole("combobox",{name:"Révision historique explicitement choisie"});
      assert.equal(await revision.isDisabled(),true);
      assert.equal(await revision.inputValue(),"");
      await anchor.selectOption("A");
      assert.equal(await revision.isDisabled(),false);
      assert.deepEqual(await revision.locator("option").evaluateAll(options =>
        options.map(option => option.getAttribute("value"))),["","invented-rev-A"]);
      assert.equal(await revision.inputValue(),"");
      await form.getByRole("textbox",{name:"Titre de l'événement (obligatoire)"})
        .fill("Événement sourcé explicitement");
      await form.getByRole("button",{name:"Créer en mémoire"}).click();
      assert.equal(await eventRegion().getByRole("alert").count(),1);
      assert.ok((await eventRegion().innerText()).includes("Événements courants (0)"));
      await revision.selectOption("invented-rev-A");
      await anchor.selectOption("B");
      assert.equal(await revision.isDisabled(),true);
      assert.equal(await revision.inputValue(),"");
      await anchor.selectOption("A");
      assert.equal(await revision.inputValue(),"");
      await revision.selectOption("invented-rev-A");
      await form.getByRole("button",{name:"Créer en mémoire"}).click();
      assert.ok((await eventRegion().innerText()).includes("Événements courants (1)"));
      assert.ok((await eventRegion().getByRole("status").innerText()).includes("Aucune sauvegarde"));
    });
    await caseRun("110-fictional-event-history-readable-after-withdrawal",async()=>{
      await openEventForm();
      const form=eventForm();
      await form.getByRole("textbox",{name:"Titre de l'événement (obligatoire)"})
        .fill("Première version inventée");
      await form.getByRole("combobox",{name:"Ancre temporelle explicitement choisie"})
        .selectOption("A");
      await form.getByRole("combobox",{name:"Révision historique explicitement choisie"})
        .selectOption("invented-rev-A");
      await form.getByRole("button",{name:"Créer en mémoire"}).click();
      await amendLive("Version corrigée inventée");
      const detail=eventRegion().getByRole("region",{
        name:"Historique détaillé des événements fictifs",
      });
      const list=detail.getByRole("list",{name:"Versions historiques fictives"});
      assert.equal(await list.count(),0,"Historical content appeared without explicit choice");
      const picker=detail.getByRole("combobox",{name:"Événement fictif à examiner"});
      await picker.selectOption("fiction-world-one-event-0001");
      assert.equal(await list.getByRole("listitem").count(),2);
      assert.ok((await list.innerText()).includes("Première version inventée"));
      assert.ok((await list.innerText()).includes("Version corrigée inventée"));
      assert.ok((await list.innerText()).includes("invented-rev-A"));
      assert.ok((await list.innerText()).includes("Correction humaine inventée"));
      assert.ok((await list.innerText()).includes("Écart : title"));
      await eventRegion().getByRole("button",{name:/Corriger ou retirer/}).click();
      await form.getByRole("textbox",{name:"Justification de correction ou de retrait"})
        .fill("Retrait explicite et motivé en RAM");
      await form.getByRole("button",{name:"Retirer en conservant l'historique"}).click();
      assert.ok((await eventRegion().innerText()).includes("Événements courants (0)"));
      assert.equal(await picker.inputValue(),"fiction-world-one-event-0001");
      assert.equal(await list.getByRole("listitem").count(),3);
      assert.ok((await list.innerText()).includes("withdrawn"));
      assert.ok((await list.innerText()).includes("Retrait explicite et motivé en RAM"));
      assert.ok((await detail.innerText()).includes("aucune restauration"));
      // A read-only reset control is allowed alongside the two pagination
      // controls; no recovery, restoration or mutation button is admitted.
      assert.deepEqual((await detail.getByRole("button").allTextContents())
        .map(text => text.trim()),[
          "Réinitialiser les filtres historiques fictifs",
          "Page précédente","Page suivante",
        ]);
      assert.equal(await list.getByRole("button").count(),0);
      assert.equal(await detail.getByRole("button",{name:"Page précédente"}).isDisabled(),true);
      assert.equal(await detail.getByRole("button",{name:"Page suivante"}).isDisabled(),true);
      // P3bh: exercise the real Chromium click, not only its SSR presence.
      const idFilter=detail.getByRole("searchbox",{
        name:"Rechercher un identifiant d'événement fictif",
      });
      const sourceFilter=detail.getByRole("searchbox",{
        name:"Filtrer par ID exact de révision source fictive",
      });
      const anchorFilter=detail.getByRole("combobox",{
        name:"Filtrer par ID exact d'ancre historique fictive",
      });
      const statusFilter=detail.getByRole("combobox",{
        name:"Filtrer l'historique par statut",
      });
      const temporalKind=detail.getByRole("combobox",{
        name:"Filtrer par type temporel historique fictif",
      });
      assert.deepEqual(await temporalKind.locator("option").evaluateAll(options =>
        options.map(option=>option.value)),
        ["","exact","approximate","relative","unknown"]);
      await temporalKind.selectOption("exact");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      await temporalKind.selectOption("unknown");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      // P3bl: explicit link state is distinct from a real unknown-time anchor.
      const link=detail.getByRole("combobox",{
        name:"Filtrer par présence d'ancre historique fictive",
      });
      assert.deepEqual(await link.locator("option").evaluateAll(options =>
        options.map(option=>option.value)),["","linked","unlinked"]);
      assert.equal(await link.inputValue(),"");
      await link.selectOption("linked");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      await link.selectOption("unlinked");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      // P3bm: source linkage is distinct from an anchor linkage.
      const sourceLink=detail.getByRole("combobox",{
        name:"Filtrer par présence de révision source historique fictive",
      });
      assert.deepEqual(await sourceLink.locator("option").evaluateAll(options=>
        options.map(option=>option.value)),["","linked","unlinked"]);
      await sourceLink.selectOption("linked");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      await sourceLink.selectOption("unlinked");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      // P3bo: explicit changed-field inspection remains ID-only until picker.
      const fieldChange=detail.getByRole("combobox",{
        name:"Filtrer par champ modifié entre versions historiques fictives",
      });
      assert.deepEqual(await fieldChange.locator("option").evaluateAll(options=>
        options.map(option=>option.value)),["","title","note","anchor_id","source_revision_id","event_type","fictional_hour"]);
      await fieldChange.selectOption("note");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      await fieldChange.selectOption("source_revision_id");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      await idFilter.fill("aucun-evenement-correspondant");
      await sourceFilter.fill("aucune-revision-correspondante");
      await anchorFilter.selectOption("A");
      await statusFilter.selectOption("withdrawn");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      // P3bi: real Chromium bounded page-size selection is always read-only.
      const size=detail.getByRole("combobox",{
        name:"Identifiants fictifs par page",
      });
      assert.deepEqual(await size.locator("option").evaluateAll(options =>
        options.map(option => option.value)),["5","10","20"]);
      assert.equal(await size.inputValue(),"10");
      await size.selectOption("5");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      await size.selectOption("20");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      const order=detail.getByRole("combobox",{
        name:"Ordre d'ajout des identifiants fictifs",
      });
      assert.deepEqual(await order.locator("option").evaluateAll(options =>
        options.map(option=>option.value)),["insertion","reverse-insertion"]);
      assert.equal(await order.inputValue(),"insertion");
      await order.selectOption("reverse-insertion");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      assert.ok((await detail.innerText()).includes("jamais l'ordre du monde"));
      await detail.getByRole("button",{
        name:"Réinitialiser les filtres historiques fictifs",
      }).click();
      assert.equal(await order.inputValue(),"insertion");
      assert.equal(await size.inputValue(),"10");
      assert.equal(await idFilter.inputValue(),"");
      assert.equal(await sourceFilter.inputValue(),"");
      assert.equal(await anchorFilter.inputValue(),"");
      assert.equal(await statusFilter.inputValue(),"all");
      assert.equal(await temporalKind.inputValue(),"");
      assert.equal(await link.inputValue(),"");
      assert.equal(await sourceLink.inputValue(),"");
      assert.equal(await fieldChange.inputValue(),"");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0,"History must stay hidden until explicitly selected");
      assert.ok((await detail.innerText()).includes("1 identifiants fictifs trouvés."));
      // M32-071: exact invented character metadata, never text inference.
      const characterFilter=detail.getByRole("combobox",{name:"Filtrer par personnage de révision source fictive"});
      assert.deepEqual(await characterFilter.locator("option").evaluateAll(options=>options.map(o=>o.value)),
        ["","fiction-character-A","fiction-character-B","fiction-character-C"]);
      await characterFilter.selectOption("fiction-character-B");
      assert.equal(await picker.locator("option").count(),1);
      assert.equal(await list.count(),0);
      await characterFilter.selectOption("fiction-character-A");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      assert.equal(await picker.locator("option").count(),2);
      await picker.selectOption("fiction-world-one-event-0001");
      assert.ok((await list.innerText()).includes("Personnages de la révision source fictive : fiction-character-A"));
      for(const row of await list.getByRole("listitem").all()){
        const historical=await row.innerText();
        for(const marker of ["Univers historique fictif : fiction-world-one","Roman source historique : novel-1",
          "Scène source historique : s1","Libellé de révision source : Ancienne rédaction A",
          "Type temporel historique fictif : exact","Calendrier historique fictif : Calendrier des marées",
          "Date fictive historique : Troisième cloche","Estimation historique fictive : aucune"])
          assert.ok(historical.includes(marker), "Missing exact history provenance: "+marker);
      }
      await detail.getByRole("button",{name:"Réinitialiser les filtres historiques fictifs"}).click();
      assert.equal(await characterFilter.inputValue(),"");
      assert.equal(await list.count(),0);
      // P3bp: exact historical version filtering in real Chromium, ID-only.
      const exactVersion=detail.getByRole("combobox",{
        name:"Filtrer par numéro exact de version historique fictive",
      });
      assert.deepEqual(await exactVersion.locator("option").evaluateAll(options=>
        options.map(option=>option.value)),["0","1","2","3"]);
      assert.equal(await exactVersion.inputValue(),"0");
      await exactVersion.selectOption("2");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      await exactVersion.selectOption("3");
      assert.equal(await picker.inputValue(),"");
      assert.equal(await list.count(),0);
      // P3bq / M32-075: navigate real Chromium keyboard focus and require
      // explicit selection to reveal historical text; reset restores secrecy.
      await idFilter.focus();
      assert.equal(await idFilter.evaluate(el => el === document.activeElement), true);
      await page.keyboard.press("Tab");
      assert.equal(await sourceFilter.evaluate(el => el === document.activeElement), true);
      // M32-075: inspect computed keyboard focus and the actual live count.
      const focus = await sourceFilter.evaluate(el => {
        const style = getComputedStyle(el);
        return { visible: el.matches(":focus-visible"), kind: style.outlineStyle,
          width: parseFloat(style.outlineWidth) };
      });
      assert.equal(focus.visible, true);
      assert.equal(focus.kind, "solid");
      assert.ok(focus.width >= 3);
      const reset = detail.getByRole("button",{name:"Réinitialiser les filtres historiques fictifs"});
      for (const control of [idFilter, sourceFilter, picker, reset]) {
        assert.ok(await control.evaluate(el => el.getBoundingClientRect().height >= 44));
      }
      const resultCount = detail.getByRole("note").filter({hasText:/identifiants fictifs trouvés/});
      assert.equal(await resultCount.count(),1);
      assert.equal(await resultCount.getAttribute("aria-live"),"polite");
      assert.ok((await resultCount.innerText()).includes("1 identifiants fictifs trouvés"));
      await sourceFilter.fill("aucune-revision-correspondante");
      assert.ok((await resultCount.innerText()).includes("0 identifiants fictifs trouvés"));
      assert.equal(await sourceFilter.evaluate(el => el === document.activeElement), true);
      assert.equal(await list.count(),0);
      await sourceFilter.fill("");
      assert.ok((await resultCount.innerText()).includes("1 identifiants fictifs trouvés"));
      assert.equal(await sourceFilter.evaluate(el => el === document.activeElement), true);
      assert.equal(await list.count(),0);
      console.log("M32_075_HISTORY_ACCESSIBILITY_PASS: focus, target height, live count, no implicit inspection");
      await picker.focus();
      await picker.press("ArrowDown");
      await picker.press("Enter");
      assert.equal(await picker.inputValue(), "fiction-world-one-event-0001");
      assert.equal(await list.getByRole("listitem").count(), 3);
      await detail.getByRole("button", {
        name: "Réinitialiser les filtres historiques fictifs",
      }).focus();
      await page.keyboard.press("Enter");
      assert.equal(await picker.inputValue(), "");
      assert.equal(await list.count(), 0,
        "Keyboard reset must hide inspected fictional history");
      assert.equal(await exactVersion.inputValue(),"0");
      assert.equal(await idFilter.inputValue(), "");
      assert.equal(await sourceFilter.inputValue(), "");
      assert.ok((await eventRegion().innerText()).includes("Événements courants (0)"));
      assert.equal(await detail.getByRole("button",{name:/restaurer|réactiver/i}).count(),0);
    });
    await caseRun("111-fictional-event-history-escaped-and-universe-isolated",async()=>{
      await openEventForm();
      await createInventedEvent("<script>window.__fictionInjected=1</script>");
      const detail=eventRegion().getByRole("region",{
        name:"Historique détaillé des événements fictifs",
      });
      await detail.getByRole("combobox",{name:"Événement fictif à examiner"})
        .selectOption("fiction-world-one-event-0001");
      assert.ok((await detail.innerText()).includes("<script>window.__fictionInjected=1</script>"));
      assert.equal(await detail.locator("script").count(),0);
      assert.equal(await page.evaluate(()=>Boolean(window.__fictionInjected)),false);
      // M32-075: already loaded fictional RAM history only, browser offline.
      await withOfflineAudit(async () => {
        const picker = detail.getByRole("combobox",{name:"Événement fictif à examiner"});
        const reset = detail.getByRole("button",{name:"Réinitialiser les filtres historiques fictifs"});
        await reset.focus();
        await page.keyboard.press("Enter");
        assert.equal(await picker.inputValue(),"");
        assert.equal(await detail.getByRole("list",{name:"Versions historiques fictives"}).count(),0);
        await picker.focus();
        await picker.press("ArrowDown");
        await picker.press("Enter");
        assert.equal(await picker.inputValue(),"fiction-world-one-event-0001");
        assert.ok((await detail.innerText()).includes("<script>window.__fictionInjected=1</script>"));
        assert.equal(await detail.locator("script").count(),0);
        assert.equal(await page.evaluate(()=>Boolean(window.__fictionInjected)),false);
      });
      console.log("M32_075_OFFLINE_HISTORY_KEYBOARD_PASS: loaded fictional RAM only");
      await page.getByRole("button",{name:"Charger un autre univers fictif"}).click();
      const other=eventRegion().getByRole("region",{
        name:"Historique détaillé des événements fictifs",
      });
      assert.equal(await other.getByRole("combobox",{
        name:"Événement fictif à examiner",
      }).inputValue(),"");
      assert.equal(await other.getByRole("list",{name:"Versions historiques fictives"}).count(),0);
      assert.ok(!(await other.innerText()).includes("fiction-world-one-event-0001"));
    });
    // M32-086: only inspect named processes on the disposable Windows runner.
    // No service request, process launch of Ollama, shutdown or operator probe.
    function checkOllamaAbsent() {
      if (!hostedWindows) return;
      const observed = spawnSync("pwsh.exe", ["-NoLogo", "-NoProfile", "-NonInteractive", "-Command",
        "$ErrorActionPreference = 'Stop'; " +
        "foreach ($name in 'ollama','ollama app','ollama_llama_server') { " +
        "if ([System.Diagnostics.Process]::GetProcessesByName($name).Length -ne 0) { exit 1 } }; " +
        "Write-Output 'ABSENT'"],
        { windowsHide: true, shell: false, timeout: 10000, encoding: "utf8" });
      assert.equal(observed.status, 0, "STOP M32-086: Ollama running or observation unavailable");
      assert.equal(observed.stdout.trim(), "ABSENT", "STOP M32-086: missing process evidence");
    }

    // The test shell is already loaded. Disconnect before opening the workshop.
    async function offlineManualJourney(action) {
      checkOllamaAbsent();
      await withOfflineAudit(async () => {
        await action();
        // Keep the second observation inside the offline window.
        checkOllamaAbsent();
      });
      if (hostedWindows) {
        console.log("M32_086_OFFLINE_MANUAL_JOURNEY_PASS: " + (staticMode ? "precompiled" : "vite") +
          " loaded fixture, no HTTP/WebSocket or connect-src rejection, Ollama absent before and after");
      }
    }
    await caseRun("112-m32070-manual-calendar-dated-event-correction", () => offlineManualJourney(async () => {
      await openEventForm();
      const region = eventRegion(), form = eventForm();
      const preparation = region.getByRole("button",{name:"Préparer un calendrier et une ancre fictifs"});
      await preparation.click();
      const panel = region.getByRole("group",{name:"Préparation temporelle manuelle sans IA"});
      const name = panel.getByRole("textbox",{name:"Nom du calendrier à créer"});
      const add = panel.getByRole("button",{name:"Créer le calendrier fictif"});
      const calendar = panel.getByRole("combobox",{name:"Calendrier créé explicitement choisi"});
      const addAnchor = panel.getByRole("button",{name:"Créer l'ancre datée en mémoire"});
      const anchor = form.getByRole("combobox",{name:"Ancre temporelle explicitement choisie"});
      const source = form.getByRole("combobox",{name:"Révision historique explicitement choisie"});
      const originalAnchorCount = await anchor.locator("option").count();
      await add.click();
      assert.ok((await panel.getByRole("alert").innerText()).includes("invalide"));
      await name.fill("Marées inventées"); await add.click();
      assert.equal(await calendar.inputValue(),"");
      assert.equal(await anchor.locator("option").count(),originalAnchorCount);
      await name.fill("MARÉES INVENTÉES"); await add.click();
      assert.ok((await panel.getByRole("alert").innerText()).includes("déjà créé"));
      assert.equal(await calendar.locator("option").count(),2);
      await calendar.selectOption("fiction-calendar-0001");
      await addAnchor.click();
      assert.equal(await panel.getByRole("alert").count(),1);
      assert.equal(await anchor.locator("option").count(),originalAnchorCount);
      await panel.getByRole("textbox",{name:"Date fictive exacte"}).fill("Cloche XII");
      await panel.getByRole("combobox",{name:"Révision source de la nouvelle ancre"}).selectOption("invented-rev-A");
      await addAnchor.click();
      assert.equal(await anchor.locator("option").count(),originalAnchorCount+1);
      assert.equal(await anchor.inputValue(),"");
      assert.equal(await source.isDisabled(),true);
      await anchor.selectOption("fiction-draft-0001");
      assert.equal(await source.inputValue(),"");
      await form.getByRole("textbox",{name:"Titre de l'événement (obligatoire)"}).fill("Rencontre datée inventée");
      await form.getByRole("button",{name:"Créer en mémoire"}).click();
      assert.ok((await region.getByRole("alert").innerText()).includes("révision"));
      assert.ok((await region.innerText()).includes("Événements courants (0)"));
      await source.selectOption("invented-rev-A");
      await form.getByRole("button",{name:"Créer en mémoire"}).click();
      await amendLive("Rencontre datée corrigée");
      const history = region.getByRole("region",{name:"Historique détaillé des événements fictifs"});
      await history.getByRole("combobox",{name:"Événement fictif à examiner"}).selectOption("fiction-world-one-event-0001");
      const versions = history.getByRole("list",{name:"Versions historiques fictives"});
      assert.equal(await versions.getByRole("listitem").count(),2);
      for(const witness of ["Rencontre datée inventée","Rencontre datée corrigée","invented-rev-A","fiction-draft-0001"])
        assert.ok((await versions.innerText()).includes(witness));
      await panel.getByRole("combobox",{name:"Validité temporelle de l'ancre"}).selectOption("approximate");
      await panel.getByRole("textbox",{name:"Précision ou intervalle estimé"}).fill("Vers le solstice");
      await panel.getByRole("combobox",{name:"Révision source de la nouvelle ancre"}).selectOption("");
      await addAnchor.click();
      assert.equal(await anchor.locator("option").count(),originalAnchorCount+2);
      assert.equal(await anchor.inputValue(),"");
      await anchor.selectOption("fiction-draft-0002");
      assert.equal(await source.isDisabled(),true);
      await createInventedEvent("Événement estimé inventé");
      assert.ok((await region.innerText()).includes("Événements courants (2)"));
      await page.getByRole("button",{name:"Charger un autre univers fictif"}).click();
      const other = eventRegion();
      assert.ok((await other.innerText()).includes("Événements courants (0)"));
      assert.equal(await other.getByRole("button",{name:"Préparer un calendrier et une ancre fictifs"}).getAttribute("aria-expanded"),"false");
    }));
    console.log("M32_091_HISTORY_AND_MANUAL_OFFLINE_NO_CONSOLE_PASS " +
      (staticMode ? "precompiled" : "vite"));
    await caseRun("113-m32073-compensate-confirmed-anchor-with-history", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      const kind = lab.getByRole("combobox", { name: "Type de date" });
      const calendar = lab.getByRole("textbox", { name: "Calendrier fictif", exact: true });
      const label = lab.getByRole("textbox", { name: "Date exprimée dans ce calendrier" });
      const scene = lab.getByRole("combobox", { name: "Scène inventée à citer (facultatif)" });
      const revision = lab.getByRole("combobox", { name: "Révision exacte et immuable de cette scène" });
      const target = lab.getByRole("combobox", { name: "Correction : remplacer une ancre active" });
      const reason = lab.getByRole("textbox", { name: "Motif humain du remplacement fictif" });
      const preview = lab.getByRole("button", { name: "Prévisualiser la correction sans l'appliquer" });
      const review = lab.getByRole("status", { name: "Avant après correction d'ancre fictive" });
      const confirm = review.getByRole("button", { name: "Confirmer la correction fictive en RAM" });
      const journal = lab.getByRole("region", { name: "Journal des modifications fictives" }).getByRole("listitem");
      await kind.selectOption("exact");
      await calendar.fill("Calendrier des veilles");
      await label.fill("Troisième veille");
      await scene.selectOption("s1");
      await revision.selectOption("invented-rev-A");
      await lab.getByRole("button", { name: "Ajouter l'ancre" }).click();
      await target.selectOption("fiction-draft-0001");
      await kind.selectOption("unknown");
      await lab.getByRole("checkbox", { name: "Détacher explicitement la source historique de la version proposée" }).check();
      await reason.fill("Source mise en doute");
      await preview.click();
      await confirm.click();
      const auditBefore = await journal.allTextContents();
      assert.equal(auditBefore.length, 2);
      await target.selectOption("fiction-draft-0002");
      await lab.getByRole("button", { name: "Préparer l’annulation du remplacement en reprenant la version fiction-draft-0001" }).click();
      assert.equal(await kind.inputValue(), "exact");
      assert.equal(await calendar.inputValue(), "Calendrier des veilles");
      assert.equal(await label.inputValue(), "Troisième veille");
      assert.equal(await revision.inputValue(), "invented-rev-A");
      assert.equal(await reason.inputValue(), "");
      assert.equal(await review.count(), 0);
      await reason.fill("Source ancienne vérifiée");
      await preview.click();
      assert.deepEqual(await journal.allTextContents(), auditBefore);
      await confirm.click();
      const history = await journal.allTextContents();
      assert.deepEqual(history.slice(0, 2), auditBefore);
      assert.equal(history.length, 3);
      assert.ok(history[2].includes("Source ancienne vérifiée"));
      const world = lab.getByRole("region", { name: "Chronologie du monde" });
      const row = id => world.getByRole("listitem").filter({ has: page.getByText(id, { exact: true }) });
      assert.ok((await row("fiction-draft-0001").innerText()).includes("invented-rev-A"));
      assert.ok(!(await row("fiction-draft-0002").innerText()).includes("invented-rev-A"));
      const restored = await row("fiction-draft-0003").innerText();
      for (const expected of ["Troisième veille", "Calendrier des veilles", "invented-rev-A"])
        assert.ok(restored.includes(expected));
      const options = await target.getByRole("option").allTextContents();
      assert.ok(!options.includes("fiction-draft-0001") && !options.includes("fiction-draft-0002"));
      assert.ok(options.includes("fiction-draft-0003"));
    });
    await caseRun("114-m32073-compensate-revocation-with-new-human-precedence", async () => {
      await page.getByRole("button", { name: "Ouvrir l'atelier manuel fictif" }).click();
      const lab = page.getByRole("region", { name: "Atelier manuel M3.2 exclusivement fictif" });
      const world = lab.getByRole("region", { name: "Chronologie du monde" });
      const history = lab.getByRole("region", { name: "Journal des modifications fictives" }).getByRole("listitem");
      const revoke = lab.getByRole("combobox", { name: "Relation à révoquer (historique conservé)" });
      await revoke.selectOption("human-bc");
      await lab.getByRole("textbox", { name: "Justification de révocation fictive" }).fill("Ordre remis en question");
      assert.ok((await lab.getByRole("status", { name: "Prévisualisation de révocation fictive" }).innerText()).includes("indéterminé"));
      assert.equal(await history.count(), 0);
      await lab.getByRole("button", { name: "Révoquer explicitement", exact: true }).click();
      const retired = world.getByRole("listitem").filter({ hasText: "La porte s'ouvre" });
      const retiredText = await retired.innerText();
      assert.ok(retiredText.includes("Révoquée (historique)"));
      await lab.getByRole("combobox", { name: "Événement antérieur" }).selectOption("B");
      await lab.getByRole("combobox", { name: "Événement postérieur" }).selectOption("C");
      assert.ok((await lab.getByRole("status", { name: "Vérification avant/après fictive" }).innerText()).includes("Relation explicite possible"));
      await lab.getByRole("textbox", { name: "Justification humaine fictive" }).fill("Ordre confirmé par une seconde lecture");
      assert.equal(await history.count(), 1);
      await lab.getByRole("button", { name: "Ajouter avant/après", exact: true }).click();
      const current = world.getByRole("listitem").filter({ hasText: "Ordre confirmé par une seconde lecture" });
      assert.ok((await current.innerText()).includes("En vigueur"));
      assert.equal(await retired.innerText(), retiredText);
      const entries = await history.allTextContents();
      assert.equal(entries.length, 2);
      assert.ok(entries[0].includes("human-bc") && entries[0].includes("Ordre remis en question"));
      assert.ok(entries[1].includes("fiction-draft-0001"));
      assert.equal(await revoke.locator('option[value="human-bc"]').count(), 0);
      assert.equal(await revoke.locator('option[value="fiction-draft-0001"]').count(), 1);
    });
    await caseRun("115-stage29-locator-real-jump-both-directions", async () => {
      await explore();
      const panel = page.getByRole("region", {name:"Localisation des sélections fictives"});
      const result = page.getByRole("status", {name:"Résultat du filtrage"});
      const left = panel.getByRole("button", {name:"Afficher la page du premier événement", exact:true});
      const right = panel.getByRole("button", {name:"Afficher la page du deuxième événement", exact:true});
      await page.getByRole("button", {name:"Choisir A comme premier événement"}).click();
      await searchField().fill("N17");
      await page.getByRole("button", {name:"Choisir N17 comme deuxième événement"}).click();
      await searchField().fill("");
      assert.equal(await left.isDisabled(), true);
      assert.equal(await right.isEnabled(), true);
      await right.click();
      assert.equal(await result.innerText().then(s=>s.includes("Page 3 sur 4")),true);
      assert.equal(await filteredList().getByRole("button",{name:"Choisir N17 comme deuxième événement"}).getAttribute("aria-pressed"),"true");
      assert.equal(await right.isDisabled(),true);
      assert.equal(await left.isEnabled(),true);
      await left.click();
      assert.equal(await result.innerText().then(s=>s.includes("Page 1 sur 4")),true);
      assert.equal(await filteredList().getByRole("button",{name:"Choisir A comme premier événement"}).getAttribute("aria-pressed"),"true");
      assert.equal(await first().inputValue(),"A");
      assert.equal(await second().inputValue(),"N17");
    });
    await caseRun("116-stage29-locator-filter-recompute-and-witness-retention", async () => {
      await explore();
      const panel = page.getByRole("region",{name:"Localisation des sélections fictives"});
      const left = panel.getByRole("button",{name:"Afficher la page du premier événement",exact:true});
      const right = panel.getByRole("button",{name:"Afficher la page du deuxième événement",exact:true});
      await page.getByRole("button",{name:"Choisir A comme premier événement"}).click();
      await page.getByRole("button",{name:"Choisir C comme deuxième événement"}).click();
      const proof = page.getByRole("region",{name:"Résumé de justification de comparaison"});
      const before = await proof.innerText();
      assert.ok((await panel.innerText()).includes("A — rang 1, page 1, position 1"));
      assert.ok((await panel.innerText()).includes("C — rang 3, page 1, position 3"));
      await searchField().fill("Troisième");
      assert.equal(await left.isDisabled(),true);
      assert.equal(await right.count(),0);
      assert.ok((await panel.innerText()).includes("C — masqué par les filtres"));
      assert.equal(await proof.innerText(),before);
      await statuses().selectOption("historical");
      assert.equal(await left.count(),0);
      assert.equal(await right.count(),0);
      assert.ok((await panel.innerText()).includes("A — masqué par les filtres"));
      assert.equal(await proof.innerText(),before);
      assert.equal(await first().inputValue(),"A");
      assert.equal(await second().inputValue(),"C");
      await statuses().selectOption("all");
      await searchField().fill("");
      assert.equal(await left.isDisabled(),true);
      assert.equal(await right.isDisabled(),true);
      assert.equal(await proof.innerText(),before);
    });
    await caseRun("117-stage29-locator-clearing-same-id-and-scenario-reset", async () => {
      await explore();
      const panel = page.getByRole("region",{name:"Localisation des sélections fictives"});
      assert.equal(await panel.getByRole("button").count(),0);
      await page.getByRole("button",{name:"Choisir A comme premier événement"}).click();
      await page.getByRole("button",{name:"Choisir A comme deuxième événement"}).click();
      assert.equal(await panel.getByRole("button").count(),2);
      assert.equal(await panel.getByRole("button",{name:"Afficher la page du premier événement"}).isDisabled(),true);
      assert.equal(await panel.getByRole("button",{name:"Afficher la page du deuxième événement"}).isDisabled(),true);
      await second().selectOption("");
      assert.equal(await panel.getByRole("button").count(),1);
      assert.ok((await panel.innerText()).includes("Deuxième événement : non sélectionné"));
      await page.getByRole("button",{name:"Charger un autre univers fictif"}).click();
      assert.equal(await panel.getByRole("button").count(),0);
      assert.ok((await panel.innerText()).includes("Premier événement : non sélectionné"));
      assert.equal(await first().inputValue(),"");
      assert.equal(await second().inputValue(),"");
    });
    await caseRun("118-stage24-explicit-lineage-and-withdrawal-rendering", async () => {
      await explore();
      await page.getByRole("button",{name:"Choisir A comme premier événement"}).click();
      await page.getByRole("button",{name:"Choisir C comme deuxième événement"}).click();
      const proof=page.getByRole("region",{name:"Résumé de justification de comparaison"});
      const before=await proof.innerText();
      await statuses().selectOption("superseded");
      assert.ok((await filteredList().innerText()).includes("Filiation explicite : escape-demo → A"));
      assert.ok((await filteredList().innerText()).includes("Chaîne fournie terminée"));
      assert.equal(await filteredList().getByRole("button").count(),0);
      await statuses().selectOption("revoked");
      assert.ok((await filteredList().innerText()).includes("Retrait fictif <script>not executable()</script>"));
      assert.equal(await filteredList().locator("script").count(),0);
      assert.equal(await filteredList().getByRole("button").count(),0);
      assert.equal(await proof.innerText(),before);
      assert.equal(await first().inputValue(),"A");
      assert.equal(await second().inputValue(),"C");
    });
    await caseRun("119-stage24-history-filter-and-universe-reset", async () => {
      await explore();
      await statuses().selectOption("historical");
      assert.ok((await filteredList().innerText()).includes("Filiation explicite"));
      await searchField().fill("no-such-anchor-xyz");
      assert.equal(await filteredList().getByRole("listitem").count(),0);
      await searchField().fill("");
      assert.ok((await filteredList().innerText()).includes("Motif de retrait déclaré"));
      await page.getByRole("button",{name:"Charger un autre univers fictif"}).click();
      assert.equal(await filteredList().locator('[aria-label="Preuve historique fictive"]').count(),0);
      assert.equal(await first().inputValue(),"");
      assert.equal(await second().inputValue(),"");
    });
    assert.equal(cases.length, 119);
    // Historical PR #146 source marker: M32_BROWSER_REAL_CHROMIUM_PASS 62/62
    // Previous PR #156 marker retained: M32_BROWSER_REAL_CHROMIUM_PASS 70/70
    // PR #260 retained baseline (historical only): M32_BROWSER_REAL_CHROMIUM_PASS 82/82
    // PR #157 historical marker: M32_BROWSER_REAL_CHROMIUM_PASS 76/76
    // Historical P3a baseline, retained for continuity source-only tests:
    // M32_CI_PRECOMPILED_STRICT_CSP_BROWSER_PASS: 85/85
    // Historical source marker before M32-070: M32_BROWSER_REAL_CHROMIUM_PASS 111/111
    // Historical baseline #461 first HEAD: M32_BROWSER_REAL_CHROMIUM_PASS 114/114
    // Historical #463 baseline: M32_BROWSER_REAL_CHROMIUM_PASS 117/117
    console.log("M32_BROWSER_REAL_CHROMIUM_PASS 119/119");

    // Reuse the intentional CSP veto as a positive control for the same
    // counter, after all fictional interactions have passed.
    phase = "csp";
    const cspVeto = await page.evaluate(async () => {
      let matched = false;
      const handler = event => {
        if (event.effectiveDirective === "connect-src" &&
            event.blockedURI.includes("example.invalid")) matched = true;
      };
      document.addEventListener("securitypolicyviolation", handler);
      let rejected = false;
      try { await fetch("https://example.invalid/m32-csp-must-block", { mode: "cors" }); }
      catch { rejected = true; }
      await new Promise(resolve => setTimeout(resolve, 200));
      document.removeEventListener("securitypolicyviolation", handler);
      return { rejected, matched };
    });
    assert.equal(cspVeto.rejected, true, "STOP: Chromium permitted a remote fetch");
    assert.ok(cspVeto.matched, "STOP: missing actual browser CSP connect-src enforcement");
    assert.ok(await blockedConnections() > 0, "STOP: silent connect-src counter");
    assert.equal(outsideRequests, 0, "STOP: remote request escaped local CSP");
    console.log("M32_CI_CHROMIUM_CSP_CONNECT_BLOCK_PASS: external fetch denied by CSP");
    console.log("M32_091_FIXTURE_CONNECT_NONE_PASS " + (staticMode ? "precompiled" : "vite"));
    if (staticMode) {
      const scriptVeto = await page.evaluate(() => {
        const trap = document.createElement("script");
        trap.textContent = "window.__M32_INLINE_EXECUTED = true";
        document.body.appendChild(trap);
        return window.__M32_INLINE_EXECUTED === true;
      });
      assert.equal(scriptVeto, false, "STOP: inline JS executed under strict CSP");
      console.log("M32_CI_PRECOMPILED_INLINE_SCRIPT_DENIED_PASS");
      // Historical marker: M32_CI_PRECOMPILED_STRICT_CSP_BROWSER_PASS: 98/98
      // Historical #463 baseline: M32_CI_PRECOMPILED_STRICT_CSP_BROWSER_PASS: 117/117
    console.log("M32_CI_PRECOMPILED_STRICT_CSP_BROWSER_PASS: 119/119");
    }
    // Historical marker: M32_CI_FIXTURE_ONLY_BROWSER_PASS: 98/98; no normal source pages
    // Historical #463 baseline: M32_CI_FIXTURE_ONLY_BROWSER_PASS: 117/117; no normal source pages
    console.log("M32_CI_FIXTURE_ONLY_BROWSER_PASS: 119/119; no normal source pages");
    phase = "cleanup";
    await context.close();
  } finally {
    try {
      if (browser) await browser.close();
    } finally {
      await stopFixtureServer();
    }
  }
  assert.equal(failures, 0, "STOP: late browser or child error");
  assert.equal(outsideRequests, 0, "STOP: late request outside fixture");
  console.log("M32_091_CONNECT_AUDIT_119_PASS " + (staticMode ? "precompiled" : "vite"));
  console.log("M32_091_ACTION_IO_119_PASS " + (staticMode ? "precompiled" : "vite"));
  if (!staticMode) {
    // A client can cancel a body. Never silently count that as delivery.
    assert.ok(viteTotals);
    console.log("M32_091_VITE_HTTP_TOTALS " + JSON.stringify(viteTotals));
  }
  if (hostedWindows) {
    assert.deepEqual(serverSamples.map(sample => sample.caseNumber), sampleCases);
    const label = staticMode ? "M32_091_STATIC_WIN32_RESOURCE_SAMPLES "
      : "M32_091_VITE_WIN32_RESOURCE_SAMPLES ";
    console.log(label + JSON.stringify(serverSamples));
    assert.deepEqual(rendererSamples.map(sample => sample.stage), rendererStages);
    console.log("M32_091_P3_RENDERER_SAMPLES " + (staticMode ? "precompiled " : "vite ") +
      JSON.stringify(rendererSamples));
  }
  console.log("M32_091_CONTEXT_AND_CHILD_CLOSED_PASS " + (staticMode ? "precompiled" : "vite"));
}
run().catch(() => {
  console.error("M32_BROWSER_REAL_CHROMIUM_FAIL phase=" + phase +
    " errors=" + failures + " networkViolations=" + outsideRequests +
    " blockedSockets=" + blockedSockets);
  process.exitCode = 1;
});
