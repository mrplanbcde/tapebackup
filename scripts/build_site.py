"""Build every generated page, then refresh metadata, sitemap and llms files.

    python3 scripts/build_site.py

Blog posts and Q&A pages are hand-published HTML; this script only rewrites
their <title>, description and social tags from data/meta-overrides.json.
Everything under lto-tape-price-trend/, the guides, tools and homepage are
fully generated. Needs beautifulsoup4 (pip install beautifulsoup4).
"""

import glob
from pathlib import Path
import html
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import build_articles  # noqa: E402
import build_guides  # noqa: E402
import build_pages  # noqa: E402
import build_prices  # noqa: E402
import i18n  # noqa: E402
import markets  # noqa: E402
import shutil  # noqa: E402
import site_shell  # noqa: E402
import videos  # noqa: E402
import chatbot  # noqa: E402
import page_figures  # noqa: E402
import jsvideo  # noqa: E402
import advisor_page  # noqa: E402
import build_storage  # noqa: E402
import build_parts  # noqa: E402
import build_badges  # noqa: E402
from site_shell import GENS, ROOT, SITE, esc, slug_for  # noqa: E402


def rel(*p):
    return os.path.join(ROOT, *p)


BLOG_TEXT_FIXES = {
    "blog/index.html": [
        ("<h1>Recent articles about real-world LTO backup workflows</h1>", "<h1>LTO Tape Backup Blog: Real-World Tape Workflows</h1>"),
        ("<p>Clearer titles, direct links, and standalone article pages for the latest TapeBackup.org posts on LTO media, restore workflows, offsite rotation, and the messy practical side of tape.</p>",
         "<p>Field notes on running LTO tape: used drives and libraries, backup software, offsite rotation, home archives, and the restores that go wrong.</p>"),
        ('<span class="signal-chip">Static archive</span>', '<span class="signal-chip">Offsite rotation</span>'),
        ('<span class="signal-chip">Direct article routing</span>', '<span class="signal-chip">Used drives and libraries</span>'),
        ('<p class="panel-label">Reader note</p>', '<p class="panel-label">Looking for prices?</p>'),
        ('<p class="panel-copy">This blog index is now published as a static page so the listing always shows the intended human-readable titles instead of falling back to slug strings.</p>',
         '<p class="panel-copy">Current LTO-6 to LTO-10 tape and drive prices are in the <a href="/lto-tape-price-trend">LTO price tracker</a>; buying advice is in the <a href="/lto-tape">LTO tape guide</a>.</p>'),
    ],
}
# One drawing per post, inserted after the first paragraph of the article body (see scripts/draw_figures.py).
BLOG_FIGURES = {
    "offsite-tape-backups-still-beat-most-good-enough-plans": ("offsite-tape-rotation.svg", 960, 440,
        "Tapes leave the building, travel to a vault and rotate back, outside the blast radius",
        "Offsite rotation: cartridges leave the site, sit in a vault outside the blast radius of a fire, flood or attack, and rotate back on a schedule."),
    "backup-strategy-gets-serious-when-your-archive-outgrows-disks": ("loose-disks-vs-tape.svg", 960, 420,
        "A pile of loose disks next to a neat case of LTO cartridges",
        "Loose disks pile up with no catalogue and no rotation; the same archive on LTO fits in one case of labelled cartridges."),
}
BLOG_INDEX_FIGURE = ("lto-cartridge-shelf.svg", 960, 300, "LTO cartridges on a shelf")


def blog_fixes():
    n = 0
    for rel_path, pairs in BLOG_TEXT_FIXES.items():
        f = rel(*rel_path.split("/"))
        s = open(f, encoding="utf-8").read()
        new = s
        for a, b in pairs:
            new = new.replace(a, b)
        name, w, h, alt = BLOG_INDEX_FIGURE
        if name not in new:
            new = new.replace('<section class="listing-grid"', f'<figure class="page-figure"><img src="/assets/figures/{name}" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"></figure>\n<section class="listing-grid"', 1)
        if new != s:
            open(f, "w", encoding="utf-8").write(new)
            n += 1
    for slug, (name, w, h, alt, cap) in BLOG_FIGURES.items():
        f = rel("blog", slug, "index.html")
        s = open(f, encoding="utf-8").read()
        if name in s:
            continue
        fig = f'<figure class="page-figure"><img src="/assets/figures/{name}" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"><figcaption>{esc(cap)}</figcaption></figure>'
        s = re.sub(r'(<section class="article-body"><p>.*?</p>)', lambda m: m.group(1) + fig, s, count=1, flags=re.S)
        open(f, "w", encoding="utf-8").write(s)
        n += 1
    return n


OLD_BLOG_HEADER = re.compile(r'<header class="topbar">.*?</header>', re.S)


def blog_site_header():
    """Hand-published blog pages: swap the old unstyled header for the site header and its styles."""
    n = 0
    for f in glob.glob(rel("blog", "index.html")) + glob.glob(rel("blog", "*", "index.html")):
        s = open(f, encoding="utf-8").read()
        new = OLD_BLOG_HEADER.sub(lambda m: site_shell.header(), s, count=1)
        if 'href="/blog-header.css"' not in new:
            new = new.replace('<link rel="stylesheet" href="/blog-static.css" />',
                              '<link rel="stylesheet" href="/blog-header.css" />\n    <link rel="stylesheet" href="/blog-static.css" />', 1)
        if new != s:
            open(f, "w", encoding="utf-8").write(new)
            n += 1
    return n


def apply_meta_overrides():
    with open(rel("data", "meta-overrides.json"), encoding="utf-8") as f:
        overrides = json.load(f)
    changed = 0
    for path, meta in overrides.items():
        file = rel(path.lstrip("/"), "index.html")
        if not os.path.exists(file):
            raise SystemExit(f"meta override for missing page: {path}")
        s = open(file, encoding="utf-8").read()
        t, d = esc(meta["title"]), esc(meta["description"])
        new = re.sub(r"<title>.*?</title>", f"<title>{t}</title>", s, count=1, flags=re.S)
        new = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{d}"', new, count=1)
        for prop, val in (("og:title", t), ("og:description", d)):
            new = re.sub(rf'<meta property="{prop}" content="[^"]*"', f'<meta property="{prop}" content="{val}"', new, count=1)
        for name, val in (("twitter:title", t), ("twitter:description", d)):
            new = re.sub(rf'<meta name="{name}" content="[^"]*"', f'<meta name="{name}" content="{val}"', new, count=1)
        if path == "/blog" and "application/ld+json" not in new:
            posts = []
            for p in sorted(glob.glob(rel("blog", "*", "index.html"))):
                ps = open(p, encoding="utf-8").read()
                h = re.search(r'"headline":"(.*?)","', ps)
                slug = p.split(os.sep)[-2]
                posts.append({"@type": "BlogPosting", "headline": json.loads('"' + h.group(1) + '"') if h else slug, "url": f"{SITE}/blog/{slug}"})
            ld = {"@context": "https://schema.org", "@type": "Blog", "name": "TapeBackup.org Blog", "url": f"{SITE}/blog", "blogPost": posts}
            new = new.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n  </head>", 1)
        if new != s:
            open(file, "w", encoding="utf-8").write(new)
            changed += 1
    return changed


def apply_metadata_adjustments():
    """Apply route-specific metadata after market and language rendering."""
    adjustments = json.loads(Path(rel("data", "seo-metadata.json")).read_text(encoding="utf-8"))
    for path, meta in adjustments.items():
        file = Path(rel(path.lstrip("/"), "index.html"))
        source = file.read_text(encoding="utf-8")
        head, rest = source.split("</head>", 1)
        title = meta.get("title")
        description = meta.get("description")
        if suffix := meta.get("description_suffix"):
            tag = re.search(r'<meta\b(?=[^>]*\bname="description")[^>]*\bcontent="([^"]*)"', head)
            if not tag:
                raise ValueError(f"Missing description on {path}")
            current = html.unescape(tag[1]).strip()
            if len(current) < 120:
                separator = "" if current.endswith(("。", "！", "？")) else " "
                description = current + separator + suffix
        if title:
            head = re.sub(r"<title>.*?</title>", lambda _: f"<title>{esc(title)}</title>", head, count=1, flags=re.S)
        if description is not None:
            for attr, key in (("property", "og:description"), ("name", "twitter:description"), ("name", "description")):
                head = re.sub(
                    rf'(<meta\b(?=[^>]*\b{attr}="{key}")[^>]*\bcontent=")[^"]*(")',
                    lambda m: m[1] + esc(description) + m[2], head, count=1,
                )
        updated = head + "</head>" + rest
        if updated != source:
            file.write_text(updated, encoding="utf-8")


def apply_qa_noindex():
    """Noindex off-topic Q&A pages listed in data/qa-noindex.json (reversible: remove a slug and rebuild)."""
    slugs = set(json.load(open(rel("data", "qa-noindex.json"), encoding="utf-8"))["slugs"])
    for f in glob.glob(rel("tape-q-and-a", "*", "index.html")):
        slug = f.split(os.sep)[-2]
        s = open(f, encoding="utf-8").read()
        want = "noindex, follow" if slug in slugs else "index, follow"
        new = re.sub(r'<meta name="robots" content="[^"]*"', f'<meta name="robots" content="{want}"', s, count=1)
        if new != s:
            open(f, "w", encoding="utf-8").write(new)
    return slugs


PANEL_RE = re.compile(r'<p class="panel-label">(?:Reader note|Why this page exists|Short answer|In short)</p>\s*<p class="panel-copy">.*?</p>', re.S)

GUIDE_LINKS = [
    (("price", "cheap", "cost", "buy", "dollar", "500", "000"), "/lto-tape-price-trend", "Current LTO tape prices"),
    (("software", "script", "linux", "built"), "/best-tape-backup-software", "Best tape backup software in 2026"),
    (("drive", "sas", "rogue", "lto-6", "lto-8", "paperweight"), "/why-tape/lto-tape-drive", "How LTO tape drives work"),
    (("offsite", "archive", "strategy", "disks", "hard"), "/why-tape/lto-vs-hdd", "LTO tape vs HDD for long-term storage"),
    (("home", "libraries", "used"), "/resources/cheap-lto-tapes", "How to buy used LTO tapes safely"),
]


def first_sentences(text, limit=320):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    out = ""
    for part in parts:
        if len(out) + len(part) > limit and out:
            break
        out = (out + " " + part).strip()
    return out


def answer_first_panels():
    """AEO: swap the boilerplate hero side panel for a quotable short answer (Q&A) or summary (blog)."""
    changed = 0
    for f in glob.glob(rel("tape-q-and-a", "*", "index.html")) + glob.glob(rel("blog", "*", "index.html")):
        s = open(f, encoding="utf-8").read()
        if "/tape-q-and-a/" in f:
            block = re.search(r'<div class="answer-copy">(.*?)</div>', s, re.S)
            paras = [html.unescape(re.sub(r"<[^>]+>", "", p)).strip() for p in re.findall(r"<p>(.*?)</p>", block.group(1), re.S)] if block else []
            if not paras:
                continue
            label, text = "Short answer", first_sentences(" ".join(paras))
        else:
            m = re.search(r'<meta name="description" content="([^"]*)"', s) or re.search(r'<meta content="([^"]*)" name="description"', s)
            label, text = "In short", html.unescape(m.group(1)) if m else ""
        new = PANEL_RE.sub(lambda _: f'<p class="panel-label">{label}</p>\n            <p class="panel-copy">{esc(text)}</p>', s, count=1)
        if new != s:
            open(f, "w", encoding="utf-8").write(new)
            changed += 1
    return changed


def blog_related_links():
    """Internal linking: every post links to 3 related posts and 2 matching guides (posts had only the blog index linking in)."""
    posts = {}
    for f in glob.glob(rel("blog", "*", "index.html")):
        slug = f.split(os.sep)[-2]
        s = open(f, encoding="utf-8").read()
        h = re.search(r'"headline":"(.*?)","description"', s, re.S)
        title = json.loads('"' + h.group(1) + '"') if h else slug
        d = re.search(r'<meta name="description" content="([^"]*)"', s)
        text = (title + " " + (html.unescape(d.group(1)) if d else "")).lower()
        stop = {"about", "their", "there", "these", "those", "which", "while", "where", "until", "being", "every", "still", "really", "without", "because", "people"}
        posts[slug] = (f, title, set(w for w in re.findall(r"[a-z0-9-]+", text) if len(w) > 4 and w not in stop))
    for slug, (f, title, words) in posts.items():
        others = sorted((len(words & w2), s2) for s2, (_, _, w2) in posts.items() if s2 != slug)
        picks = [s2 for _, s2 in reversed(others)][:3]
        guides = [(u, t) for keys, u, t in GUIDE_LINKS if any(k in slug for k in keys)][:2] or [("/lto-tape-price-trend", "Current LTO tape prices"), ("/why-tape", "Why use tape storage")]
        items = "".join(f'<li><a href="/blog/{p}">{esc(posts[p][1])}</a></li>' for p in picks) + "".join(f'<li><a href="{u}">{esc(t)}</a></li>' for u, t in guides)
        html_block = f'<!-- related:start --><section class="related-reading" style="max-width:760px;margin:2.5rem auto 0;padding:0 1rem"><h2>Related on TapeBackup</h2><ul>{items}</ul></section><!-- related:end -->'
        s = open(f, encoding="utf-8").read()
        s = re.sub(r"\s*<!-- related:start -->.*?<!-- related:end -->", "", s, flags=re.S)
        s = re.sub(r"\n(?:[ \t]*\n)+([ \t]*</main>)", r"\n\1", s)
        if "</main>" in s:
            s = s.replace("</main>", html_block + "\n      </main>", 1)
        else:
            s = s.replace("<footer", html_block + "\n<footer", 1)
        open(f, "w", encoding="utf-8").write(s)
    return len(posts)


NETWORK_SKIP_DIRS = {"data", "node_modules", ".build", ".git", ".vercel"} | set(i18n.LANGS)
NETWORK_ROW_RE = re.compile(r'<div class="footer-net">.*?</div></div>', re.S)


def network_footer(root=ROOT):
    """Sister-site row (site_shell.network_row) on pages that do not use site_shell.footer():
    the home template's footer, Q&A pages' old footer, and the blog, which has no footer at all.
    A row already on a page is replaced, so editing NETWORK_SITES and rebuilding updates every page."""
    row = site_shell.network_row()
    n = 0
    for dirpath, dirs, files in os.walk(root):
        if dirpath == root:
            dirs[:] = [d for d in dirs if d not in NETWORK_SKIP_DIRS]
        for name in files:
            if not name.endswith(".html"):
                continue
            f = os.path.join(dirpath, name)
            s = open(f, encoding="utf-8").read()
            if "</body>" not in s:
                continue
            if 'class="footer-net"' in s:
                new = NETWORK_ROW_RE.sub(lambda _: row, s, count=1)
            elif '<div class="footer-bot">' in s:
                new = s.replace('<div class="footer-bot">', row + '\n<div class="footer-bot">', 1)
            elif "</footer>" in s:
                new = s.replace("</footer>", f'<div class="wrap">{row}</div></footer>', 1)
            else:
                new = s.replace("</body>", f'<footer class="footer footer-slim"><div class="wrap">{row}</div></footer>\n</body>', 1)
            if new != s:
                open(f, "w", encoding="utf-8").write(new)
                n += 1
    return n


LEGACY_QA_SCHEMA = re.compile(
    r'[ \t]*<script\b(?=[^>]*\sdata-qa-schema(?:\s|=|>))[^>]*>.*?</script>\n?',
    re.S,
)


def remove_legacy_qa_schema():
    """Keep the FAQ markup generated for editorial answers and drop legacy QAPage blocks."""
    changed = 0
    for file in Path(rel("tape-q-and-a")).glob("*/index.html"):
        source = file.read_text(encoding="utf-8")
        updated = LEGACY_QA_SCHEMA.sub("", source)
        if updated != source:
            file.write_text(updated, encoding="utf-8")
            changed += 1
    return changed


def git_date(file):
    """Day of the last commit that changed the page itself. Header and footer changes are committed as "[sitewide] ..." and do not count."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--invert-grep", "--grep=^\\[sitewide\\]", "--", file], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return out or None
    except Exception:
        return None


def page_date(file, default):
    s = open(file, encoding="utf-8").read()
    m = re.search(r'"dateModified":\s*"(\d{4}-\d{2}-\d{2})', s)
    dates = [d for d in (m.group(1) if m else None, git_date(os.path.relpath(file, ROOT))) if d]
    return max(dates) if dates else default  # the later of the stated date and the last commit that changed the page


def build_sitemap(today):
    entries = []

    def add(path, file, prio, freq):
        entries.append((path, page_date(file, today), prio, freq))

    idx = lambda path: rel("index.html") if path == "/" else rel(path.lstrip("/"), "index.html")
    add("/", idx("/"), "1.0", "weekly")
    add("/lto-tape-price-trend", idx("/lto-tape-price-trend"), "0.9", "monthly")
    for gen in GENS:
        add(f"/lto-tape-price-trend/{slug_for(gen)}", idx(f"/lto-tape-price-trend/{slug_for(gen)}"), "0.9", "monthly")
    add("/lto-tape-price-trend/history", idx("/lto-tape-price-trend/history"), "0.7", "monthly")
    hist = json.load(open(rel("data", "price-history.json"), encoding="utf-8"))
    for snap in hist["snapshots"]:
        entries.append((f"/lto-tape-price-trend/{snap['slug']}", snap["published"], "0.5", "yearly"))
    for path in ["/resources/lto-tape-migration", "/resources/tape-storage-market", "/comparisons/tape-vs-cloud-5-year-cost", "/backup-calculator", "/backup-software-finder", "/tape-archive-advisor", "/lto-storage", "/resources/how-to-store-lto-tapes", "/resources/how-to-back-up-to-tape", "/lto-part-numbers", "/lto-tape-library/hpe-msl2024", "/lto-tape-library/hpe-msl3040", "/lto-tape-library/hpe-msl4048", "/lto-tape-library/hpe-msl6480", "/lto-tape-library/ibm-ts2900", "/lto-tape-library/ibm-ts4300", "/resources/owc-lto-tape-drives", "/comparisons/lto-vs-object-storage", "/best-tape-backup-software", "/why-tape", "/why-tape/lto-tape-drive", "/why-tape/lto-vs-hdd", "/lto-tape", "/lto-tape-capacity", "/lto-tape-library", "/lto-tape-news", "/resources/ltfs", "/resources/lto-tape-data-recovery", "/why-tape/lto-tape-lifespan", "/resources/lto-cleaning-tapes-and-labels",
                
                 "/comparisons", "/lto-tape-brand", "/resources", "/resources/cheap-lto-tapes", "/resources/tape-backup-software/catalogicdpx", "/about", "/contact"]:
        add(path, idx(path), "0.7", "monthly")
    add("/blog", rel("blog", "index.html"), "0.8", "weekly")
    for f in sorted(glob.glob(rel("blog", "*", "index.html"))):
        add("/blog/" + f.split(os.sep)[-2], f, "0.7", "monthly")
    add("/tape-q-and-a", rel("tape-q-and-a", "index.html"), "0.8", "monthly")
    noindex = set(json.load(open(rel("data", "qa-noindex.json"), encoding="utf-8"))["slugs"])
    for f in sorted(glob.glob(rel("tape-q-and-a", "*", "index.html"))):
        if f.split(os.sep)[-2] in noindex:
            continue
        add("/tape-q-and-a/" + f.split(os.sep)[-2], f, "0.5", "yearly")

    for path, _, _, _ in entries:
        file = idx(path)
        assert os.path.exists(file), f"sitemap entry without a file: {path}"
    langs = published_langs()

    def alternates(p):
        if p not in i18n.SCOPE_SET or not langs:
            return ""
        links = [f'    <xhtml:link rel="alternate" hreflang="{i18n.LANG_META.get(c, {}).get("hreflang", c)}" href="{i18n.lang_url(p, c)}"/>' for c in ["en"] + langs]
        links.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{i18n.lang_url(p, "en")}"/>')
        return "\n".join(links) + "\n"

    urls = []
    for p, d, pr, fq in entries:
        urls.append(f"  <url>\n    <loc>{i18n.lang_url(p, 'en')}</loc>\n    <lastmod>{d}</lastmod>\n    <changefreq>{fq}</changefreq>\n    <priority>{pr}</priority>\n{alternates(p)}  </url>\n")
        if p in i18n.SCOPE_SET:
            for lang in langs:
                urls.append(f"  <url>\n    <loc>{i18n.lang_url(p, lang)}</loc>\n    <lastmod>{d}</lastmod>\n    <changefreq>{fq}</changefreq>\n    <priority>{pr}</priority>\n{alternates(p)}  </url>\n")
    with open(rel("sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "".join(urls) + "</urlset>\n")
    return len(urls)


def llms_blog_posts():
    """Blog posts for llms.txt, newest first (title and description from each post's own metadata)."""
    import generate_blog_posts as G
    posts = [G.parse_existing_post(Path(f)) for f in glob.glob(rel("blog", "*", "index.html"))]
    return sorted(posts, key=lambda p: (p.published, p.slug), reverse=True)


def build_llms(current):
    P = build_prices
    g = current["generations"]
    lines = [
        "# TapeBackup.org: LTO Tape Backup and Price Tracker",
        "",
        "> Reference for LTO (Linear Tape-Open) tape backup: current LTO-6 to LTO-10 cartridge and drive prices from seller listings, price history since September 2025, buying guides, backup software comparisons and short technical answers.",
        "",
        f"## Current LTO prices ({P.CURRENT_LABEL}, checked {P.CURRENT_DATE_TEXT})",
    ]
    for gen in GENS:
        x = g[gen]
        drive = []
        if (x.get("driveInternal") or {}).get("low") is not None:
            drive.append(f"internal drive {P.rng(x['driveInternal'], False)}")
        if (x.get("driveExternal") or {}).get("low") is not None:
            drive.append(f"external drive {P.rng(x['driveExternal'], False)}")
        lines.append(f"- [{gen} price guide]({SITE}/lto-tape-price-trend/{slug_for(gen)}): {x['nativeTB']:g} TB native; cartridge {P.rng(x['cartridge'], True)} ({P.per_tb(x['cartridge'])} per TB); WORM {P.rng(x.get('worm', {}), True)}; " + ("; ".join(drive) or "no new standalone drive listed") + ".")
    lines.append(f"- LTO-10 40 TB cartridge: {P.rng(g['LTO-10']['cartridge40TB'], True)} ({P.per_tb(g['LTO-10']['cartridge40TB'])} per TB). LTO-10 drives are full height only and do not read older generations.")
    lines += [
        "",
        "## Core pages",
        f"- [LTO price tracker]({SITE}/lto-tape-price-trend): all generations side by side with method and market notes.",
        f"- [LTO price history]({SITE}/lto-tape-price-trend/history): archived snapshots from September 2025 onward.",
        f"- [Backup calculator]({SITE}/backup-calculator): tape, disk or cloud recommendation with cartridge count and media cost.",
        f"- [Tape backup software finder]({SITE}/backup-software-finder) and [best tape backup software 2026]({SITE}/best-tape-backup-software).",
        f"- [LTO storage explained]({SITE}/lto-storage): how LTO tape storage works, the parts of a tape storage system, capacity and cost per TB; [how to store LTO tapes]({SITE}/resources/how-to-store-lto-tapes): temperature, humidity, cases, cabinets, racks and offsite rotation.",
        f"- [OWC LTO tape drives]({SITE}/resources/owc-lto-tape-drives): OWC Mercury Pro and Archive Pro; [LTO vs object storage]({SITE}/comparisons/lto-vs-object-storage): tape against S3, Wasabi and Glacier, plus S3-to-tape gateways.",
        f"- [Tape archive advisor]({SITE}/tape-archive-advisor): describe your LTO archive and get a ranked shortlist of 14 tape archive products (HSM, S3 to tape gateways, media archives) scored by the Tape Archive Software Ledger 2026, with a suggested setup and steps.",
        f"- [Why tape]({SITE}/why-tape), [LTO tape explained]({SITE}/lto-tape), [LTO capacity chart]({SITE}/lto-tape-capacity), [LTO tape drive buying guide]({SITE}/why-tape/lto-tape-drive), [LTO tape libraries]({SITE}/lto-tape-library), [LTFS]({SITE}/resources/ltfs), [LTO tape data recovery]({SITE}/resources/lto-tape-data-recovery), [LTO tape lifespan]({SITE}/why-tape/lto-tape-lifespan), [LTO tape news]({SITE}/lto-tape-news), [LTO vs HDD]({SITE}/why-tape/lto-vs-hdd), [LTO tape brands]({SITE}/lto-tape-brand).",
        f"- [Tape Q&A]({SITE}/tape-q-and-a) and [blog]({SITE}/blog).",
        f"- [Tape vs cloud 5-year cost]({SITE}/comparisons/tape-vs-cloud-5-year-cost) and [tape, disk and cloud compared]({SITE}/comparisons).",
        f"- [Contact and volume quotes]({SITE}/contact): tell us how many cartridges you need for a special discount.",
        "",
        "## Buyer guides and analysis",
    ] + [f"- [{p.title}]({SITE}/blog/{p.slug}) ({p.published.isoformat()}): {p.description}" for p in llms_blog_posts()[:12]] + [
        "",
        "## Videos",
        f"- YouTube channel: https://www.youtube.com/@lida4ever",
    ] + [f"- [{v['title']}](https://youtu.be/{v['id']}): {v['desc']} Embedded on {SITE}/{path}." for path, v in videos.items()] + [
        "",
        "## Languages",
        f"- English (US prices in USD) at {SITE}/; " + "; ".join(f"{i18n.load_langs().get(l, {}).get('name', l)} at {SITE}/{l}/" + (" (US prices in USD)" if markets.LANG_TO_MARKET.get(l) == "us" else "") for l in published_langs()) + ". The European editions show local seller prices in local currency.",
        "",
        "## Full data",
        f"- [llms-full.txt]({SITE}/llms-full.txt): every current listing with seller and part number, plus the price history table.",
        "",
    ]
    open(rel("llms.txt"), "w", encoding="utf-8").write("\n".join(lines))

    full = ["# TapeBackup.org LTO price data", "", f"Checked {P.CURRENT_DATE_TEXT}. New items, USD, listed price before tax and shipping.", ""]
    for gen in GENS:
        x = g[gen]
        full.append(f"## {gen} ({x['nativeTB']:g} TB native)")
        for key, label in (("cartridge", "Cartridge"), ("cartridge40TB", "40 TB cartridge"), ("worm", "WORM cartridge"), ("driveInternal", "Internal drive"), ("driveExternal", "External drive")):
            item = x.get(key)
            if not item or not item.get("datapoints"):
                continue
            full.append(f"### {label}: {P.rng(item, key.startswith('cart') or key == 'worm')}")
            full.append("| Part | Seller | Price | Note |")
            full.append("| --- | --- | --- | --- |")
            for d in sorted(item["datapoints"], key=lambda d: d["price"]):
                full.append(f"| {d.get('sku', '')} | {d['seller']} | ${d['price']:,.2f} | {P.clean_note(d.get('note'))} |")
            full.append("")
    hist = json.load(open(rel("data", "price-history.json"), encoding="utf-8"))
    full.append("## Cartridge price history")
    head = ["Generation", P.CURRENT_LABEL] + [s["label"] for s in hist["snapshots"]]
    full.append("| " + " | ".join(head) + " |")
    full.append("|" + " --- |" * len(head))
    for gen in ["LTO-5"] + GENS:
        cur = g.get(gen)
        row = [gen, P.rng(cur["cartridge"], True) if cur else ""] + [s.get("cartridges", {}).get(gen, {}).get("range", "") for s in hist["snapshots"]]
        full.append("| " + " | ".join(row) + " |")
    full.append("")
    full.append("## Market notes")
    for n in current["marketNotes"]:
        full.append(f"- {n['text']} ({n['url']})")
    full.append("")
    full.append("## Buyer guides and analysis")
    for post in llms_blog_posts():
        lead = re.search(r"<p><strong>(.*?)</strong></p>", post.body_html, re.S)
        answer = html.unescape(re.sub(r"<[^>]+>", "", lead.group(1))).strip() if lead else ""
        if len(answer) < 80:  # a bolded title or pull quote, not an answer
            answer = post.description
        full.append(f"- {post.title} ({SITE}/blog/{post.slug}, {post.published.isoformat()}): {answer}")
    full.append("")
    full.append("## Videos")
    for path, v in videos.items():
        full.append(f"- {v['title']}: https://youtu.be/{v['id']} (on {SITE}/{path}). {v['desc']}")
    full.append("")
    full.append("## Volume quotes")
    full.append(f"- Cartridge price tables on each generation page include a quote row: tell us how many cartridges you need at {SITE}/contact and we send a special discount.")
    open(rel("llms-full.txt"), "w", encoding="utf-8").write("\n".join(full) + "\n")


def published_langs():
    cfg = i18n.load_langs()
    return [l for l in i18n.LANGS if cfg.get(l, {}).get("indexable")]


def build_languages():
    """Build each European market into .build/<lang>, then translate into /<lang>/."""
    report = []
    langs = published_langs()
    built = []
    for lang in i18n.LANGS:
        code = markets.LANG_TO_MARKET[lang]
        if not os.environ.get("TB_FAKE_EU") and not os.path.exists(os.path.join(markets.DATA, markets.MARKETS[code]["file"])):
            report.append(f"{lang}: skipped, no price data yet")
            continue
        stage = os.path.join(i18n.STAGE, lang)
        shutil.rmtree(stage, ignore_errors=True)
        site_shell.set_out_root(stage)
        try:
            _, cur = build_prices.build_all(code)
            build_pages.build_all(cur)
            build_articles.build_all(cur)
            build_guides.build_all(cur)
            build_storage.build_all(cur)
            build_parts.build_all(cur)
            page_figures.add_figures(stage)
            jsvideo.add_clips(stage)
        finally:
            site_shell.set_out_root(ROOT)
        for path in i18n.SCOPE_STATIC:
            src = rel("index.html" if path == "/" else path.lstrip("/") + "/index.html")
            dst = os.path.join(stage, "index.html" if path == "/" else path.lstrip("/") + "/index.html")
            if os.path.exists(src):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
        network_footer(stage)
        shutil.rmtree(os.path.join(ROOT, lang), ignore_errors=True)
        written, total, missing = i18n.render_language(lang, langs)
        built.append(lang)
        report.append(f"{lang}: {len(written)} pages, {total - missing}/{total} segments translated" + ("" if lang in langs else " (noindex)"))
    build_prices.set_market("us")
    i18n.add_alternates_to_english(langs)
    return report


def blog_card_summaries():
    """Some cards in the blog list held a piece of page markup before the summary. Keep only the summary."""
    p = rel("blog", "index.html")
    with open(p, encoding="utf-8") as f:
        s = f.read()
    s, n = re.subn(r'<p>width=device-width(?:(?!</p>).)*?&lt;meta content="((?:(?!</p>)[^"])*)</p>', r"<p>\1</p>", s, flags=re.S)
    if n:
        with open(p, "w", encoding="utf-8") as f:
            f.write(s)
    return n


def main():
    price_paths, current = build_prices.build_all()
    build_badges.build_all(current)
    page_paths = build_pages.build_all(current) + build_articles.build_all(current) + build_guides.build_all(current) + build_storage.build_all(current) + build_parts.build_all(current) + advisor_page.build_all()
    n = apply_meta_overrides()
    print(f"figure files: {page_figures.write_files()}, figures placed on pages: {page_figures.add_figures(ROOT)}, JS clips: {jsvideo.add_clips(ROOT)}")
    print(f"blog fixes: {blog_fixes()}, blog headers: {blog_site_header()}, card summaries: {blog_card_summaries()}")
    apply_qa_noindex()
    print(f"legacy QAPage markup removed from: {remove_legacy_qa_schema()} pages")
    print(f"answer-first panels: {answer_first_panels()}, blog posts with related links: {blog_related_links()}")
    print(f"sister-site footer row added to: {network_footer()} pages")
    for line in build_languages():
        print(line)
    apply_metadata_adjustments()
    for f in glob.glob(rel("blog", "*", "index.html")) + glob.glob(rel("tape-q-and-a", "*", "index.html")):
        t = re.search(r"<title>(.*?)</title>", open(f, encoding="utf-8").read(), re.S)
        if t and len(html.unescape(t.group(1))) > 60:
            print(f"warning: title over 60 chars, add it to data/meta-overrides.json: {os.path.relpath(f, ROOT)}")
    print(f"video embeds: {videos.embed_all(i18n.LANGS)}")
    count = build_sitemap(build_prices.CURRENT_ISO)
    build_llms(current)
    kb, widgets = chatbot.build()
    print(f"assistant: {kb} chars of reference, widget added to {widgets} pages")
    print(f"price pages: {len(price_paths)}, other pages: {len(page_paths)}, meta overrides changed: {n}, sitemap urls: {count}")


if __name__ == "__main__":
    main()
