const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const appScript = fs.readFileSync(
  path.join(__dirname, "../static/js/app.js"),
  "utf8"
);
const context = {
  window: { location: { origin: "http://localhost:8001" } },
  document: {
    querySelectorAll: () => [],
  },
};

vm.runInNewContext(appScript, context);

test("status badges escape untrusted status text", () => {
  const badge = context.statusBadge("<b>invalid status</b>");

  assert.match(badge, /&lt;b&gt;invalid status&lt;\/b&gt;/);
  assert.doesNotMatch(badge, /<b>/);
});

test("API base follows the origin serving the frontend", () => {
  assert.equal(vm.runInContext("API", context), "http://localhost:8001");
});
