"use strict";

/** Ephemeral Windows-CI-only fixture byte pinning.
 * This snapshots build output into RAM ONCE before the HTTP server listens;
 * later file edits/renames do not modify the served bytes. SHA256 is a local
 * consistency digest, NOT a signature or independent source attestation.
 */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { createHash } = require("node:crypto");

function allowed(relative) {
  return relative === "m32-browser-lab.html" ||
    /^assets\/[A-Za-z0-9_.-]+\.(?:js|css)$/.test(relative);
}

// CI fixture limits on pinned input, not a process memory guarantee.
const MAX_PINNED_BYTES = 64 * 1024 * 1024;
const MAX_PINNED_FILES = 256;

function readExact(file, stat) {
  const fd = fs.openSync(file, "r");
  try {
    function verifySource() {
      const current = fs.fstatSync(fd);
      assert.ok(current.isFile() && current.size === stat.size &&
        current.dev === stat.dev && current.ino === stat.ino &&
        current.mtimeMs === stat.mtimeMs, "STOP: changed static source during snapshot");
    }
    verifySource();
    const bytes = Buffer.alloc(stat.size);
    for (let offset = 0; offset < bytes.length;) {
      const count = fs.readSync(fd, bytes, offset, bytes.length - offset, offset);
      assert.ok(count > 0, "STOP: truncated static resource");
      offset += count;
    }
    verifySource();
    return bytes;
  } finally {
    fs.closeSync(fd);
  }
}

function readStaticBundle(directory) {
  let totalBytes = 0;
  const entries = new Map();
  const root = fs.realpathSync(directory);
  assert.ok(fs.statSync(root).isDirectory(), "STOP: no static asset directory");
  assert.ok(!fs.lstatSync(directory).isSymbolicLink(), "STOP: static directory symlink");
  // Enumerate in small batches. Only the root and its direct assets child
  // are valid. Close the root before opening assets, even on large inputs.
  function scan(folder, isRoot) {
    const dir = fs.opendirSync(folder, { bufferSize: 16 });
    let assets;
    try {
      for (let child; (child = dir.readSync()) !== null;) {
        const file = path.join(folder, child.name);
        const stat = fs.lstatSync(file);
        assert.ok(!stat.isSymbolicLink(), "STOP: static bundle symlink");
        if (stat.isDirectory()) {
          assert.ok(isRoot && child.name === "assets" && !assets,
            "STOP: unlisted static directory");
          assets = file;
          continue;
        }
        assert.ok(stat.isFile(), "STOP: unexpected static file type");
        const relative = path.relative(root, file).replaceAll("\\", "/");
        assert.ok(allowed(relative), "STOP: unlisted static file");
        assert.ok(!entries.has(relative), "STOP: duplicate static resource");
        assert.ok(entries.size < MAX_PINNED_FILES, "STOP: too many static resources");
        assert.ok(stat.size > 0, "STOP: empty static resource");
        assert.ok(stat.size <= MAX_PINNED_BYTES - totalBytes, "STOP: static byte budget exceeded");
        const bytes = readExact(file, stat);
        totalBytes += bytes.length;
        // Verify content still corresponds to the file just inspected, before
        // pinning. No filesystem paths will be reopened by the HTTP handler.
        const after = fs.lstatSync(file);
        assert.ok(after.isFile() && !after.isSymbolicLink() &&
          after.size === bytes.length && after.ino === stat.ino && after.dev === stat.dev,
          "STOP: changed static source during snapshot");
        entries.set(relative, {
          bytes,
          sha256: createHash("sha256").update(bytes).digest("hex"),
        });
      }
    } finally {
      dir.closeSync();
    }
    return assets;
  }
  const assets = scan(root, true);
  if (assets) {
    const stat = fs.lstatSync(assets);
    assert.ok(stat.isDirectory() && !stat.isSymbolicLink(), "STOP: changed asset directory");
    scan(assets, false);
  }
  assert.ok(entries.has("m32-browser-lab.html"), "STOP: missing fictional HTML");
  assert.ok([...entries.keys()].some(x => x.endsWith(".js")), "STOP: no compiled JS");
  const html = entries.get("m32-browser-lab.html").bytes.toString("utf8");
  const scripts = [...html.matchAll(/<script\b[^>]*\bsrc=["'](\/assets\/[A-Za-z0-9_.-]+\.js)["']/gi)];
  assert.ok(scripts.length > 0, "STOP: fictional entry script missing");
  for (const match of scripts) {
    assert.ok(entries.has(match[1].slice(1)), "STOP: referenced script not in bundle");
  }
  assert.ok(!/<script(?:\s[^>]*)?>[\s\S]*?<\/script>/i.test(
    html.replace(/<script\s+[^>]*src=["'][^"']+["'][^>]*><\/script>/gi, "")),
    "STOP: inline JS in compiled entry");
  assert.ok(!/<style\b/i.test(html) && !/\son[a-z]+\s*=/i.test(html),
    "STOP: inline styles/events in compiled entry");
  assert.ok(!html.includes("/src/App.tsx") && !html.includes("/src/main.tsx"),
    "STOP: ordinary Fabulaxiom source in fictional bundle");
  return { entries, html };
}

// Public readers receive detached copies, never the HTTP server's storage.
function pinStaticBytes(directory) {
  const { entries } = readStaticBundle(directory);
  const inventory = Object.freeze([...entries].map(([name, data]) =>
    Object.freeze({ name, bytes: data.bytes.length, sha256: data.sha256 })
  ).sort((a,b) => a.name.localeCompare(b.name)));
  return Object.freeze({
    inventory,
    get(relative) {
      const data = entries.get(relative);
      // Always return a COPY; nobody outside this closure mutates pinned RAM.
      return data ? Object.freeze({
        body: Buffer.from(data.bytes), sha256: data.sha256
      }) : null;
    },
  });
}

// One private bundle per server. Only the server's own Node HTTP responses
// consume these buffers. The bytes are never edited or recycled after a send,
// including while another response for the same asset is still in flight.
function prepareStaticResponses(directory) {
  const { entries, html } = readStaticBundle(directory);
  return Object.freeze({
    html,
    count: entries.size,
    send(relative, headOnly, response, headers) {
      const entry = entries.get(relative);
      if (!entry) return false;
      response.writeHead(200, {
        ...headers,
        // CI-local consistency metadata only, not a provenance attestation.
        "X-M32-Local-SHA256": entry.sha256,
      });
      response.end(headOnly ? undefined : entry.bytes);
      return true;
    },
  });
}

module.exports = { allowed, pinStaticBytes, prepareStaticResponses };
