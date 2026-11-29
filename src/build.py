"""Build the portfolio page: inline src/content.js into src/portfolio-template.html.
Output: site/index.html"""
import pathlib

root = pathlib.Path(__file__).resolve().parent
site = root.parent / "site"
site.mkdir(exist_ok=True)
content = (root / "content.js").read_text(encoding="utf-8")
html = (root / "portfolio-template.html").read_text(encoding="utf-8").replace("/*CONTENT*/", content)
(site / "index.html").write_text(html, encoding="utf-8")
print("built site/index.html")
