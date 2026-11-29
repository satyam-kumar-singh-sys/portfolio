// Offline tests for the Decap GitHub login helper. GitHub is mocked: no network needed.
// Run: node qa/test_login_helper.js
const assert = require("assert");
const path = require("path");
const fn = (name) => require(path.join(__dirname, "..", "netlify", "functions", name + ".js"));

const HOST = { host: "portfolio-sxtym.netlify.app" };
let fetchCalls = [];
let fetchReply = () => ({ access_token: "test-token-123" });
globalThis.fetch = async (url, opts) => {
  fetchCalls.push({ url, body: JSON.parse(opts.body) });
  const data = fetchReply();
  return { json: async () => data };
};

(async () => {
  // --- auth (step 1) ---
  process.env.GITHUB_CLIENT_ID = "test-client-id";
  delete process.env.GITHUB_CLIENT_SECRET;
  let r = await fn("auth").handler({ headers: HOST });
  assert.strictEqual(r.statusCode, 302);
  const loc = new URL(r.headers.Location);
  assert.strictEqual(loc.origin + loc.pathname, "https://github.com/login/oauth/authorize");
  assert.strictEqual(loc.searchParams.get("client_id"), "test-client-id");
  assert.strictEqual(loc.searchParams.get("redirect_uri"), "https://portfolio-sxtym.netlify.app/callback");
  assert.strictEqual(loc.searchParams.get("scope"), "repo");
  const state = loc.searchParams.get("state");
  assert.ok(/^[0-9a-f]{32}$/.test(state), "state should be 32 hex chars");
  assert.ok(r.headers["Set-Cookie"].includes(`oauth_state=${state}`), "state cookie set");
  assert.ok(r.headers["Set-Cookie"].includes("HttpOnly") && r.headers["Set-Cookie"].includes("Secure"), "cookie flags");
  // missing client id -> clear error, no redirect
  delete process.env.GITHUB_CLIENT_ID;
  r = await fn("auth").handler({ headers: HOST });
  assert.strictEqual(r.statusCode, 500);
  process.env.GITHUB_CLIENT_ID = "test-client-id";
  console.log("ok  auth: redirect, state, cookie flags, missing-config error");

  // --- callback (step 2) ---
  process.env.GITHUB_CLIENT_SECRET = "test-secret-xyz";
  const cookie = `oauth_state=${state}`;
  // no cookie or wrong state -> rejected, no token exchange
  fetchCalls = [];
  r = await fn("callback").handler({ headers: HOST, queryStringParameters: { code: "c1", state }, });
  assert.strictEqual(r.statusCode, 400, "missing cookie rejected");
  r = await fn("callback").handler({ headers: { ...HOST, cookie: "oauth_state=other" }, queryStringParameters: { code: "c1", state } });
  assert.strictEqual(r.statusCode, 400, "wrong state rejected");
  assert.strictEqual(fetchCalls.length, 0, "no GitHub call on bad state");
  console.log("ok  callback: rejects missing cookie and wrong state");

  // valid state -> token exchange and success page
  r = await fn("callback").handler({ headers: { ...HOST, cookie }, queryStringParameters: { code: "c1", state } });
  assert.strictEqual(r.statusCode, 200);
  assert.strictEqual(fetchCalls.length, 1);
  assert.strictEqual(fetchCalls[0].url, "https://github.com/login/oauth/access_token");
  assert.strictEqual(fetchCalls[0].body.client_secret, "test-secret-xyz");
  assert.ok(r.body.includes('authorization:github:success:'), "success message present");
  assert.ok(r.body.includes("test-token-123"), "token handed to the opener");
  assert.ok(r.body.includes('var origin = "https://portfolio-sxtym.netlify.app"'), "origin pinned to the site");
  assert.ok(r.headers["Set-Cookie"].includes("Max-Age=0"), "state cookie cleared after use");
  console.log("ok  callback: valid login exchanges code and returns token to the site only");

  // GitHub refuses the code -> error page, no token leaked
  fetchReply = () => ({ error: "bad_verification_code", error_description: "secret-detail" });
  r = await fn("callback").handler({ headers: { ...HOST, cookie }, queryStringParameters: { code: "c2", state } });
  assert.strictEqual(r.statusCode, 502);
  assert.ok(r.body.includes("authorization:github:error:"), "error message sent");
  assert.ok(!r.body.includes("secret-detail"), "GitHub error text not shown");
  console.log("ok  callback: failed exchange shows an error, no token");

  // user cancels on GitHub
  r = await fn("callback").handler({ headers: { ...HOST, cookie }, queryStringParameters: { error: "access_denied", state } });
  assert.ok(r.body.includes("authorization:github:error:"));
  console.log("ok  callback: cancelled login reports an error");

  // page is safe against injected markup in the origin
  const page = require(path.join(__dirname, "..", "netlify", "functions", "_shared.js")).loginPage("https://x.test", false, null, "<img src=x onerror=alert(1)>");
  assert.ok(!page.includes("<img"), "error text is stripped of markup");
  console.log("ok  page escapes error text");
  console.log("\nall login helper tests passed");
})().catch((e) => { console.error("FAILED:", e.message); process.exit(1); });
