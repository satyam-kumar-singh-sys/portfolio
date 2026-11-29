"""Build the portfolio page from the files in content/site/.

Each section of the site is a file (profile, achievements, categories, pending items)
or a folder with one file per entry (achievement sets, projects, competitions).
The result is written to site/index.html.

Run:  python3 src/build.py          (writes site/index.html)
      python3 src/build.py --content (prints the generated window.PF script only)
"""
import base64, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "content" / "site"


def read_json(name):
    return json.loads((SITE_DIR / name).read_text(encoding="utf-8"))


def ordered_folder(name):
    entries = []
    for f in sorted((SITE_DIR / name).glob("*.json")):
        raw = json.loads(f.read_text(encoding="utf-8"))
        order = raw.pop("order", 10**6)
        entries.append((order, raw))
    entries.sort(key=lambda pair: pair[0])
    return [item for _, item in entries]


def photo_data_uri(profile):
    path = ROOT / profile["photo"]
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def assemble():
    profile = read_json("profile.json")
    achievements = read_json("achievements.json")["items"]
    categories = read_json("categories.json")["items"]
    pending = read_json("pending.json")
    projects = ordered_folder("projects")
    competitions = ordered_folder("competitions")
    achievement_sets = ordered_folder("achievement-sets")
    pf = {
        "name": profile["name"],
        "handle": profile["handle"],
        "location": profile["location"],
        "role": profile["role"],
        "github": profile["github"],
        "email": profile["email"],
        "photo": photo_data_uri(profile),
        "bio": profile["bio"],
        "achievements": achievements,
        "achievementSets": achievement_sets,
        "projects": projects,
        "competitions": competitions,
        "categories": categories,
        "pendingProjects": pending["pendingProjects"],
        "pendingCompetitions": pending["pendingCompetitions"],
        "skills": profile["skills"],
        "allEntries": projects + competitions,
    }
    return pf


def content_js():
    pf = assemble()
    return "window.PF = " + json.dumps(pf, ensure_ascii=False, indent=2) + ";\n"


def main():
    if "--content" in sys.argv:
        print(content_js(), end="")
        return
    html_template = (ROOT / "src" / "portfolio-template.html").read_text(encoding="utf-8")
    html = html_template.replace("/*CONTENT*/", content_js())
    out = ROOT / "site"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(html, encoding="utf-8")
    print("built site/index.html")


if __name__ == "__main__":
    main()
