// Offline tests for the Decap GitHub login helper (Vercel port). GitHub is mocked: no network needed.
// Run: node qa/test_login_helper.js
// The functions under api/ are ES modules, so they are imported dynamically and called
// with mock (req, res) objects instead of a live server.
const assert = require("assert");
const path = require("path");
const { pathToFileURL } = require("url");
const ROOT = path.join(__dirname, "..");
const imp = (name) => import(pathToFileURL(path.join(ROOT, "api", name)).href);
const HOST = { host: "portfolio-sxtym.vercel.app" };

let fetchCalls = [];
let fetchReply = () => ({ access_token: "test-token-123" });
globalThis.fetch = async (url, opts) => {
  fetchCalls.push({ url, body: JSON.parse(opts.body) });
  const data = fetchReply();
  return { json: async () => data };
};

// Minimal mock of the Vercel (Node) response object the functions use.
function mockRes() {
  const res = {
    statusCode: 200,
    headers: {},
    setHeader(name, value) { this.headers[name.toLowerCase()] = value; },
    body: "",
    end(chunk) { this.body = chunk || ""; },
  };
  return res;
}
const callAuth = async (req) => { const h = (await imp("auth.js")).default; const res = mockRes(); await h(req, res); return res; };
const callCallback = async (req) => { const h = (await imp("callback.js")).default; const res = mockRes(); await h(req, res); return res; };
const qstr = (o) => new URLSearchParams(o).toString();

(async () => {
  // --- auth (step 1) ---
  process.env.GITHUB_CLIENT_ID = "test-client-id";
  delete process.env.GITHUB_CLIENT_SECRET;
  let res = await callAuth({ url: "/auth", headers: HOST });
  assert.strictEqual(res.statusCode, 302);
  const loc = new URL(res.headers.location);
  assert.strictEqual(loc.origin + loc.pathname, "https://github.com/login/oauth/authorize");
  assert.strictEqual(loc.searchParams.get("client_id"), "test-client-id");
  assert.strictEqual(loc.searchParams.get("redirect_uri"), "https://portfolio-sxtym.vercel.app/callback");
  assert.strictEqual(loc.searchParams.get("scope"), "repo");
  const state = loc.searchParams.get("state");
  assert.ok(/^[0-9a-f]{32}$/.test(state), "state should be 32 hex chars");
  assert.ok(res.headers["set-cookie"].includes(`oauth_state=${state}`), "state cookie set");
  assert.ok(res.headers["set-cookie"].includes("HttpOnly") && res.headers["set-cookie"].includes("Secure"), "cookie flags");
  // missing client id -> clear error, no redirect
  delete process.env.GITHUB_CLIENT_ID;
  res = await callAuth({ url: "/auth", headers: HOST });
  assert.strictEqual(res.statusCode, 500);
  process.env.GITHUB_CLIENT_ID = "test-client-id";
  console.log("ok  auth: redirect, state, cookie flags, missing-config error");

  // --- callback (step 2) ---
  process.env.GITHUB_CLIENT_SECRET = "test-secret-xyz";
  const cookie = `oauth_state=${state}`;
  // no cookie or wrong state -> rejected, no token exchange
  fetchCalls = [];
  res = await callCallback({ url: "/callback?" + qstr({ code: "c1", state }), headers: HOST });
  assert.strictEqual(res.statusCode, 400, "missing cookie rejected");
  res = await callCallback({ url: "/callback?" + qstr({ code: "c1", state }), headers: { ...HOST, cookie: "oauth_state=other" } });
  assert.strictEqual(res.statusCode, 400, "wrong state rejected");
  assert.strictEqual(fetchCalls.length, 0, "no GitHub call on bad state");
  console.log("ok  callback: rejects missing cookie and wrong state");

  // valid state -> token exchange and success page
  res = await callCallback({ url: "/callback?" + qstr({ code: "c1", state }), headers: { ...HOST, cookie } });
  assert.strictEqual(res.statusCode, 200);
  assert.strictEqual(fetchCalls.length, 1);
  assert.strictEqual(fetchCalls[0].url, "https://github.com/login/oauth/access_token");
  assert.strictEqual(fetchCalls[0].body.client_secret, "test-secret-xyz");
  assert.ok(res.body.includes("authorization:github:success:"), "success message present");
  assert.ok(res.body.includes("test-token-123"), "token handed to the opener");
  assert.ok(res.body.includes('var origin = "https://portfolio-sxtym.vercel.app"'), "origin pinned to the site");
  assert.ok(res.headers["set-cookie"].includes("Max-Age=0"), "state cookie cleared after use");
  console.log("ok  callback: valid login exchanges code and returns token to the site only");

  // GitHub refuses the code -> error page, no token leaked
  fetchReply = () => ({ error: "bad_verification_code", error_description: "secret-detail" });
  res = await callCallback({ url: "/callback?" + qstr({ code: "c2", state }), headers: { ...HOST, cookie } });
  assert.strictEqual(res.statusCode, 502);
  assert.ok(res.body.includes("authorization:github:error:"), "error message sent");
  assert.ok(!res.body.includes("secret-detail"), "GitHub error text not shown");
  fetchReply = () => ({ access_token: "test-token-123" });
  console.log("ok  callback: failed exchange shows an error, no token");

  // user cancels on GitHub
  res = await callCallback({ url: "/callback?" + qstr({ error: "access_denied", state }), headers: { ...HOST, cookie } });
  assert.ok(res.body.includes("authorization:github:error:"));
  console.log("ok  callback: cancelled login reports an error");

  // page is safe against injected markup in the origin
  const { loginPage } = await imp("_shared.js");
  const page = loginPage("https://x.test", false, null, "<img src=x onerror=alert(1)>");
  assert.ok(!page.includes("<img"), "error text is stripped of markup");
  console.log("ok  page escapes error text");
  console.log("\nall login helper tests passed");
})().catch((e) => { console.error("FAILED:", e.message); process.exit(1); });
