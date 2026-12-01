"""Embed the tapebackup.org YouTube videos on their matching pages.

Runs from build_site.py after every page (English and /<lang>/) is written.
The player is a click-to-load facade: a thumbnail and play button that swaps in
a youtube-nocookie iframe, so pages load no YouTube code until a visitor clicks.
Each embed also adds a VideoObject JSON-LD block. Idempotent per page.
"""

import json
import os
import re

from site_shell import ROOT, SITE, esc

UPLOADED = "2026-10-04"

# page path -> video, or a list of videos. "after": insert before the Nth section-card in <main>
# (1 = top of main); "after_h2": insert after the section whose English <h2> is this text (the same
# position is used on the translated copies). "heading" is the on-page h2 when the YouTube title is
# not plain enough; the VideoObject keeps the real title. "uploaded" overrides UPLOADED.
VIDEOS = {
    "lto-tape-price-trend": dict(id="73UkF_u3a7Q", dur="PT1M7S", after=2,
        title="LTO Tape Prices September 2026: LTO-9 Still Cheapest per TB",
        desc="Monthly LTO price update for September 2026: price per terabyte, cartridge and drive prices for LTO-6 to LTO-10."),
    "lto-tape": dict(id="2Fal_k0P6Yc", dur="PT1M38S", after=2,
        title="What Is LTO Tape? Linear Tape-Open Explained in Under 2 Minutes",
        desc="What LTO tape is, how a drive writes it, capacity by generation, the compatibility rule, what it costs in 2026 and why people keep it offline."),
    "why-tape/lto-tape-drive": [
        dict(id="OUqB74x6AgQ", dur="PT1M44S", after=2,
            title="Which LTO Tape Drive to Buy in 2026 (LTO-9 vs LTO-10, SAS vs Thunderbolt)",
            desc="A buyer's guide to LTO drives: generation, form factor, interface, read/write compatibility, part numbers and used drives."),
        dict(id="Dl00np6_BQk", dur="PT24M21S", after_h2="Why LTO tape drives are expensive", uploaded="2025-04-01",
            title="LTO Drive Cost SCANDAL?! The SHOCKING Truth About Tape Storage!",
            heading="Why LTO drives cost more than disks, and when they pay off",
            desc="Why LTO tape drives cost what they do: precision mechanics, an enterprise market and low production volumes, set against the low cost per terabyte and long life of LTO media."),
    ],
    "lto-tape-capacity": dict(id="j3Pab5xlaZE", dur="PT11M", after_h2="Which number to plan with", uploaded="2025-06-18",
        title="LTO Tape Compression: Why Your JPEGs WON'T Shrink (The Dirty Little Secret Homelabbers Miss!)",
        heading="Why photos and video do not compress on LTO tape",
        desc="Why already compressed files such as JPEGs, video and ZIP archives get no benefit from LTO drive compression, and why native capacity is the number to plan with."),
    "best-tape-backup-software": dict(id="TLoalFVLTYI", dur="PT6M41S", after_h2="Backup to tape software or LTFS?", uploaded="2026-02-03",
        title="Is There a Simple LTO Backup Software That Doesn\u2019t Suck?",
        heading="Looking for simple LTO backup software",
        desc="Backing up 450 TB or more to LTO tape: Bacula, Archiware P5, YoYotta, Z-DBackup and Proxmox Backup Server compared on licensing and ease of use."),
    "comparisons/tape-vs-cloud-5-year-cost": dict(id="ZPs0eTwLnmQ", dur="PT2M11S", after=2,
        title="Tape vs Cloud: Backup Kung-Fu (500 TB, 5 Years, Real 2026 Prices)",
        desc="An 8-bit arcade fight between LTO tape and cloud archive storage, scored with real 2026 prices for a 500 TB archive over five years."),
    "resources/ltfs": dict(id="e1ANLap0inI", dur="PT1M34S", after=2,
        title="How to Use LTFS on Linux, Mac and Windows (LTO Tape Like a USB Drive)",
        desc="How LTFS works, the free tools for each OS, the Linux commands step by step, the Mac and Windows apps, and why you must always unmount."),
    "backup-calculator": dict(id="spbiOvrW-zQ", dur="PT49S", after=2,
        title="How Many LTO Tapes Do You Need? Free Backup Calculator Walkthrough",
        desc="A walkthrough of the free tapebackup.org backup calculator: data size, copies, recovery targets and the recommended LTO setup."),
    "blog/offsite-tape-backups-still-beat-most-good-enough-plans": dict(id="z4awYQws8Lw", dur="PT39S", after="figure",
        title="Why Your Backup Tapes Need to Leave the Building (Offsite Tape Rotation)",
        desc="Why one tape set should always be outside the building, and how a weekly offsite rotation keeps it there."),
}

LABEL = {"en": "Watch", "de": "Video (Englisch)", "fr": "Vidéo (en anglais)", "it": "Video (in inglese)",
         "es": "Vídeo (en inglés)", "nl": "Video (Engels)", "pl": "Wideo (po angielsku)",
         "ja": "動画（英語）", "zh": "视频（英文）"}
PLAY = {"en": "Play video", "de": "Video abspielen", "fr": "Lire la vidéo", "it": "Riproduci il video",
        "es": "Reproducir el vídeo", "nl": "Video afspelen", "pl": "Odtwórz wideo",
        "ja": "動画を再生", "zh": "播放视频"}

ONYT = {"en": "Watch on YouTube", "de": "Auf YouTube ansehen", "fr": "Voir sur YouTube", "it": "Guarda su YouTube",
        "es": "Ver en YouTube", "nl": "Bekijk op YouTube", "pl": "Obejrzyj na YouTube",
        "ja": "YouTubeで視聴", "zh": "在YouTube上观看"}

SCRIPT = ('<script>document.addEventListener("click",function(e){var b=e.target.closest(".yt-facade");if(!b)return;'
          'var f=document.createElement("iframe");f.src="https://www.youtube-nocookie.com/embed/"+b.dataset.yt+"?autoplay=1&rel=0";'
          'f.title=b.dataset.title;f.allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";'
          'f.allowFullscreen=true;b.replaceWith(f);});</script>')


def block(v, lang, n=1):
    thumb = f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg"
    vid = "video" if n == 1 else f"video-{n}"
    return (f'<section class="section-card video-card" id="{vid}"><p class="eyebrow">{LABEL[lang]}</p>'
            f'<h2>{esc(v.get("heading") or v["title"])}</h2>'
            f'<div class="video-embed"><button type="button" class="yt-facade" data-yt="{v["id"]}" data-title="{esc(v["title"])}" aria-label="{PLAY[lang]}: {esc(v["title"])}">'
            f'<img src="{thumb}" alt="" width="480" height="360" loading="lazy" decoding="async"><span class="yt-play" aria-hidden="true"></span></button></div>'
            f'<p class="video-link"><a href="https://youtu.be/{v["id"]}" rel="noopener">{ONYT[lang]}</a></p></section>')


def schema(v, path):
    return json.dumps({
        "@context": "https://schema.org", "@type": "VideoObject", "name": v["title"], "description": v["desc"],
        "thumbnailUrl": [f"https://i.ytimg.com/vi/{v['id']}/maxresdefault.jpg", f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg"],
        "uploadDate": v.get("uploaded", UPLOADED), "duration": v["dur"],
        "embedUrl": f"https://www.youtube-nocookie.com/embed/{v['id']}", "contentUrl": f"https://youtu.be/{v['id']}",
        "publisher": {"@type": "Organization", "name": "TapeBackup.org", "url": SITE},
    }, ensure_ascii=False)


def section_after(en_file, h2):
    """1-based section-card number, inside <main>, of the section right after the one titled h2."""
    s = open(en_file, encoding="utf-8").read()
    main = s.index('<main class="page">')
    starts = [m.start() for m in re.finditer(r'<section class="section-card"', s[main:])]
    for i, st in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else len(s) - main
        if f"<h2>{h2}</h2>" in s[main + st:main + end]:
            return i + 2
    return None


def embed(file, v, lang, path, n=1, after=None):
    s = open(file, encoding="utf-8").read()
    if f'data-yt="{v["id"]}"' in s:
        return False
    b = block(v, lang, n)
    after = after or v.get("after")
    if after is None:
        return False
    if after == "figure":
        new, n = re.subn(r'(<section class="article-body">.*?</figure>)', lambda m: m.group(1) + b, s, count=1, flags=re.S)
    else:
        main = s.index('<main class="page">')
        starts = [m.start() for m in re.finditer(r'<section class="section-card"', s[main:])]
        if len(starts) < after:
            return False
        i = main + starts[after - 1]
        new, n = s[:i] + b + s[i:], 1
    if not n:
        return False
    ld = f'<script type="application/ld+json">{schema(v, path)}</script>\n'
    new = new.replace("</head>", ld + "</head>", 1)
    if SCRIPT not in new:
        new = new.replace("</body>", SCRIPT + "\n</body>", 1)
    open(file, "w", encoding="utf-8").write(new)
    return True


def embed_all(langs):
    n = 0
    for path, vs in VIDEOS.items():
        en = os.path.join(ROOT, *path.split("/"), "index.html")
        for k, v in enumerate(vs if isinstance(vs, list) else [vs], 1):
            if not os.path.exists(en):
                continue
            # Position comes from the English page before this video is added there.
            after = section_after(en, v["after_h2"]) if v.get("after_h2") else None
            if v.get("after_h2") and f'data-yt="{v["id"]}"' in open(en, encoding="utf-8").read():
                continue  # already embedded on this build's pages
            for lang in ["en"] + list(langs):
                f = os.path.join(ROOT, *([] if lang == "en" else [lang]), *path.split("/"), "index.html")
                if os.path.exists(f) and embed(f, v, lang, path, k, after):
                    n += 1
    return n


def items():
    """(page path, video) pairs, one per video, for callers that list every video."""
    for path, vs in VIDEOS.items():
        for v in (vs if isinstance(vs, list) else [vs]):
            yield path, v
