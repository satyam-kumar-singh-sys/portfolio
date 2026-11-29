// Step 2 of GitHub login: GitHub returns here with a code. Exchange it for a token
// and hand the token to the Decap window that opened the login.
const { parseCookies, siteOrigin, loginPage } = require("./_shared");

const html = (status, body) => ({
  statusCode: status,
  headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" },
  body,
});

exports.handler = async (event) => {
  const origin = siteOrigin(event.headers);
  const q = event.queryStringParameters || {};
  const cookies = parseCookies(event.headers.cookie);
  const clear = "oauth_state=; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=0";

  if (q.error) {
    return { ...html(200, loginPage(origin, false, null, "GitHub login was cancelled.")), headers: { "Content-Type": "text/html; charset=utf-8", "Set-Cookie": clear, "Cache-Control": "no-store" } };
  }
  if (!q.code || !q.state || !cookies.oauth_state || cookies.oauth_state !== q.state) {
    return html(400, loginPage(origin, false, null, "This login link has expired. Close this window and try again."));
  }

  const clientId = process.env.GITHUB_CLIENT_ID;
  const clientSecret = process.env.GITHUB_CLIENT_SECRET;
  if (!clientId || !clientSecret) {
    return html(500, loginPage(origin, false, null, "The login helper is missing its GitHub settings."));
  }

  let token = null;
  try {
    const res = await fetch("https://github.com/login/oauth/access_token", {
      method: "POST",
      headers: { Accept: "application/json", "Content-Type": "application/json" },
      body: JSON.stringify({ client_id: clientId, client_secret: clientSecret, code: q.code }),
    });
    const data = await res.json();
    token = data.access_token || null;
  } catch (err) {
    token = null; // never log the response body: it may contain credentials
  }

  if (!token) {
    return { ...html(502, loginPage(origin, false, null, "GitHub did not return a login token. Try again.")), headers: { "Content-Type": "text/html; charset=utf-8", "Set-Cookie": clear, "Cache-Control": "no-store" } };
  }
  return { ...html(200, loginPage(origin, true, token)), headers: { "Content-Type": "text/html; charset=utf-8", "Set-Cookie": clear, "Cache-Control": "no-store" } };
};
