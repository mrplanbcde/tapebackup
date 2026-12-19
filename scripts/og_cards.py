"""Cover SVGs and 1200x630 social cards (og:image) for guide pages.

    python3 scripts/og_cards.py          # draw SVGs, render PNGs, write assets/og/cards.json

Each card is drawn in the site figure style (draw_figures helpers). The SVG is the
page cover, the PNG (rendered with Playwright/Chromium) is the og:image.
site_shell.og_image() reads assets/og/cards.json; pages not listed keep /og-image.png.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw_figures import ACC, ACC_50, ACC_D, AMBER, FONT, GREEN, INK, INK2, LINE, MUTED, SURF, TEAL, arrow, card, cartridge, hdd, shield, text  # noqa: E402
from figs_guides import drv, folder  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "og")
W, H = 1200, 630


def art_cartridges():
    b = card(700, 120, 420, 390, ACC_50)
    for i, (x, y, col, lab) in enumerate(((740, 160, ACC, "LTO-9"), (900, 160, ACC_D, "LTO-10"), (740, 330, ACC_D, "LTO-8"), (900, 330, ACC, "WORM"))):
        b += cartridge(x, y, 1.4, lab, col)
    return b


def art_library():
    b = card(690, 110, 440, 410, ACC_50)
    for r in range(4):
        for c in range(3):
            b += cartridge(715 + c * 82, 135 + r * 86, .7, "", ACC if (r + c) % 2 else ACC_D)
    b += f'<rect x="968" y="130" width="14" height="370" rx="7" fill="{LINE}"/>'
    b += f'<rect x="945" y="280" width="60" height="50" rx="10" fill="{INK2}"/><circle cx="975" cy="315" r="5" fill="{GREEN}"/>'
    return b + drv(1010, 180, 100, 56) + drv(1010, 300, 100, 56)


def art_drive():
    b = card(690, 130, 440, 370, ACC_50)
    b += drv(740, 200, 340, 110)
    b += cartridge(790, 360, 1.1, "LTO-9", ACC) + cartridge(930, 360, 1.1, "LTO-8", ACC_D)
    return b + arrow(845, 355, 870, 318, GREEN, 5)


def art_ltfs():
    b = card(690, 120, 440, 390, ACC_50)
    b += cartridge(730, 230, 1.6, "LTFS", ACC)
    b += arrow(910, 300, 960, 300, GREEN, 6)
    for i in range(3):
        b += folder(975, 170 + i * 105, 110, (TEAL, AMBER, ACC)[i])
    return b


def art_lifespan():
    b = card(690, 120, 440, 390, ACC_50)
    b += cartridge(740, 250, 1.6, "30 yr", ACC)
    b += f'<circle cx="1010" cy="300" r="85" fill="#fff" stroke="{INK2}" stroke-width="8"/>'
    b += f'<line x1="1010" y1="300" x2="1010" y2="245" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
    b += f'<line x1="1010" y1="300" x2="1052" y2="322" stroke="{ACC}" stroke-width="8" stroke-linecap="round"/>'
    return b


def art_vs_hdd():
    b = card(690, 120, 440, 390, ACC_50)
    b += cartridge(720, 240, 1.6, "LTO", ACC)
    b += text(935, 330, "vs", size=44, fill=MUTED, weight=700)
    return b + hdd(990, 225, 1.35)


def art_software():
    b = card(690, 120, 440, 390, ACC_50)
    b += f'<rect x="730" y="170" width="220" height="150" rx="14" fill="{INK2}"/><rect x="746" y="186" width="188" height="104" rx="8" fill="#fff"/>'
    for i in range(4):
        b += f'<rect x="762" y="{200 + i * 22}" width="{150 - i * 24}" height="10" rx="5" fill="{ACC if i == 0 else LINE}"/>'
    b += arrow(960, 250, 1010, 300, GREEN, 6)
    b += drv(890, 380, 200, 70) + cartridge(745, 370, 1.0, "LTO", ACC)
    return b + shield(1030, 160, 1.1)


def art_migration():
    b = card(690, 120, 440, 390, ACC_50)
    for i in range(3):
        b += cartridge(720 + i * 18, 170 + i * 22, 1.1, "LTO-6" if i == 2 else "", ACC_D)
    b += arrow(880, 300, 960, 300, GREEN, 7)
    b += cartridge(975, 230, 1.4, "LTO-9", ACC)
    return b + drv(760, 410, 300, 64)


CARDS = {
    "/lto-tape": ("lto-tape", "What is LTO tape?", "Capacity, generations, drives, price and lifespan", art_cartridges),
    "/lto-tape-library": ("lto-tape-library", "LTO tape libraries", "Drive vs autoloader vs library: how to choose", art_library),
    "/resources/how-to-back-up-to-tape": ("how-to-back-up-to-tape", "Back up to tape", "Linux, Windows, Proxmox and NAS steps", art_drive),
    "/why-tape": ("why-tape", "Tape backup", "How it works and what it needs", art_cartridges),
    "/why-tape/lto-tape-drive": ("lto-tape-drive", "LTO tape drives", "Which drive to buy, what it reads, what it costs", art_drive),
    "/resources/ltfs": ("ltfs", "LTFS explained", "LTFS software, setup steps and limits", art_ltfs),
    "/why-tape/lto-tape-lifespan": ("lto-tape-lifespan", "How long LTO tape lasts", "Shelf life, use limits and when to migrate", art_lifespan),
    "/why-tape/lto-vs-hdd": ("lto-vs-hdd", "LTO tape vs hard drive", "Cost, lifespan and restore speed for backup", art_vs_hdd),
    "/best-tape-backup-software": ("tape-backup-software", "Tape backup software", "Products compared on LTO drive and library support", art_software),
    "/resources/lto-tape-migration": ("lto-tape-migration", "LTO tape migration", "Tools and steps to move an old tape archive", art_migration),
    # part numbers and library models (scripts/build_parts.py)
    "/lto-part-numbers": ("lto-part-numbers", "LTO part number lookup", "Cartridges, drives and libraries by brand", art_cartridges),
    "/lto-tape-library/hpe-msl2024": ("hpe-msl2024", "HPE MSL2024", "24-slot 2U tape library", art_library),
    "/lto-tape-library/hpe-msl3040": ("hpe-msl3040", "HPE MSL3040", "Scalable 3U modules, 40 to 640 slots", art_library),
    "/lto-tape-library/hpe-msl4048": ("hpe-msl4048", "HPE MSL4048", "48-slot 4U library, end of sale", art_library),
    "/lto-tape-library/hpe-msl6480": ("hpe-msl6480", "HPE MSL6480", "Scalable 6U modules, 80 to 560 slots", art_library),
    "/lto-tape-library/ibm-ts2900": ("ibm-ts2900", "IBM TS2900", "9-slot 1U tape autoloader", art_library),
    "/lto-tape-library/ibm-ts4300": ("ibm-ts4300", "IBM TS4300", "3U modules, LTO-10 on machine type 5544", art_library),
    # December 2026 series for small AI teams (scripts/blog_posts_2026_12_ai.py)
    "/blog/ai-agents-offline-tape-copy": ("blog-ai-agents-offline-tape-copy", "One copy AI cannot touch", "An offline LTO copy for small AI teams", art_cartridges),
    "/blog/lto-archive-without-commercial-backup-software": ("blog-lto-archive-without-software", "Tape without paid software", "When a simple tar archive is enough", art_software),
    "/blog/ai-assisted-tar-recovery-test": ("blog-ai-assisted-tar-recovery-test", "The second operator restore", "Test a tar archive without the chat", art_drive),
    "/blog/ai-project-archive-checklist": ("blog-ai-project-archive-checklist", "What to keep from an AI run", "Weights, checkpoints and evaluation records", art_cartridges),
    "/blog/100tb-lto-two-copy-cost": ("blog-100tb-lto-two-copy-cost", "100 TB on two tape sets", "Drive price, media and drive hours", art_vs_hdd),
    "/blog/usb-lto-linux-compatibility": ("blog-usb-lto-linux-compatibility", "USB and USB4 LTO drives", "What to ask before you order", art_drive),
    "/blog/ai-startup-rent-or-buy-tape-drive": ("blog-rent-or-buy-tape-drive", "Rent or buy a tape drive?", "36 TB, two copies, restore deadlines", art_drive),
    "/blog/open-lto-recovery-challenge": ("blog-open-lto-recovery-challenge", "The second operator test", "An open invitation to LTO suppliers", art_library),
}


def wrap(s, n=17):
    lines, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def cover(title, sub, art):
    b = f'<rect width="{W}" height="{H}" fill="{SURF}"/><rect x="0" y="0" width="{W}" height="10" fill="{ACC}"/>'
    b += f'<rect x="70" y="78" width="34" height="34" rx="9" fill="{ACC}"/>'
    b += text(118, 104, "TapeBackup.org", size=28, fill=INK, weight=700, anchor="start")
    y = 210
    for line in wrap(title):
        b += text(70, y, line, size=64, fill=INK, weight=700, anchor="start")
        y += 74
    for line in wrap(sub, 30):
        b += text(70, y + 16, line, size=30, fill=MUTED, weight=500, anchor="start")
        y += 40
    b += text(70, 560, "Independent LTO tape prices and guides", size=22, fill=ACC, weight=600, anchor="start")
    b += art()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
            f'<title>{title}: {sub}</title>{b}</svg>\n')


def render_png(svg_paths):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            br = p.chromium.launch()
        except Exception:  # bundled browser missing: use installed Chrome
            br = p.chromium.launch(channel="chrome")
        pg = br.new_page(viewport={"width": W, "height": H})
        for sp in svg_paths:
            with open(sp, encoding="utf-8") as f:
                svg = f.read()
            pg.set_content('<html><head><link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Space+Mono:wght@700&display=swap" rel="stylesheet">'
                           f'<style>html,body{{margin:0;padding:0}}</style></head><body>{svg}</body></html>', wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            pg.screenshot(path=sp[:-4] + ".png", clip={"x": 0, "y": 0, "width": W, "height": H})
        br.close()


def main():
    os.makedirs(OUT, exist_ok=True)
    paths, cards = [], {}
    for path, (slug, title, sub, art) in CARDS.items():
        sp = os.path.join(OUT, slug + ".svg")
        with open(sp, "w", encoding="utf-8") as f:
            f.write(cover(title, sub, art))
        paths.append(sp)
        cards[path] = f"/assets/og/{slug}.png"
    render_png(paths)
    with open(os.path.join(OUT, "cards.json"), "w", encoding="utf-8") as f:
        json.dump(cards, f, indent=1)
    print(f"og cards: {len(cards)} written to {OUT}")


if __name__ == "__main__":
    main()
