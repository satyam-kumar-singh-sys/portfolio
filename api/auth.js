// Step 1 of GitHub login: send the browser to GitHub with a one-time state value.
import crypto from "crypto";
import { siteOrigin } from "./_shared.js";

export default async function handler(req, res) {
  const clientId = process.env.GITHUB_CLIENT_ID;
  if (!clientId) {
    res.statusCode = 500;
    res.setHeader("Content-Type", "text/plain; charset=utf-8");
    res.end("GITHUB_CLIENT_ID is not set in Vercel.");
    return;
  }
  const state = crypto.randomBytes(16).toString("hex");
  const params = new URLSearchParams({
    client_id: clientId,
    redirect_uri: siteOrigin(req.headers) + "/callback",
    scope: "repo", // the editor commits to the repository
    state: state,
  });
  res.statusCode = 302;
  res.setHeader("Location", "https://github.com/login/oauth/authorize?" + params.toString());
  res.setHeader("Set-Cookie", `oauth_state=${state}; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=600`);
  res.setHeader("Cache-Control", "no-store");
  res.end("");
}
