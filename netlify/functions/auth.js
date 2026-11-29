// Step 1 of GitHub login: send the browser to GitHub with a one-time state value.
const crypto = require("crypto");
const { siteOrigin } = require("./_shared");

exports.handler = async (event) => {
  const clientId = process.env.GITHUB_CLIENT_ID;
  if (!clientId) {
    return { statusCode: 500, headers: { "Content-Type": "text/plain" }, body: "GITHUB_CLIENT_ID is not set in Netlify." };
  }
  const state = crypto.randomBytes(16).toString("hex");
  const params = new URLSearchParams({
    client_id: clientId,
    redirect_uri: siteOrigin(event.headers) + "/callback",
    scope: "repo", // the editor commits to the repository
    state: state,
  });
  return {
    statusCode: 302,
    headers: {
      Location: "https://github.com/login/oauth/authorize?" + params.toString(),
      "Set-Cookie": `oauth_state=${state}; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=600`,
      "Cache-Control": "no-store",
    },
    body: "",
  };
};
