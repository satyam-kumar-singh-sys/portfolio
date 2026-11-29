/*
 * JSON import for the /admin editor.
 *
 * Paste a JSON array (or a single object), pick the collection, check it, then commit.
 * Each entry becomes one file in the collection's folder, exactly as the Decap editor
 * would write it, so the builders pick it up on the next Netlify deploy.
 *
 * Only the pure functions below are used by the test script; the browser part runs
 * when this file is loaded in the admin page.
 */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.JsonImport = api;
})(typeof self !== "undefined" ? self : this, function () {
  // Keep in step with site/admin/config.yml (backend.repo, backend.branch, folders).
  var REPO = "satyam-kumar-singh-sys/portfolio";
  var BRANCH = "main";

  var COLLECTIONS = {
    projects: { label: "Projects", folder: "content/site/projects", required: ["id", "title", "order"], ordered: true },
    competitions: { label: "Competitions", folder: "content/site/competitions", required: ["id", "title", "order"], ordered: true },
    achievement_sets: { label: "Result sets", folder: "content/site/achievement-sets", required: ["id", "title", "order"], ordered: true },
    heatmap: { label: "Heatmap entries", folder: "content/heatmap", required: ["id", "name"], ordered: false },
  };

  var ID_PATTERN = /^[a-z0-9][a-z0-9-]*$/;

  // Parse pasted text. Accepts an array of objects or one object.
  function parseInput(text) {
    var data;
    try {
      data = JSON.parse(text);
    } catch (e) {
      return { ok: false, error: "Not valid JSON: " + e.message, entries: [] };
    }
    if (data && !Array.isArray(data) && typeof data === "object") data = [data];
    if (!Array.isArray(data)) return { ok: false, error: "Expected a JSON array of entries or a single entry object.", entries: [] };
    if (data.length === 0) return { ok: false, error: "The JSON contains no entries.", entries: [] };
    return { ok: true, error: null, entries: data };
  }

  // Check each entry. Returns { valid: [...], problems: [...] } and reports duplicate ids inside the paste.
  function validate(collection, entries) {
    var spec = COLLECTIONS[collection];
    var problems = [];
    var valid = [];
    var seen = {};
    if (!spec) return { valid: [], problems: ["Unknown collection: " + collection] };

    entries.forEach(function (entry, i) {
      var where = "Entry " + (i + 1) + (entry && entry.id ? " (" + entry.id + ")" : "");
      if (!entry || typeof entry !== "object" || Array.isArray(entry)) {
        problems.push(where + ": must be an object");
        return;
      }
      var missing = spec.required.filter(function (k) {
        return entry[k] === undefined || entry[k] === null || entry[k] === "";
      });
      if (missing.length) {
        problems.push(where + ": missing " + missing.join(", "));
        return;
      }
      if (typeof entry.id !== "string" || !ID_PATTERN.test(entry.id)) {
        problems.push(where + ": id must use lowercase letters, numbers and hyphens only");
        return;
      }
      if (seen[entry.id]) {
        problems.push(where + ": duplicate id in this import");
        return;
      }
      seen[entry.id] = true;
      if (spec.ordered && (typeof entry.order !== "number" || !isFinite(entry.order))) {
        problems.push(where + ": order must be a number");
        return;
      }
      valid.push(entry);
    });
    return { valid: valid, problems: problems };
  }

  // Path of the file for one entry. The same name Decap uses: <folder>/<id>.json
  function pathFor(collection, entry) {
    return COLLECTIONS[collection].folder + "/" + entry.id + ".json";
  }

  // Exact text Decap would write: 2-space JSON, trailing newline. Site folders keep `order` first.
  function serialise(collection, entry) {
    var out = {};
    if (COLLECTIONS[collection].ordered) out.order = entry.order;
    Object.keys(entry).forEach(function (k) {
      if (k !== "order" || !COLLECTIONS[collection].ordered) out[k] = entry[k];
    });
    return JSON.stringify(out, null, 2) + "\n";
  }

  // Build the plan: which files to create and which already exist (skipped unless overwrite is on).
  function plan(collection, entries, existing, overwrite) {
    var create = [];
    var skip = [];
    entries.forEach(function (entry) {
      var path = pathFor(collection, entry);
      var item = { path: path, id: entry.id, content: serialise(collection, entry), sha: existing[path] || null };
      if (existing[path] && !overwrite) skip.push(item);
      else create.push(item);
    });
    return { create: create, skip: skip };
  }

  function utf8ToBase64(text) {
    if (typeof Buffer !== "undefined") return Buffer.from(text, "utf8").toString("base64");
    return btoa(unescape(encodeURIComponent(text)));
  }

  return {
    REPO: REPO,
    BRANCH: BRANCH,
    COLLECTIONS: COLLECTIONS,
    parseInput: parseInput,
    validate: validate,
    pathFor: pathFor,
    serialise: serialise,
    plan: plan,
    utf8ToBase64: utf8ToBase64,
  };
});
