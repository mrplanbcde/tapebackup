"""December 2026 blog series for small AI teams, labs and studios (8 posts).

    python3 scripts/blog_posts_2026_12_ai.py

Sources are the reviewed drafts in data/blog-drafts/2026-12-ai-series/*.md
(front matter: slug, title, description; body in Markdown; a SOURCES: block at
the end that is not rendered). Drafted with Antigravity Gemini Neon from the
editorial package, fact-checked 19 December 2026. Cover = assets/og/blog-*.svg
(scripts/og_cards.py). Unlike blog_posts_2026_10.py this leaves other posts'
HTML alone; it rewrites only these posts, the blog listing and the homepage list.
"""

import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import markdown

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_blog_posts as G  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "blog-drafts" / "2026-12-ai-series"
PUBLISHED = date(2026, 12, 19)


def load(path):
    text = path.read_text()
    fm = dict(re.findall(r"^(slug|title|description): (.*)$", text.split("\n---\n", 1)[0], re.M))
    body = text.split(f"# {fm['title']}\n\n", 1)[1].split("\n\nSOURCES:")[0].strip()
    cards = json.loads((ROOT / "assets" / "og" / "cards.json").read_text())
    cover = cards.get(f"/blog/{fm['slug']}", "").replace(".png", ".svg")
    html = markdown.markdown(body, extensions=["tables"])
    if cover:
        html = (f'<figure class="post-cover"><img src="{cover}" alt="{fm["title"]}" width="1200" height="630" '
                f'loading="eager" style="width:100%;height:auto;border-radius:14px"/></figure>') + html
    post = G.Post(slug=fm["slug"], title=fm["title"], description=fm["description"], category="Guide",
                  published=PUBLISHED, minutes=max(3, round(len(body.split()) / 220)), body_html=html)
    assert len(post.title) + len(" | TapeBackup.org") <= 60, post.title
    assert len(post.description) <= 155, (post.slug, len(post.description))
    assert "\u2014" not in text and "\u2013" not in text, post.slug
    return post


def main():
    new = [load(p) for p in sorted(SRC.glob("*.md"))]
    for post in new:
        d = ROOT / "blog" / post.slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(G.render_article(post))
    slugs = {p.slug for p in new}
    others = [G.parse_existing_post(f) for f in sorted((ROOT / "blog").glob("*/index.html")) if f.parent.name not in slugs]
    posts = sorted(others + new, key=lambda x: (x.published, x.slug), reverse=True)
    (ROOT / "blog" / "index.html").write_text(G.render_listing(posts))
    home = [{"href": f"/blog/{p.slug}", "cat": p.category, "date": "Dec 2026", "h": p.title} for p in new[:3]]
    (ROOT / "data" / "home-blog.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site.py")], check=True)
    for p in new:
        print(p.published, p.slug, p.minutes, "min")


if __name__ == "__main__":
    main()
