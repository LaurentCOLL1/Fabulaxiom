"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { createHash } = require("node:crypto");
const { allowed, pinStaticBytes, prepareStaticResponses } = require("./m32_ci_static_byte_snapshot.cjs");

assert.equal(process.env.CI?.toLowerCase(), "true", "STOP: fixture audit only in CI");
assert.equal(process.env.RUNNER_OS, "Windows", "STOP: fixture audit only on Windows runner");
assert.ok(process.env.RUNNER_TEMP, "STOP: runner temporary folder not configured");

function fixture(html = '<!doctype html><html><body><script type="module" src="/assets/main.abcdef.js"></script></body></html>') {
  const root = fs.mkdtempSync(path.join(process.env.RUNNER_TEMP, "fabulaxiom-m32-bytes-"));
  fs.mkdirSync(path.join(root, "assets"));
  fs.writeFileSync(path.join(root, "m32-browser-lab.html"), html);
  fs.writeFileSync(path.join(root, "assets", "main.abcdef.js"), "globalThis.fictional = true;\n");
  fs.writeFileSync(path.join(root, "assets", "main.abcdef.css"), "body{margin:0}\n");
  return root; // CI scratch; never traverse/delete unrelated paths
}

test("01 filename allowlist cannot serve main application or alternate routes", () => {
  for (const bad of ["", "index.html", "src/App.tsx", "src/main.tsx", "/assets/a.js",
    "assets/../../index.html", "assets/.env", "assets/file.js?foo", "assets/a.svg"]) {
    assert.equal(allowed(bad), false, bad);
  }
  assert.equal(allowed("m32-browser-lab.html"), true);
  assert.equal(allowed("assets/main.a1b2.js"), true);
});

test("02 SHA256 inventory exact and deterministic for a fictional bundle", t => {
  const root = fixture();
  const open = fs.openSync;
  const close = fs.closeSync;
  const read = fs.readSync;
  const opendir = fs.opendirSync;
  const live = new Set();
  const directories = [];
  let opened = 0;
  let failRead = false;
  // Delegate real opens and closes, tracking each successful call. A
  // descriptor number can be recycled immediately after close on Windows.
  t.mock.method(fs, "openSync", (...args) => {
    const fd = open(...args);
    assert.equal(live.has(fd), false);
    live.add(fd);
    opened++;
    return fd;
  });
  t.mock.method(fs, "closeSync", fd => {
    close(fd);
    assert.equal(live.delete(fd), true);
  });
  t.mock.method(fs, "opendirSync", (...args) => {
    const dir = opendir(...args);
    directories.push(dir);
    return dir;
  });
  t.mock.method(fs, "readSync", (fd, ...args) => {
    if (failRead && live.has(fd)) throw new Error("synthetic read interruption");
    return read(fd, ...args);
  });
  function checkClosed(expectedFiles, expectedDirs) {
    assert.equal(opened, expectedFiles);
    assert.equal(live.size, 0);
    assert.equal(directories.length, expectedDirs);
    for (const dir of directories) {
      assert.throws(() => dir.readSync(), { code: "ERR_DIR_CLOSED" });
    }
  }
  const seal = pinStaticBytes(root);
  checkClosed(3, 2);
  failRead = true;
  assert.throws(() => pinStaticBytes(root), /synthetic read interruption/);
  checkClosed(4, 3);
  t.mock.restoreAll();
  assert.deepEqual(seal.inventory.map(e => e.name), [
    "assets/main.abcdef.css", "assets/main.abcdef.js", "m32-browser-lab.html"
  ]);
  for (const item of seal.inventory) {
    const result = seal.get(item.name);
    assert.equal(item.sha256, createHash("sha256").update(result.body).digest("hex"));
    assert.equal(item.bytes, result.body.length);
  }
  assert.equal(seal.get("index.html"), null);
  console.log("M32_091_STATIC_DESCRIPTORS_CLOSED_ON_SUCCESS_AND_READ_ERROR_PASS");
});

test("03 previously pinned body unaffected by source overwrite and deletion", () => {
  const root = fixture();
  const seal = pinStaticBytes(root);
  const first = seal.get("assets/main.abcdef.js");
  const { send } = prepareStaticResponses(root);
  const originalHtml = seal.get("m32-browser-lab.html").body;
  fs.writeFileSync(path.join(root, "assets", "main.abcdef.js"), "throw Error('tamper');");
  fs.unlinkSync(path.join(root, "m32-browser-lab.html"));
  const second = seal.get("assets/main.abcdef.js");
  assert.deepEqual(first.body, second.body);
  assert.equal(first.sha256, second.sha256);
  assert.deepEqual(seal.get("m32-browser-lab.html").body, originalHtml);

  // The HTTP path must still serve the original bytes after the overwrite.
  // Observe the buffers handed to Node, independently of get()'s copies.
  const bodies = [];
  const response = {
    writeHead(status, headers) {
      assert.equal(status, 200);
      assert.equal(headers["X-M32-Local-SHA256"], first.sha256);
    },
    end(body) { bodies.push(body); },
  };
  for (const headOnly of [false, true, false]) {
    assert.equal(send("assets/main.abcdef.js", headOnly, response, {}), true);
  }
  assert.equal(send("assets/absent.js", false, response, {}), false);
  assert.equal(bodies.length, 3);
  assert.deepEqual(bodies[0], first.body);
  assert.equal(bodies[1], undefined);
  assert.strictEqual(bodies[2], bodies[0]);
  console.log("M32_091_STATIC_HTTP_BUFFER_REUSE_PASS");
});

test("04 returned Buffer is a copy and cannot change sealed RAM", () => {
  const seal = pinStaticBytes(fixture());
  const first = seal.get("assets/main.abcdef.js");
  first.body.fill(0);
  const second = seal.get("assets/main.abcdef.js");
  assert.notDeepEqual(first.body, second.body);
  assert.equal(createHash("sha256").update(second.body).digest("hex"), second.sha256);
});

test("05 unexpected normal product file vetoes entire snapshot", () => {
  const root = fixture();
  fs.writeFileSync(path.join(root, "index.html"), "NORMAL_APP");
  assert.throws(() => pinStaticBytes(root), /unlisted static file/);
});

test("06 entry script must exist in exact compiled output", () => {
  const root = fixture();
  fs.unlinkSync(path.join(root, "assets", "main.abcdef.js"));
  assert.throws(() => pinStaticBytes(root), /no compiled JS|referenced script not in bundle/);
});

test("07 inline script and handler mutation are forbidden", () => {
  assert.throws(() => pinStaticBytes(fixture(
    '<script src="/assets/main.abcdef.js"></script><script>alert("bad")</script>'
  )), /inline JS/);
  assert.throws(() => pinStaticBytes(fixture(
    '<script src="/assets/main.abcdef.js"></script><div onclick="bad()">a</div>'
  )), /inline styles\/events/);
});

test("08 empty or unexpected asset type is refused before listening", () => {
  const root = fixture();
  fs.writeFileSync(path.join(root, "assets", "main.abcdef.js"), "");
  assert.throws(() => pinStaticBytes(root), /empty static resource/);
  // Reject an oversized scratch file before reading its body.
  const js = path.join(root, "assets", "main.abcdef.js");
  fs.truncateSync(js, 64 * 1024 * 1024 + 1);
  try {
    assert.throws(() => pinStaticBytes(root), /static byte budget exceeded/);
  } finally {
    fs.truncateSync(js, 0);
  }
  const nested = fixture();
  fs.mkdirSync(path.join(nested, "assets", "extra"));
  assert.throws(() => pinStaticBytes(nested), /unlisted static directory/);
  const second = fixture();
  fs.writeFileSync(path.join(second, "assets", "unknown.svg"), "no");
  assert.throws(() => pinStaticBytes(second), /unlisted static file/);
});

test("09 fictional Vite dev suite cannot inject an HMR WebSocket client", () => {
  const source = fs.readFileSync(
    path.join(__dirname, "..", "vite.m32-ci-isolated.config.mts"), "utf8");
  assert.match(source, /\bhmr:\s*false\b/,
    "STOP: isolated Vite fixture must disable unstable HMR websocket");
  assert.doesNotMatch(source, /\bhmr:\s*\{/,
    "STOP: HMR websocket options must not be re-enabled");
  assert.match(source, /host:\s*"127\.0\.0\.1"/,
    "STOP: isolated Vite must stay loopback only");
  // No HMR or local socket exception. Chromium checks the full served header.
  const policy = source.match(/"Content-Security-Policy":\s*\[([\s\S]*?)\]\.join\("; "\)/);
  assert.ok(policy, "STOP: isolated Vite CSP declaration missing");
  assert.deepEqual(policy[1].match(/connect-src\b[^"\r\n]*/gi), ["connect-src 'none'"],
    "STOP: isolated Vite requires exactly one connect-src 'none' directive");
});

console.log("M32_CI_STATIC_RAM_SNAPSHOT_TESTS_DEFINED: source-only Windows CI; no Tauri launch");
