"""Build the portfolio page from the files in content/site/.

Each section of the site is a file (profile, achievements, categories, pending items)
or a folder with one file per entry (achievement sets, projects, competitions).

Outputs:
  site/index.html   the page (content is also written into the HTML, so it is readable
                    without JavaScript; the interactive screens are unchanged)
  site/llms.txt     a plain-text summary for AI assistants, generated from the same data

Run:  python3 src/build.py                      (writes both files)
      python3 src/build.py --content            (prints the generated window.PF script only)
"""
import base64, html, json, pathlib, sys
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "content" / "site"

# Public address of the site (from site/admin/config.yml, backend.base_url).
SITE_URL = "https://portfolio-sxtym.vercel.app/"

# Copy of the three "About" bullets written in the page script (src/portfolio-template.html).
ABOUT_POINTS = [
    "Builds in Python: Streamlit analytics, terminal apps, command-line tooling.",
    "Builds in the browser: vanilla HTML/CSS/JS, no frameworks, deployed on Vercel.",
    "Competes in quant-finance challenges and practices market-making in the open.",
]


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
        "linkedin": profile.get("linkedin", ""),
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


# ---------- static HTML (same markup the page script writes, produced at build time) ----------

def updated_html():
    """Build date in India time (UTC+05:30). Shown on the page as "Last updated"."""
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    return f'<time datetime="{now:%Y-%m-%d}">{now.day} {now:%B %Y}</time>'


def e(value):
    return html.escape(str(value), quote=True)


def chips(items):
    return "".join(f'<span class="chip">{e(s)}</span>' for s in items)


def links_html(item):
    out = ""
    if item.get("live"):
        out += f'<a href="{e(item["live"])}" target="_blank" rel="noopener">▶ Live</a>'
    if item.get("code"):
        out += f'<a href="{e(item["code"])}" target="_blank" rel="noopener">{{ }} Code</a>'
    return out


def entry_html(item, cats=None):
    badges = f'<span class="tbadge">{e(item.get("date") or "")}</span>'
    cat = (cats or {}).get(item.get("category"), "")
    if cat:
        badges += f'<span class="tbadge cat">{e(cat)}</span>'
    if item.get("kind"):
        badges += f'<span class="kind">{e(item["kind"])}</span>'
    rank = f'<p class="rank">{e(item["rank"])}</p>' if item.get("rank") else ""
    body = f'<p class="sum">{e(item.get("summary", ""))}</p>'
    body += '<div class="blk"><div class="lbl">Highlights</div><ul class="pts">'
    body += "".join(f"<li>{e(x)}</li>" for x in item.get("points", [])) + "</ul></div>"
    body += f'<div class="blk"><div class="lbl">Stack</div><div class="chips">{chips(item.get("stack", []))}</div></div>'
    if links_html(item):
        body += f'<div class="blk links">{links_html(item)}</div>'
    if item.get("caveat"):
        body += f'<p class="note">{e(item["caveat"])}</p>'
    return (f'<article class="tev"><details open><summary><div class="tmeta">{badges}</div>'
            f'<h3>{e(item["title"])}</h3>{rank}</summary><div class="tbody">{body}</div></details></article>')


def timeline_html(items, cats=None):
    ordered = sorted(items, key=lambda p: p.get("start", ""), reverse=True)
    return '<div class="tl">' + "".join(entry_html(p, cats) for p in ordered) + "</div>"


def about_html(pf):
    return ('<h2>About</h2><div class="aboutTop">'
            f'<img class="pf" src="{pf["photo"]}" alt="Photo of Satyam Kumar Singh">'
            f'<p class="lead">{e(pf["bio"])}</p></div>'
            '<div class="box"><ul class="pts">' + "".join(f"<li>{e(x)}</li>" for x in ABOUT_POINTS) + "</ul></div>"
            f'<div class="chips">{chips(pf["skills"])}</div>')


def achievements_html(pf):
    parts = ['<section id="achievements"><h2>Achievements</h2>']
    for s in pf["achievementSets"]:
        kpi_boxes = []
        for k in s["kpis"]:
            of = f' <span style="font-size:18px">{e(k["of"])}</span>' if k.get("of") else ""
            cls = "big long" if len(k["big"]) >= 6 else "big"
            kpi_boxes.append(f'<div class="box"><div class="{cls}">{e(k["big"])}{of}</div>'
                             f'<div class="hi">{e(k.get("label", ""))}</div></div>')
        kpis = "".join(kpi_boxes)
        lines = "".join(f"<li>{e(x)}</li>" for x in s["lines"])
        caveat = f'<p class="caveat">{e(s["caveat"])}</p>' if s.get("caveat") else ""
        parts.append(
            '<article class="tev"><div class="box">'
            f'<p><span class="tag">{e(s["tag"])}</span> <span class="hi">{e(s["title"])}</span> '
            f'<span class="st">{e(s["status"])}</span></p>'
            f'<p class="sum">{e(s.get("headline", ""))}</p>'
            f'<div class="ach">{kpis}</div><ul class="pts">{lines}</ul>{caveat}</div></article>')
    parts.append("</section>")
    return "".join(parts)


def projects_html(pf):
    cats = {c["id"]: c["label"] for c in pf["categories"]}
    return ('<section id="projects"><h2>Projects</h2><p class="lead sm">Newest first.</p>'
            + timeline_html(pf["projects"], cats) + "</section>")


def competitions_html(pf):
    return ('<section id="competitions"><div class="secHead"><h2>Competitions</h2>'
            '<a class="hmLink" href="heatmap.html">View as heatmap <span aria-hidden="true">↗</span></a></div>'
            '<p class="lead sm">Newest first.</p>' + timeline_html(pf["competitions"]) + "</section>")


def skills_html(pf):
    return f'<section id="skills"><h2>Skills</h2><div class="chips" style="margin-top:0">{chips(pf["skills"])}</div></section>'


def contact_html(pf):
    return ('<section id="contact"><h2>Contact</h2><p class="lead">Want to talk Python, trading practice tools, '
            'or a small weird project? Start here.</p>'
            f'<p class="links"><a href="{e(pf["github"])}" target="_blank" rel="noopener">GitHub</a>'
            + (f'<a href="{e(pf["linkedin"])}" target="_blank" rel="noopener">LinkedIn</a>' if pf.get("linkedin") else "")
            + f'<a href="mailto:{e(pf["email"])}">Email</a></p></section>')


def noscript_html(pf):
    nav = ('<nav aria-label="Sections"><ul>'
           '<li><a href="#achievements">Achievements</a></li>'
           '<li><a href="#projects">Projects</a></li>'
           '<li><a href="#competitions">Competitions</a></li>'
           '<li><a href="#skills">Skills</a></li>'
           '<li><a href="#contact">Contact</a></li>'
           '<li><a href="heatmap.html">Competition heatmap</a></li>'
           "</ul></nav>")
    return ('<noscript><div class="wrap static-content">' + nav
            + achievements_html(pf) + projects_html(pf) + competitions_html(pf)
            + skills_html(pf) + contact_html(pf) + "</div></noscript>")


def description(pf):
    text = (f'{pf["name"]}: Python and quant-finance projects, terminal apps, trading practice, '
            "and competition results, with a heatmap of deadlines and events.")
    assert 70 <= len(text) <= 165, f"meta description is {len(text)} characters"
    return text


def seo_head(pf):
    desc = description(pf)
    person = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": pf["name"],
        "jobTitle": pf["role"],
        "url": SITE_URL,
        "sameAs": [u for u in [pf["github"], pf.get("linkedin")] if u],
        "knowsAbout": pf["skills"],
        "description": pf["bio"],
    }
    person_json = json.dumps(person, ensure_ascii=False).replace("</", "<\\/")
    return (f'<meta name="description" content="{e(desc)}">\n'
            f'<link rel="canonical" href="{SITE_URL}">\n'
            f'<meta property="og:type" content="website">\n'
            f'<meta property="og:title" content="{e(pf["name"])}">\n'
            f'<meta property="og:description" content="{e(desc)}">\n'
            f'<meta property="og:url" content="{SITE_URL}">\n'
            f'<script type="application/ld+json">{person_json}</script>')


def llms_txt(pf):
    desc = description(pf)
    lines = [f"# {pf['name']}", "", f"> {desc}", "",
             f"Site: {SITE_URL}", "", "## Projects", ""]
    for p in sorted(pf["projects"], key=lambda p: p.get("start", ""), reverse=True):
        lines.append(f"- {p['title']} ({p.get('date', '')}): {p.get('summary', '')}")
    lines += ["", "## Competitions", ""]
    for c in sorted(pf["competitions"], key=lambda c: c.get("start", ""), reverse=True):
        extra = f" — {c['rank']}" if c.get("rank") else ""
        lines.append(f"- {c['title']} ({c.get('date', '')}){extra}")
    lines += ["", "## Pages", "",
              f"- [Portfolio]({SITE_URL}): projects, achievements, competitions, skills and contact",
              f"- [Competition heatmap]({SITE_URL}heatmap.html): deadlines, events and results by day", ""]
    return "\n".join(lines)


def render_page(pf):
    template = (ROOT / "src" / "portfolio-template.html").read_text(encoding="utf-8")
    replacements = {
        "<!--SEO-->": seo_head(pf),
        "<!--ROLE-->": e(pf["role"] + " · " + pf["location"]),
        "<!--ABOUT-->": about_html(pf),
        "<!--UPDATED-->": updated_html(),
        "<!--NOSCRIPT-->": noscript_html(pf),
        "/*CONTENT*/": content_js(),
    }
    for marker, value in replacements.items():
        count = template.count(marker)
        assert count == 1, f"{marker} appears {count} times in the template"
        template = template.replace(marker, value)
    return template


def main():
    if "--content" in sys.argv:
        print(content_js(), end="")
        return
    pf = assemble()
    out = ROOT / "site"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(render_page(pf), encoding="utf-8")
    (out / "llms.txt").write_text(llms_txt(pf), encoding="utf-8")
    print("built site/index.html and site/llms.txt")


if __name__ == "__main__":
    main()
