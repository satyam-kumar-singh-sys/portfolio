// Step 2 of GitHub login: GitHub returns here with a code. Exchange it for a token
// and hand the token to the Decap window that opened the login.
import { parseCookies, siteOrigin, loginPage } from "./_shared.js";

function html(res, status, body, clearCookie) {
  res.statusCode = status;
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  if (clearCookie) res.setHeader("Set-Cookie", "oauth_state=; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=0");
  res.end(body);
}

export default async function handler(req, res) {
  const origin = siteOrigin(req.headers);
  const url = new URL(req.url, origin);
  const q = Object.fromEntries(url.searchParams.entries());
  const cookies = parseCookies(req.headers.cookie || "");

  if (q.error) {
    html(res, 200, loginPage(origin, false, null, "GitHub login was cancelled."), true);
    return;
  }
  if (!q.code || !q.state || !cookies.oauth_state || cookies.oauth_state !== q.state) {
    html(res, 400, loginPage(origin, false, null, "This login link has expired. Close this window and try again."), false);
    return;
  }

  const clientId = process.env.GITHUB_CLIENT_ID;
  const clientSecret = process.env.GITHUB_CLIENT_SECRET;
  if (!clientId || !clientSecret) {
    html(res, 500, loginPage(origin, false, null, "The login helper is missing its GitHub settings."), false);
    return;
  }

  let token = null;
  try {
    const resp = await fetch("https://github.com/login/oauth/access_token", {
      method: "POST",
      headers: { Accept: "application/json", "Content-Type": "application/json" },
      body: JSON.stringify({ client_id: clientId, client_secret: clientSecret, code: q.code }),
    });
    const data = await resp.json();
    token = data.access_token || null;
  } catch (err) {
    token = null; // never log the response body: it may contain credentials
  }

  if (!token) {
    html(res, 502, loginPage(origin, false, null, "GitHub did not return a login token. Try again."), true);
    return;
  }
  html(res, 200, loginPage(origin, true, token), true);
}
