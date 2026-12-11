// Shared helpers for the GitHub login helper used by Decap CMS.
// No secrets live in this file. The client ID and secret come from environment variables.

export function parseCookies(header) {
  const out = {};
  (header || "").split(";").forEach((part) => {
    const i = part.indexOf("=");
    if (i > 0) out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim());
  });
  return out;
}

// Header values on serverless runtimes can be string or string[]; take the first string.
export function headerValue(headers, name) {
  const v = headers ? headers[name] : undefined;
  if (Array.isArray(v)) return v[0] || "";
  return v ? String(v) : "";
}

// Address of the site, taken from the request. Used to build the callback and to
// check that the login result is only sent back to this same site.
export function siteOrigin(headers) {
  const host = headerValue(headers, "x-forwarded-host") || headerValue(headers, "host");
  return "https://" + host;
}

// Decap expects the popup to send this exact message format to the opener window.
export function loginPage(origin, ok, token, errorText) {
  const message = ok
    ? "authorization:github:success:" + JSON.stringify({ token: token, provider: "github" })
    : "authorization:github:error:" + JSON.stringify({ message: errorText || "Login failed" });
  const safe = JSON.stringify(message).replace(/</g, "\\u003c");
  const text = ok ? "Login complete. You can close this window." : (errorText || "Login failed. You can close this window and try again.");
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>GitHub login</title></head>
<body style="font-family:system-ui,sans-serif;padding:24px;background:#0b0e1a;color:#d9f7e8">
<p>${ok ? "Login complete." : "Login failed."}</p><p style="color:#8b95a8">${text.replace(/[<>&]/g, "")}</p>
<script>
(function () {
  var origin = ${JSON.stringify(origin)};
  var message = ${safe};
  function receive(e) {
    if (e.origin !== origin || !window.opener) return;
    window.opener.postMessage(message, origin);
    window.removeEventListener("message", receive, false);
    setTimeout(function () { window.close(); }, 300);
  }
  window.addEventListener("message", receive, false);
  if (window.opener) window.opener.postMessage("authorizing:github", "*");
  // Fallback: if the opener does not reply to the handshake, send the result anyway.
  // The origin check above still limits who receives the token.
  setTimeout(function () {
    if (window.opener) { window.opener.postMessage(message, origin); }
  }, 1000);
})();
</script></body></html>`;
}
