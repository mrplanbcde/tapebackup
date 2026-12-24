"""Build the LTO price tracker: hub, per-generation guides, history and archives.

Data lives in data/:
  prices-YYYY-MM.json         current US seller listings (one file per refresh)
  eu/prices-<cc>-YYYY-MM.json current European seller listings, one per market
  price-history.json          earlier US snapshots, newest first

Every function here renders for the market set with set_market() (see
scripts/markets.py): "us" is the English site; the other markets are built in
English with local prices and translated by scripts/i18n.py.

To publish a new month: add the new price files, move the outgoing month's
summary into price-history.json as a new snapshot, bump PRICE_MONTH in
markets.py and the CURRENT_* labels below, and rerun scripts/build_site.py.
"""

import csv
import json
import math
import os
import re

from markets import EU_START_LABEL, MARKETS, OUT_OF_STOCK, PREV_LABEL, Market, load_fx, previous_generations
from site_shell import GENS, ROOT, breadcrumb_ld, esc, faq_html, faq_ld, hubspot_cta, page, slug_for, write

CURRENT_LABEL = "December 2026"
CURRENT_SHORT = CURRENT_LABEL.split()[0][:3] + " " + CURRENT_LABEL.split()[1]  # titles are capped at 60 chars
CURRENT_DATE_TEXT = "5 December 2026"
CURRENT_ISO = "2026-12-05"
NATIVE = {"LTO-5": 1.5, "LTO-6": 2.5, "LTO-7": 6, "LTO-8": 12, "LTO-9": 18, "LTO-10": 30}
COMPRESSED = {"LTO-6": "6.25 TB", "LTO-7": "15 TB", "LTO-8": "30 TB", "LTO-9": "45 TB", "LTO-10": "75 TB"}

# LTO Program specifications. reads/writes = generations a drive of this generation can read and write.
SPECS = {
    "LTO-1": {"year": 2000, "native": "100 GB", "compressed": "200 GB", "ratio": "2:1", "speed": 20, "reads": "LTO-1", "writes": "LTO-1"},
    "LTO-2": {"year": 2003, "native": "200 GB", "compressed": "400 GB", "ratio": "2:1", "speed": 40, "reads": "LTO-1, LTO-2", "writes": "LTO-1, LTO-2"},
    "LTO-3": {"year": 2005, "native": "400 GB", "compressed": "800 GB", "ratio": "2:1", "speed": 80, "reads": "LTO-1 to LTO-3", "writes": "LTO-2, LTO-3", "added": "WORM cartridges"},
    "LTO-4": {"year": 2007, "native": "800 GB", "compressed": "1.6 TB", "ratio": "2:1", "speed": 120, "reads": "LTO-2 to LTO-4", "writes": "LTO-3, LTO-4", "added": "AES-256 drive encryption"},
    "LTO-5": {"year": 2010, "native": "1.5 TB", "compressed": "3 TB", "ratio": "2:1", "speed": 140, "reads": "LTO-3 to LTO-5", "writes": "LTO-4, LTO-5", "added": "partitions and LTFS"},
    "LTO-6": {"year": 2012, "native": "2.5 TB", "compressed": "6.25 TB", "ratio": "2.5:1", "speed": 160, "reads": "LTO-4 to LTO-6", "writes": "LTO-5, LTO-6"},
    "LTO-7": {"year": 2015, "native": "6 TB", "compressed": "15 TB", "ratio": "2.5:1", "speed": 300, "reads": "LTO-5 to LTO-7", "writes": "LTO-6, LTO-7"},
    "LTO-8": {"year": 2017, "native": "12 TB", "compressed": "30 TB", "ratio": "2.5:1", "speed": 360, "reads": "LTO-7, LTO-8", "writes": "LTO-7, LTO-8", "added": "the end of two-generation read-back"},
    "LTO-9": {"year": 2021, "native": "18 TB", "compressed": "45 TB", "ratio": "2.5:1", "speed": 400, "reads": "LTO-8, LTO-9", "writes": "LTO-8, LTO-9", "added": "one-time media optimization on first load"},
    "LTO-10": {"year": 2025, "native": "30 TB or 40 TB", "compressed": "75 TB or 100 TB", "ratio": "2.5:1", "speed": 400, "reads": "LTO-10 only", "writes": "LTO-10 only", "added": "a 40 TB cartridge in 2026"},
}
READ_BY = {
    "LTO-6": "LTO-6 cartridges can be read in LTO-6 and LTO-7 drives, but not in LTO-8 or newer.",
    "LTO-7": "LTO-7 cartridges can be read and written in LTO-7 and LTO-8 drives, but not in LTO-9 or newer.",
    "LTO-8": "LTO-8 cartridges can be read and written in LTO-8 and LTO-9 drives, but not in LTO-10.",
    "LTO-9": "LTO-9 cartridges need an LTO-9 drive: LTO-10 drives do not read them.",
    "LTO-10": "LTO-10 cartridges need an LTO-10 drive, and LTO-10 drives read no older generation.",
}
# Generation pages that open with the specification table and name the lowest-price sellers.
SPECS_FIRST = ("LTO-8", "LTO-9")
# Pages where the drive section opens with a direct price answer, and those where it comes right after the cartridge listings.
DRIVE_ANSWER = ("LTO-6", "LTO-8", "LTO-10")
DRIVES_EARLY = ("LTO-8",)
# Extra compatibility or handling facts under the specification table, each with its source.
SPEC_NOTES = {
    "LTO-8": 'LTO-7 Type M (also called M8) is a new LTO-7 cartridge initialized to hold 9 TB instead of 6 TB. LTO-8 drives read and write it (<a href="https://www.lto.org/lto-generation-compatibility/">LTO Program compatibility</a>). LTO-7 drives cannot read it (<a href="https://www.ibm.com/docs/en/ts4300-tape-library?topic=cartridges-lto-type-m-cartridge-m8">IBM documentation</a>), and neither can LTO-9 drives, so keep an LTO-8 drive for any Type M tapes you have.',
    "LTO-9": 'A brand-new LTO-9 cartridge runs a one-time media optimization the first time it is loaded. The LTO Program says this takes 20 minutes on average and can take up to 2 hours (<a href="https://www.lto.org/faqs-about-lto/">LTO FAQ</a>), so load new tapes before the backup window.',
}
# November 2025 LTO Program roadmap (native and 2.5:1 compressed), not yet products.
ROADMAP = [("LTO-11", "70 TB", "175 TB"), ("LTO-12", "120 TB", "300 TB"), ("LTO-13", "210 TB", "525 TB"), ("LTO-14", "365 TB", "913 TB")]

MKT = None      # the market being rendered
US = None       # the US market, for comparison lines on European pages
_FX = None


def set_market(code):
    """Select the market every helper below renders for."""
    global MKT, US, _FX
    if _FX is None:
        try:
            _FX = load_fx()
        except SystemExit:
            _FX = {"per_usd": {"USD": 1.0}}
    US = US or Market("us", _FX)
    MKT = US if code == "us" else Market(code, _FX)
    return MKT


def current_data():
    """Generations plus market notes for the current market, in the shape the builders use."""
    # Market context comes from the US research notes (industry news with sources). The European
    # files' marketNotes are the researchers' method notes and are not shown on the site.
    notes = [n for n in US.raw.get("marketNotes", []) if not n["text"].startswith("Not found")]
    return {"generations": MKT.generations, "marketNotes": notes, "asOf": MKT.as_of}


def date_text():
    """The date prices were checked, for the current market."""
    if MKT.is_us or not MKT.as_of:
        return CURRENT_DATE_TEXT
    y, m, d = MKT.as_of.split("-")
    return f"{int(d)} {['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][int(m) - 1]} {y}"


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


def money(v, cents=None, sym=None):
    if v is None:
        return "not found"
    sym = sym or MKT.sym
    if cents is None:
        cents = v < 1000 and abs(v - round(v)) > 0.001
    return f"{sym}{v:,.2f}" if cents else f"{sym}{v:,.0f}"


def money0(v, sym=None):
    """Whole-unit amount, e.g. $8,254."""
    return money(v, False, sym)


def rng(item, cents=None, sym=None):
    lo, hi = (item or {}).get("low"), (item or {}).get("high")
    if lo is None:
        return "Not listed"
    if hi is None or abs(hi - lo) < 0.01:
        return money(lo, cents, sym)
    return f"{money(lo, cents, sym)} to {money(hi, cents, sym)}"


def rng0(item, sym=None):
    """Rounded range for prose, e.g. $256 to $300."""
    lo, hi = (item or {}).get("low"), (item or {}).get("high")
    if lo is None:
        return "not listed"
    sym = sym or MKT.sym
    a, b = (f"{sym}{(r if x < 1000 else round)(x):,}" for r, x in ((math.floor, lo), (math.ceil, hi)))
    return a if a == b else f"{a} to {b}"


def short_rng(item, sym=None):
    """Whole-unit range for headlines, e.g. $92-$112."""
    lo, hi = (item or {}).get("low"), (item or {}).get("high")
    if lo is None:
        return "n/a"
    sym = sym or MKT.sym
    f = lambda x: f"{sym}{math.floor(x):,}" if x < 1000 else f"{sym}{round(x):,}"
    g = lambda x: f"{sym}{math.ceil(x):,}" if x < 1000 else f"{sym}{round(x):,}"
    return f(lo) if hi is None or abs(hi - lo) < 0.01 else f"{f(lo)}-{g(hi)}"


def per_tb(item, sym=None):
    if (item or {}).get("perTBLow") is None:
        return "n/a"
    sym = sym or MKT.sym
    if abs(item["perTBHigh"] - item["perTBLow"]) < 0.005:
        return f"{sym}{item['perTBLow']:.2f}"
    return f"{sym}{item['perTBLow']:.2f} to {sym}{item['perTBHigh']:.2f}"


def per_tb0(item, sym=None):
    """Rounded cost per TB for prose, e.g. $5 to $6."""
    if (item or {}).get("perTBLow") is None:
        return "n/a"
    sym = sym or MKT.sym
    a, b = round(item["perTBLow"]), round(item["perTBHigh"])
    return f"{sym}{a}" if a == b else f"{sym}{a} to {sym}{b}"


def mid(item, key="low", key2="high"):
    item = item or {}
    if item.get(key) is None:
        return None
    return (item[key] + item[key2]) / 2


def cheapest_per_tb(gens):
    """The generation with the lowest midpoint cost per native TB."""
    cands = [(mid(gens[g]["cartridge"], "perTBLow", "perTBHigh"), g) for g in GENS if gens[g]["cartridge"].get("perTBLow") is not None]
    return min(cands)[1] if cands else "LTO-9"


def compare_word(a, b):
    """How a compares with b: 'about the same', 'slightly more', 'roughly twice as much'..."""
    if a is None or b is None:
        return "about the same"
    r = a / b
    if r < 0.93:
        return "slightly less" if r > 0.8 else "noticeably less"
    if r <= 1.07:
        return "about the same"
    if r < 1.35:
        return "slightly more"
    if r < 1.7:
        return "about half as much again"
    if r < 2.5:
        return "roughly twice as much"
    return f"about {round(r)} times as much"


def unit_price(dp):
    return dp.get("unit")


def clean_note(note):
    note = re.sub(r"seen \d{4}-\d{2}-\d{2};?\s*", "", note or "").strip(" ;")
    return note[:1].upper() + note[1:] if note else ""


def table(headers, rows, label, num_cols=()):
    num = ' class="num"'
    th = "".join(f"<th{num if i in num_cols else ''}>{esc(h)}</th>" for i, h in enumerate(headers))
    body = "".join(
        "<tr>" + "".join(f"<td{num if i in num_cols else ''}>{c}</td>" for i, c in enumerate(r)) + "</tr>"
        for r in rows
    )
    return f'<div class="table-wrap"><table class="price-table" aria-label="{esc(label)}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def listing_rows(dps, packs=False):
    rows = []
    items = [d for d in dps if bool(d.get("pack")) == packs]
    items.sort(key=lambda d: (d["unit"] if packs else d["price"]))
    for d in items:
        seller = f'<a href="{esc(d["url"])}" rel="nofollow noopener" target="_blank">{esc(d["seller"])}</a>' if d.get("url") else esc(d["seller"])
        price = money(d["price"], True)
        if packs:
            price = f"{money(d['price'], True)} ({money(d['unit'], True)} each)"
        rows.append([esc(d.get("sku") or ""), seller, price, esc(clean_note(d.get("note"))) if not packs else ""])
    return rows


def contact_row(what):
    """Last row of every cartridge table: a quantity quote request, styled like a seller row."""
    return [esc(what), '<a href="/contact">Contact us</a>', "Volume discount",
            "Tell us how many cartridges you need and we will send you a special discount."]


def with_contact(rows, what):
    """Put the quote request row third, after the two cheapest listings (last when the table is shorter)."""
    return rows[:2] + [contact_row(what)] + rows[2:]


def sources_list(gdata):
    seen = {}
    for key in ("cartridge", "cartridge40TB", "worm", "driveInternal", "driveExternal"):
        for d in gdata.get(key, {}).get("datapoints", []):
            seen.setdefault(d["seller"], d.get("url"))
    return "".join(f"<li>{esc(s)}</li>" for s in sorted(seen))


def and_list(names):
    names = list(names)
    if not names:
        return ""
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def currency_phrase():
    """How prices on this edition are expressed, for method notes."""
    if MKT.is_us:
        return "US dollars, listed prices before tax and shipping"
    cur = {"EUR": "euros", "PLN": "Polish złoty"}[MKT.currency]
    return f"{cur}, including {round(MKT.vat * 100)}% VAT, before shipping"


def sellers_phrase():
    return "US sellers" if MKT.is_us else f"sellers in {MKT.country}"


def neighbours(gen):
    i = GENS.index(gen)
    return GENS[max(0, i - 1): i + 2]


# ---------------------------------------------------------------- history helpers

def history_rows_for(gen, history):
    rows = []
    suffix = "" if MKT.is_us else " (US)"
    for snap in history["snapshots"]:
        c = snap.get("cartridges", {}).get(gen)
        d = snap.get("drives", {}).get(gen)
        if not c and not d:
            continue
        drive = f"Internal {d['internal']}; external {d['external']}" if d else "Not recorded"
        rows.append([f'<a href="/lto-tape-price-trend/{snap["slug"]}">{esc(snap["label"])}{suffix}</a>', esc(c["range"]) if c else "Not recorded", esc(drive)])
    return rows


def range_per_tb(text, gen):
    nums = [float(x.replace(",", "")) for x in re.findall(r"\$([\d,]+(?:\.\d+)?)", text)]
    if not nums or gen not in NATIVE:
        return ""
    lo, hi = nums[0], nums[1] if len(nums) > 1 else nums[0]
    cap = NATIVE[gen]
    return f"${lo / cap:.2f} to ${hi / cap:.2f}" if hi != lo else f"${lo / cap:.2f}"


# ---------------------------------------------------------------- generation guide

GEN_COPY = {
    "LTO-6": {
        "lead": "LTO-6 is a legacy generation. Cartridges are still easy to buy, but new standalone drives have almost disappeared, so most buyers here are feeding an existing drive or library.",
        "verdict": "Buy LTO-6 media to keep an installed drive or library running. For a new deployment, LTO-8 or LTO-9 costs far less per terabyte.",
        "title": "LTO-6 Tape 2026: Price, Specs and Drives | TapeBackup",
    },
    "LTO-7": {
        "lead": "LTO-7 media is plentiful and new drives are still sold, but several drive SKUs now show call for availability. LTO-8 drives read and write LTO-7 cartridges, which keeps demand for the media alive.",
        "verdict": "LTO-7 makes sense for estates already standardized on it. Per terabyte, LTO-7 media now costs {lto7_vs_new} LTO-8 or LTO-9.",
        "title": "LTO-7 Tape 2026: Price, Specs and Drives | TapeBackup",
    },
    "LTO-8": {
        "lead": "LTO-8 is the previous mainstream generation. Media and new half-height drives are in stock at several sellers, and drive prices vary widely between them for similar SAS models.",
        "verdict": "LTO-8 media now costs {lto8_vs_9} per terabyte as LTO-9. It is still a sensible buy if you already run LTO-8 drives or need to read LTO-7 tapes.",
        "title": "LTO-8 Tape 2026: Price, Specs and Drives | TapeBackup",
    },
    "LTO-9": {
        "lead": "LTO-9 is the volume generation and has {lto9_rank} cost per native terabyte of any LTO cartridge on sale. Media and half-height SAS drives are broadly in stock.",
        "verdict": "For most new tape deployments LTO-9 is the default: {lto9_reason}, mature drives, and wide library support.",
        "title": "LTO-9 Tape 2026: Price, Specs and Drives | TapeBackup",
    },
    "LTO-10": {
        "lead": "LTO-10 is the current generation. Standard cartridges hold 30 TB and a newer 40 TB cartridge now ships in the same drives. Only full-height drives are on sale so far, and they cannot read older LTO generations.",
        "verdict": "LTO-10 pays off when density matters more than cost per terabyte: large archives, full libraries, or long retention where fewer cartridges save handling.",
        "title": "LTO-10 Tape 2026: 30TB/40TB Price and Specs | TapeBackup",
    },
}


def gen_copy(gen, gens):
    """GEN_COPY with the comparisons filled in from the current market's prices."""
    pt = lambda g: mid(gens[g]["cartridge"], "perTBLow", "perTBHigh")
    lto7_vs = compare_word(pt("LTO-7"), min(x for x in (pt("LTO-8"), pt("LTO-9")) if x is not None) if (pt("LTO-8") or pt("LTO-9")) else None)
    lto8_vs = compare_word(pt("LTO-8"), pt("LTO-9"))
    cheapest = cheapest_per_tb(gens)
    fill = {
        "lto7_vs_new": {"about the same": "about the same as", "slightly less": "slightly less than", "noticeably less": "less than"}.get(lto7_vs, lto7_vs + " as"),
        "lto8_vs_9": {"about the same": "about the same", "slightly less": "slightly less", "noticeably less": "less"}.get(lto8_vs, lto8_vs.replace(" as much", "")),
        "lto9_rank": "the lowest" if cheapest == "LTO-9" else "one of the lowest",
        "lto9_reason": "the cheapest media per terabyte" if cheapest == "LTO-9" else "low media cost per terabyte",
    }
    rel = {"about the same": "about the same per terabyte as", "slightly more": "slightly more per terabyte than",
           "slightly less": "slightly less per terabyte than", "noticeably less": "less per terabyte than"}.get(lto8_vs, lto8_vs + " per terabyte as")
    verdict8 = f"LTO-8 media now costs {rel} LTO-9. It is still a sensible buy if you already run LTO-8 drives or need to read LTO-7 tapes."
    c = dict(GEN_COPY[gen])
    c["lead"] = c["lead"].format(**fill)
    c["verdict"] = verdict8 if gen == "LTO-8" else c["verdict"].format(**fill)
    return c


def answer_sentence(gen, g):
    """One quotable, dated sentence answering 'how much does <gen> cost' (snippets and AI answers)."""
    c, wi, de = g["cartridge"], g.get("driveInternal", {}), g.get("driveExternal", {})
    where = "" if MKT.is_us else f" in {MKT.country}"
    s = f"As of {date_text()}, a new {gen} tape ({g['nativeTB']:g} TB native) costs {rng(c, True)}{where}, or {per_tb(c)} per TB"
    drives = []
    if wi.get("low") is not None:
        drives.append(f"internal drives {rng(wi, False)}{fallback_note(wi)}")
    if de.get("low") is not None:
        drives.append(f"external drives {rng(de, False)}{fallback_note(de)}")
    return s + ("; " + " and ".join(drives) if drives else "") + "."


def cheapest_listing(item):
    """The single new listing at the low end of the range: (seller, sku, price), or None."""
    if not item or item.get("low") is None:
        return None
    for d in sorted((d for d in item.get("datapoints", []) if not d.get("pack")), key=lambda d: d["price"]):
        if abs(d["price"] - item["low"]) < 0.01:
            return d
    return None


def where_to_buy(gen, item):
    """One sentence naming the cheapest seller found for a new single cartridge."""
    d = cheapest_listing(item)
    if not d:
        return ""
    sku = f" (part {d['sku']})" if d.get("sku") else ""
    return f"The cheapest new single {gen} cartridge we found was {money(d['price'], True)} at {d['seller']}{sku}, checked on {date_text()}."


def part_label(sku):
    """'Q2079A (HPE)' -> 'HPE Q2079A'; other names lose a trailing remark such as '(listing title)'."""
    m = re.match(r"^(\S+) \(([A-Za-z]+)\b[^)]*\)$", sku or "")
    return f"{m[2]} {m[1]}" if m else re.sub(r"\s*\([^)]*\)$", "", sku or "")


def lowest_sellers(gen, item, n=3):
    """The lowest single-cartridge price at each of the n lowest-price sellers, and the lowest pack price."""
    best = {}
    for d in sorted((d for d in (item or {}).get("datapoints", []) if d.get("in_range")), key=lambda d: d["price"]):
        best.setdefault(d["seller"], d)
    top = [money(d["price"], True) + (f" for {part_label(d['sku'])}" if d.get("sku") else "") + f" at {seller}" for seller, d in list(best.items())[:n]]
    if not top:
        return ""
    s = f"The lowest {gen} tape price we found was {top[0]}." + (f" The lowest price at the next {'two sellers' if len(top) > 2 else 'seller'} was {and_list(top[1:])}." if top[1:] else "")
    packs = [d for d in item["datapoints"] if d.get("pack") and not OUT_OF_STOCK.search(d.get("note") or "")]
    if packs:
        p = min(packs, key=lambda d: d["unit"])
        if p["unit"] < item["low"]:
            s += f" In a {p['pack']}-pack, it was {money(p['unit'], True)} per cartridge at {p['seller']}."
        else:
            s += " No pack had a lower price per cartridge."
    return s


def drive_answer(gen, g):
    """Direct answer to 'how much is a <gen> tape drive': both ranges, then the lowest listing. '' without listings."""
    wi, de = g.get("driveInternal") or {}, g.get("driveExternal") or {}
    where = "" if MKT.is_us else f" in {MKT.country}"
    kinds = [f"{rng(item, False)} for an {kind} model{fallback_note(item)}" for kind, item in (("internal", wi), ("external desktop", de)) if item.get("low") is not None]
    if not kinds:
        return ""
    where = "" if fallback_note(wi) or fallback_note(de) else where
    s = f"As of {date_text()}, a new {gen} tape drive costs {' and '.join(kinds)}{where}."
    low = min((d for d in (cheapest_listing(wi), cheapest_listing(de)) if d), key=lambda d: d["price"], default=None)
    if low:
        s += f" The lowest {gen} tape drive price we found was {money(low['price'], False)}" + (f" for {part_label(low['sku'])}" if low.get("sku") else "") + f" at {low['seller']}."
    return s


def lto6_drive_answer(g, lto7):
    """What is still sold new for LTO-6, and which drives read LTO-6 tapes today."""
    s = drive_answer("LTO-6", g) or f"LTO-6 cartridges are still sold new, but no new LTO-6 tape drive was listed at the sellers we checked on {date_text()}."
    s += " LTO-6 and LTO-7 drives read and write LTO-6 tapes; LTO-8 and newer drives do not read them."
    wi, de = lto7.get("driveInternal") or {}, lto7.get("driveExternal") or {}
    kinds = [f"{rng(item, False)} for an {kind} model{fallback_note(item)}" for kind, item in (("internal", wi), ("external desktop", de)) if item.get("low") is not None]
    return s + (f" A new LTO-7 drive costs {' and '.join(kinds)}." if kinds else "")


def drive_cell(wi, de, sym=None):
    """History-table text for internal and external drive prices."""
    a, b = rng(wi, False, sym), rng(de, False, sym)
    if a == b == "Not listed":
        return "Not listed"
    return f"Internal {a}; external {b}"


def fallback_note(item):
    """' (seller in Germany)' when an item's listings all come from the fallback market."""
    dps = (item or {}).get("datapoints") or []
    if MKT.is_us or not dps or any(d.get("market") == MKT.code for d in dps):
        return ""
    return f" (seller in {MARKETS[dps[0]['market']]['country']})"


def gen_faqs(gen, g):
    c, wi, de = g["cartridge"], g.get("driveInternal", {}), g.get("driveExternal", {})
    faqs = [
        (f"How much does an {gen} tape cost in {CURRENT_LABEL}?",
         f"New single {gen} cartridges were listed at {rng(c, True)} at the specialist {sellers_phrase()} we checked on {date_text()}, which works out to {per_tb(c)} per native terabyte."),
    ]
    wtb = where_to_buy(gen, c)
    if gen in SPECS_FIRST:
        faqs.append((f"Where can I buy {gen} tapes at the lowest price?",
                     lowest_sellers(gen, c) + f" We checked on {date_text()}. The seller table on this page has the links and every other new {gen} cartridge we found."))
    elif wtb:
        faqs.append((f"Where can I buy {gen} tapes at the lowest price?",
                     wtb + f" The seller table on this page lists every new single {gen} cartridge we found, sorted by price, with links. Packs are not always cheaper per cartridge, so compare the per-unit price."))
    spread = "differ by several thousand dollars between sellers" if MKT.is_us else "differ widely between sellers"
    if wi.get("low") is not None:
        faqs.append((f"How much is an internal {gen} tape drive?",
                     f"New internal {'full-height' if gen == 'LTO-10' else 'half-height'} SAS {gen} drives were listed at {rng(wi, False)}."
                     + (f" Prices for similar models {spread}, so compare the exact part number." if wi["high"] > wi["low"] else "")))
    if de.get("low") is not None:
        faqs.append((f"How much is an external {gen} tape drive?",
                     f"External desktop SAS {gen} drives were listed at {rng(de, False)}." + (" Only full-height LTO-10 drives were on sale." if gen == "LTO-10" else "")))
    if (g.get("worm") or {}).get("low") is not None:
        faqs.append((f"Do {gen} WORM cartridges cost more?",
                     f"Yes. {gen} WORM cartridges were listed at {rng(g['worm'], True)}, compared with {rng(c, True)} for standard data cartridges."))
    if gen == "LTO-10":
        c40 = g.get("cartridge40TB") or {}
        if c40.get("low") is not None:
            faqs.append(("Is the 40 TB LTO-10 cartridge worth it?",
                         f"40 TB LTO-10 cartridges were listed at {rng(c40, True)}, or {per_tb(c40)} per TB, compared with {per_tb(c)} for 30 TB cartridges. They make sense when library slots or handling matter more than media cost."))
        faqs.append(("Can LTO-10 drives read LTO-9 tapes?",
                     "No. LTO-10 drives do not read or write earlier LTO generations, so keep an LTO-9 or older drive for existing archives."))
    if not MKT.is_us:
        uc = US.generations[gen]["cartridge"]
        faqs.append((f"Are {gen} tapes cheaper in the US?",
                     f"US sellers listed new {gen} cartridges at {rng(uc, True, '$')} before sales tax on {CURRENT_DATE_TEXT}. Prices in {MKT.country} above include VAT, so compare net prices if you can reclaim it."))
    faqs.append((f"How have {gen} prices changed?",
                 f"See the {gen} price history table on this page, which lists every TapeBackup.org snapshot since September 2025."))
    return faqs


def blocked_not_used():
    """Blocked shops that were not reached some other way (e.g. through a price comparison site)."""
    used = " ".join(MKT.sellers_used()).lower()
    out = []
    for name in MKT.blocked_sellers():
        stem = re.sub(r"\.(de|fr|it|es|nl|be|pl|com|co\.uk)$", "", name.lower().split(" (")[0].strip())
        if stem and stem not in used:
            out.append(name)
    return out


def method_blocked_sentence():
    if MKT.is_us:
        return "Amazon, B&amp;H, CDW and Connection blocked automated checks or showed no price, so big-box pricing is not included."
    blocked = blocked_not_used()
    if not blocked:
        return ""
    return f"{esc(and_list(blocked))} blocked automated checks or showed no price, so {'it is' if len(blocked) == 1 else 'they are'} not included."


def specs_section(gen):
    sp = SPECS[gen]
    i = list(SPECS).index(gen)
    prev_next = [x for x in (list(SPECS)[i - 1] if i else None, list(SPECS)[i + 1] if i + 1 < len(SPECS) else None) if x]
    article = "An" if gen in SPECS_FIRST else "A"
    rows = [["Native capacity", sp["native"]], ["Compressed capacity", f"{sp['compressed']} ({sp['ratio']})"],
            ["Native speed", f"up to {sp['speed']} MB/s"], ["Released", str(sp["year"])],
            [f"{article} {gen} drive reads", sp["reads"]], [f"{article} {gen} drive writes", sp["writes"]],
            ["WORM cartridges", "Yes"], ["Hardware encryption", "AES-256"], ["LTFS", "Yes"]]
    read_by = READ_BY[gen]
    tb = "".join(f"<tr><th scope=\"row\">{esc(a)}</th><td>{esc(b)}</td></tr>" for a, b in rows)
    links = " ".join(f'<a href="/lto-tape-price-trend/{slug_for(x)}">{x}</a>' for x in prev_next if x in GENS)
    note = f"\n<p>{SPEC_NOTES[gen]}</p>" if gen in SPEC_NOTES else ""
    return f"""<section class="section-card" id="specs"><p class="eyebrow">Specifications</p><h2>{gen} specifications and compatibility</h2>
<div class="table-wrap"><table class="price-table" aria-label="{gen} specifications"><tbody>{tb}</tbody></table></div>
<p>{read_by} Half-height drives are often rated below the full-height speed, so check the data sheet of the exact model. See every generation side by side in the <a href="/lto-tape-capacity">LTO capacity chart</a>, how to choose a drive in the <a href="/why-tape/lto-tape-drive">LTO tape drive buying guide</a>, and how long cartridges last in <a href="/why-tape/lto-tape-lifespan">LTO tape lifespan</a>.{(" Nearby generations: " + links + ".") if links else ""}</p>{note}</section>"""


def drive_headline(g):
    """Cheapest-first drive range for titles: internal if listed, else external."""
    for k in ("driveInternal", "driveExternal"):
        if (g.get(k) or {}).get("low") is not None:
            return short_rng(g[k])
    return None


def build_gen_page(gen, g, history, current):
    copy = gen_copy(gen, current["generations"])
    path = f"/lto-tape-price-trend/{slug_for(gen)}"
    c, wi, de, worm = g["cartridge"], g.get("driveInternal", {}), g.get("driveExternal", {}), g.get("worm", {})
    native = g.get("nativeTB")
    cap_text = f"{native:g} TB native" + (f", up to {COMPRESSED[gen]} compressed" if gen in COMPRESSED else "")

    drv = drive_headline(g)
    title = f"{gen} Price {CURRENT_SHORT}: Tape {short_rng(c)}" + (f", Drive {drv}" if drv else "")
    if len(title) > 60:
        title = f"{gen} Price {CURRENT_SHORT}: Tape {short_rng(c)} ({per_tb(c).replace(' to ', '-')}/TB)"
    desc = f"{gen} price in {CURRENT_LABEL}: tapes {short_rng(c)} ({per_tb(c).replace(' to ', '-')}/TB)" + (f", drives {drv}" if drv else "") + f". Checked at {sellers_phrase()} on {date_text()}, with WORM media and price history."
    if len(desc) > 155:
        desc = f"{gen} price in {CURRENT_LABEL}: tapes {short_rng(c)}" + (f", drives {drv}" if drv else "") + f". Checked at {sellers_phrase()}, with WORM media, cost per TB and price history."
    if len(desc) > 155:
        desc = f"{gen} price in {CURRENT_LABEL}: tapes {short_rng(c)}" + (f", drives {drv}" if drv else "") + ". WORM media, cost per TB and price history."
    h1 = f"{gen} Tape: Price, Specs and Compatibility"
    if gen in SPECS_FIRST:
        h1 = f"{gen} Tape Price, Specs and Compatibility"
        title = f"{gen} Tape Price {CURRENT_SHORT}: {short_rng(c)}, {native:g} TB Specs and Drives"
        if len(title) > 60:
            title = f"{gen} Tape Price {CURRENT_SHORT}: {native:g} TB Capacity, Specs, Drives"
        desc = f"{gen} tape price in {CURRENT_LABEL}: {short_rng(c)} for {native:g} TB ({per_tb(c).replace(' to ', '-')}/TB). Lowest-price sellers, capacity, speed, compatibility and drive prices."
        if len(desc) > 155:
            desc = f"{gen} tape price in {CURRENT_LABEL}: {short_rng(c)} for {native:g} TB. Lowest-price sellers, capacity, speed, compatibility and drive prices."

    stats = [
        (short_rng(c), f"New single {gen} cartridge, {native:g} TB native"),
        (f"{per_tb(c).replace(' to ', '-')}", "Cost per native TB"),
        (short_rng(wi) if wi.get("low") is not None else "Not listed", "Internal half-height SAS drive" if gen != "LTO-10" else "Internal full-height SAS drive" if wi.get("low") is not None else "No bare internal drive listed"),
        (short_rng(de) if de.get("low") is not None else "Not listed", "External desktop SAS drive" + (" (full height)" if gen == "LTO-10" else "")),
    ]
    stats_html = "".join(f'<div class="stat-card"><strong>{esc(a)}</strong><span>{esc(b)}</span></div>' for a, b in stats)

    us_line = ""
    if not MKT.is_us:
        uc = US.generations[gen]["cartridge"]
        us_line = f" US sellers listed the same generation at {rng(uc, True, '$')} before sales tax ({per_tb(uc, '$')} per TB)."
    parts = []
    parts.append(f"""<section class="section-card" id="cartridge-prices"><p class="eyebrow">Cartridge listings</p><h2>{gen} cartridge prices by seller</h2>
<p>New single {gen} data cartridges ({native:g} TB native), sorted by price. Range: <strong>{rng(c, True)}</strong>, or {per_tb(c)} per native TB.{us_line}</p>
{table(["Part number", "Seller", "Price", "Note"], with_contact(listing_rows(c["datapoints"]), f"Any {gen} cartridge"), f"{gen} cartridge prices", num_cols=(2,)) if c["datapoints"] else "<p>No new single cartridges were listed at the sellers checked.</p>"}
<p class="updated-note">Prices checked on {date_text()}. Sale prices change often; confirm at the seller before ordering.</p></section>""")

    pack_rows = listing_rows(c["datapoints"], packs=True)
    if pack_rows:
        parts.append(f"""<section class="section-card" id="multipacks"><p class="eyebrow">Bulk buying</p><h2>{gen} 5, 10 and 20 packs</h2>
<p>Packs are not always cheaper per cartridge than a single tape on sale, so compare the per-unit price.</p>
{table(["Part number", "Seller", "Pack price (per cartridge)", ""], with_contact(pack_rows, f"{gen} packs of any size"), f"{gen} multipack prices", num_cols=(2,))}</section>""")

    if gen == "LTO-10" and (g.get("cartridge40TB") or {}).get("datapoints"):
        c40 = g["cartridge40TB"]
        parts.append(f"""<section class="section-card" id="lto10-40tb"><p class="eyebrow">Higher capacity</p><h2>LTO-10 40 TB cartridge prices</h2>
<p>The 40 TB LTO-10 cartridge uses an aramid base film and works in existing LTO-10 drives. Range: <strong>{rng(c40, True)}</strong>, or {per_tb(c40)} per TB, against {per_tb(c)} for the 30 TB cartridge.</p>
{table(["Part number", "Seller", "Price", "Note"], with_contact(listing_rows(c40["datapoints"]), "Any LTO-10 40 TB cartridge"), "LTO-10 40TB cartridge prices", num_cols=(2,))}</section>""")

    if (worm or {}).get("datapoints"):
        parts.append(f"""<section class="section-card" id="worm"><p class="eyebrow">Write once media</p><h2>{gen} WORM cartridge prices</h2>
<p>WORM (write once, read many) cartridges cannot be overwritten, which is why they are used for compliance and ransomware-resistant copies. Range: <strong>{rng(worm, True)}</strong>.</p>
{table(["Part number", "Seller", "Price", "Note"], with_contact(listing_rows(worm["datapoints"]), f"Any {gen} WORM cartridge"), f"{gen} WORM prices", num_cols=(2,))}</section>""")

    drive_parts = []
    for label, item in (("Internal drives", wi), ("External desktop drives", de)):
        if (item or {}).get("datapoints"):
            drive_parts.append(f"<h3>{label}: {rng(item, False)}</h3>" + table(["Part number", "Seller", "Price", "Note"], listing_rows(item["datapoints"]), f"{gen} {label}", num_cols=(2,)))
    drive_note = ""
    if gen == "LTO-6" and not (wi or {}).get("datapoints"):
        drive_note = ("<p>" + ("No new internal LTO-6 drive was listed. " if (de or {}).get("datapoints") else "") + "Refurbished drives are mostly sold by quote, so check warranty terms and head hours before buying used.</p>")
    if gen == "LTO-10":
        if (wi or {}).get("datapoints"):
            drive_note = "<p>No half-height LTO-10 drive was listed at the sellers checked. LTO-10 drives so far ship as full-height units.</p>"
        else:
            drive_note = "<p>No half-height LTO-10 drive and no bare internal LTO-10 drive was listed at the sellers checked. LTO-10 drives so far ship as full-height units, mostly in desktop enclosures or as library modules.</p>"
    answer = ""
    if gen in DRIVE_ANSWER:
        answer = lto6_drive_answer(g, current["generations"]["LTO-7"]) if gen == "LTO-6" else drive_answer(gen, g)
        answer = answer and f"<p><strong>{esc(answer)}</strong></p>"
    parts.insert(1 if gen in DRIVES_EARLY else len(parts), f"""<section class="section-card" id="drive-prices"><p class="eyebrow">Hardware</p><h2>{gen} tape drive {'price' if gen == 'LTO-10' else 'prices'}</h2>{answer}
<p>New standalone SAS drives. You also need a SAS HBA in the host, and backup software that supports the drive.</p>{drive_note}{''.join(drive_parts) or ('' if answer else '<p>No new standalone drive listings were found.</p>')}</section>""")

    if MKT.is_us:
        hist_rows = [[f"<strong>{CURRENT_LABEL} (current)</strong>", esc(rng(c, True)), esc(drive_cell(wi, de))]]
        hist_intro = "Each row links to the archived snapshot it came from. Earlier snapshots used rounded guide ranges, and the March 2026 drive figures were estimates rather than seller listings, so compare directions rather than exact dollars."
    else:
        ug = US.generations[gen]
        hist_rows = [[f"<strong>{CURRENT_LABEL}, {MKT.country_short} (current)</strong>", esc(rng(c, True)), esc(drive_cell(wi, de))],
                     [f"{CURRENT_LABEL} (US)", esc(rng(ug["cartridge"], True, "$")), esc(drive_cell(ug.get("driveInternal"), ug.get("driveExternal"), "$"))]]
        pg = (previous_generations(MKT.code) or {}).get(gen)
        if pg:
            hist_rows.insert(1, [f"{PREV_LABEL}, {MKT.country_short}", esc(rng(pg["cartridge"], True)), esc(drive_cell(pg.get("driveInternal"), pg.get("driveExternal")))])
        hist_intro = f"Prices in {MKT.country} are tracked from {EU_START_LABEL}. Earlier rows are US snapshots in US dollars before sales tax: rounded guide ranges, with March 2026 drive figures that were estimates rather than seller listings, so compare directions rather than exact amounts."
    hist_rows += history_rows_for(gen, history)
    parts.append(f"""<section class="section-card" id="price-history"><p class="eyebrow">Price history</p><h2>{gen} price history</h2>
<p>{hist_intro}</p>
{table(["Snapshot", "Cartridge price", "Drive price"], hist_rows, f"{gen} price history")}
<p><a href="/lto-tape-price-trend/history">See the price history for every generation</a></p></section>""")

    tracker_line = '<p>Prices for every generation are in the <a href="/lto-tape-price-trend">LTO tape price tracker</a>.</p>'
    comp_rows = []
    for n in neighbours(gen):
        ng = current["generations"][n]
        comp_rows.append([f'<a href="/lto-tape-price-trend/{slug_for(n)}">{n}</a>' if n != gen else f"<strong>{n}</strong>", f"{ng['nativeTB']:g} TB", esc(rng(ng["cartridge"], True)), esc(per_tb(ng["cartridge"]))])
    parts.append(f"""<section class="section-card" id="compare"><p class="eyebrow">Compare</p><h2>{gen} compared with nearby generations</h2>
{table(["Generation", "Native capacity", "Cartridge price", "Per native TB"], comp_rows, f"{gen} comparison")}
<p>{esc(copy['verdict'])}</p>{tracker_line}</section>""")

    parts.insert(0 if gen in SPECS_FIRST else len(parts), specs_section(gen))
    with open(os.path.join(ROOT, "data", "price-guide-prose", slug_for(gen).replace("-price", "") + ".html"), encoding="utf-8") as f:
        parts.append(f.read())

    vat_note = "" if MKT.is_us else f" Prices include {round(MKT.vat * 100)}% VAT; where a seller showed a net price, VAT was added."
    parts.append(f"""<section class="section-card" id="sources"><p class="eyebrow">Method</p><h2>Where these {gen} prices come from</h2>
<p>We loaded seller product pages on {date_text()} and recorded the listed price, part number and stock note. Only new items are included unless a note says otherwise.{vat_note} {method_blocked_sentence()} Sellers used for {gen}:</p>
<ul class="source-list">{sources_list(g)}</ul></section>""")

    parts.append(hubspot_cta(f"Get the {gen} pricebook", f"Request the latest pricebook to compare {gen} media and drives from HPE, IBM, Quantum, Fujifilm and Sony before you buy."))
    faqs = gen_faqs(gen, g)
    parts.append(faq_html(faqs, f"{gen} price FAQ"))

    body = f"""<section class="hero"><div class="container hero-grid"><div class="hero-copy">
<p class="eyebrow">{gen} price · updated {CURRENT_LABEL}</p>
<h1>{h1}</h1>
<p><strong>{esc(answer_sentence(gen, g))}</strong> {esc(lowest_sellers(gen, c) if gen in SPECS_FIRST else where_to_buy(gen, c))} {esc(copy['lead'])}</p>
<div class="signal-row"><span class="signal-chip">{esc(cap_text)}</span><span class="signal-chip">Tapes {esc(short_rng(c))}</span><span class="signal-chip">Checked {date_text()}</span></div>
</div>
<aside class="hero-panel"><p class="panel-label">Buyer summary</p><p class="panel-copy">{esc(copy['verdict'])}</p>
<div class="metrics"><div class="metric"><strong>{esc(short_rng(c))}</strong><span>Cartridge</span></div><div class="metric"><strong>{esc(per_tb(c).replace(' to ', '-'))}</strong><span>Per native TB</span></div><div class="metric"><strong>{len(c['datapoints'])}</strong><span>Listings checked</span></div></div>
</aside></div></section>
<main class="page"><div class="container">
<div class="stats-grid">{stats_html}</div>
<div class="section-stack">{''.join(parts)}</div>
</div></main>"""

    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": f"{gen} Price Guide ({CURRENT_LABEL})", "description": desc,
         "dateModified": CURRENT_ISO, "datePublished": "2026-03-16", "author": {"@type": "Organization", "name": "TapeBackup.org"},
         "publisher": {"@type": "Organization", "name": "TapeBackup.org", "url": "https://tapebackup.org"}, "mainEntityOfPage": f"https://tapebackup.org{path}"},
        breadcrumb_ld([("Home", "/"), ("LTO Prices", "/lto-tape-price-trend"), (f"{gen} Price", path)]),
        faq_ld(faqs),
    ]
    write(path, page(path, title, desc, body, ld, hubspot=True, og_type="article"))
    return path


# ---------------------------------------------------------------- hub

def build_hub(current, history):
    path = "/lto-tape-price-trend"
    gens = current["generations"]
    cheap = cheapest_per_tb(gens)
    rows = []
    for gen in GENS:
        g = gens[gen]
        rows.append([f'<a href="/lto-tape-price-trend/{slug_for(gen)}"><strong>{gen}</strong></a>', f"{g['nativeTB']:g} TB", esc(rng(g["cartridge"], True)), esc(per_tb(g["cartridge"])), esc(rng(g.get("worm", {}), True)), esc(rng(g.get("driveInternal", {}), False)), esc(rng(g.get("driveExternal", {}), False))])
        c40 = g.get("cartridge40TB") or {}
        if gen == "LTO-10" and c40.get("low") is not None:
            rows.append([f'<a href="/lto-tape-price-trend/lto10-price#lto10-40tb"><strong>LTO-10 40 TB</strong></a>', "40 TB", esc(rng(c40, True)), esc(per_tb(c40)), "Not listed", "Uses LTO-10 drives", "Uses LTO-10 drives"])
    summary = table(["Generation", "Native", "Cartridge", "Per native TB", "WORM cartridge", "Internal drive", "External drive"], rows, "LTO price summary")

    snap_by = {x["slug"]: x for x in history["snapshots"]}
    compare = [snap_by[k] for k in (("mar-2026", "sep-2026", "oct-2026") if MKT.is_us else ("sep-2026", "oct-2026")) if k in snap_by]
    prev_local = None if MKT.is_us else previous_generations(MKT.code)
    change_rows = []
    for gen in GENS:
        g = gens[gen]
        row = [f"<strong>{gen}</strong>"] + [esc((x["cartridges"].get(gen) or {}).get("range", "")) for x in compare] + [esc(rng(US.generations[gen]["cartridge"], True, "$"))]
        if not MKT.is_us:
            if prev_local:
                row.append(esc(rng(prev_local[gen]["cartridge"], True)))
            row.append(esc(rng(g["cartridge"], True)))
        change_rows.append(row)
    if MKT.is_us:
        change_head = ["Generation"] + [x["label"] for x in compare] + [CURRENT_LABEL]
    else:
        change_head = ["Generation"] + [f"{x['label']} (US)" for x in compare] + [f"{CURRENT_LABEL} (US)"] + ([f"{PREV_LABEL} ({MKT.country_short})"] if prev_local else []) + [f"{CURRENT_LABEL} ({MKT.country_short})"]
    changes = table(change_head, change_rows, "LTO cartridge price change in 2026")

    notes = "".join(
        f'<li>{esc(n["text"])} <a href="{esc(n["url"])}" rel="nofollow noopener" target="_blank">Source</a></li>'
        for n in current["marketNotes"] if not n["text"].startswith("Not found") and n.get("url")
    )

    guides = "".join(
        f'<a href="/lto-tape-price-trend/{slug_for(gen)}">{gen} price guide<span>Tapes {esc(short_rng(gens[gen]["cartridge"]))}, {gens[gen]["nativeTB"]:g} TB native</span></a>'
        for gen in GENS
    )
    archive_links = "".join(
        f'<a href="/lto-tape-price-trend/{s["slug"]}">{esc(s["label"])}<span>Archived snapshot</span></a>' for s in history["snapshots"]
    )

    l10 = gens["LTO-10"]
    c40 = l10.get("cartridge40TB") or {}
    faqs = [
        ("What is the cheapest LTO tape per terabyte in 2026?",
         f"{cheap}. New {gens[cheap]['nativeTB']:g} TB {cheap} cartridges were listed at {rng(gens[cheap]['cartridge'], True)}, or {per_tb(gens[cheap]['cartridge'])} per native TB"
         + (f", slightly below LTO-8 at {per_tb(gens['LTO-8']['cartridge'])}." if cheap == "LTO-9" and gens["LTO-8"]["cartridge"].get("perTBLow") is not None else ".")),
        ("How much does LTO tape storage cost per TB in 2026?",
         f"Media costs {per_tb(gens[cheap]['cartridge'])} per native TB for {cheap}, the cheapest generation, as of {date_text()}. Add a drive, from {rng(gens['LTO-9']['driveInternal'], False)} for a new internal LTO-9 drive, which matters less the more data you store."),
        ("How much does an LTO-10 tape cost?",
         f"30 TB LTO-10 cartridges were listed at {rng(l10['cartridge'], True)}" + (f" and the newer 40 TB cartridge at {rng(c40, True)}" if c40.get("low") is not None else "") + f" on {date_text()}."),
        ("How much does an LTO-9 tape drive cost?",
         f"New internal half-height SAS LTO-9 drives were listed at {rng(gens['LTO-9']['driveInternal'], False)} and external desktop SAS drives at {rng(gens['LTO-9']['driveExternal'], False)}."),
        ("Are LTO tape prices going up in 2026?",
         ("" if MKT.is_us else "At US sellers, ") + ("Cartridge" if MKT.is_us else "cartridge") + " prices are mostly flat at the low end: the cheapest LTO-9 and 30 TB LTO-10 cartridges cost about the same in December as in October 2026, but one large seller ended its sale and several listings rose, so the top of the ranges went up. Drive prices rose 20 to 40% between September and October and were mixed in December: MagStor cut its own LTO-8, LTO-9 and LTO-10 drive prices, while the cheapest internal LTO-9 listing rose when a lower-cost option was withdrawn." + ("" if MKT.is_us else f" Compare the October and December columns for {MKT.country} in the table on this page.")),
        ("Where can I see older LTO prices?",
         "Every earlier snapshot, from September 2025 onwards, is kept on the LTO price history page with links to the full archived tables."),
    ]

    if MKT.is_us:
        changes_intro = "<p>The January and March 2026 editions were compiled from different sources and rounded, so small differences are noise. The clear moves: LTO-6 and LTO-7 media got more expensive as supply thinned, LTO-8 and LTO-9 rose a little, and LTO-10 30 TB held steady. From September to December 2026 the cheapest cartridges held steady, while the top of some ranges rose as sales ended.</p>"
        drive_para = f"<p>Drives are where prices moved: between September and October several sellers raised Quantum LTO-8 and LTO-9 drives by about 20 to 40%, and HPE drives rose as well. In December MagStor cut its own drive prices, and the first bare internal LTO-10 drive appeared, a full-height unit at {rng(gens['LTO-10']['driveInternal'], False)}. Drive prices also look very different from early 2026. The March 2026 edition estimated LTO-9 internal drives at $4,500 to $6,500; seller listings in {CURRENT_LABEL} run from {rng(gens['LTO-9']['driveInternal'], False)}. Part of that gap is method (estimates versus listings), so treat it as a warning to get quotes rather than a precise increase.</p>"
        method = "We load product pages at specialist tape resellers (Tape4Backup, LTO World, BackupWorks, TapeandMedia, MagStor, DatacenterDisk and StoragePartsDirect in this edition) and record the listed price, part number and stock note. We exclude listings the seller marks as inaccurate and prices that look like listing errors. Amazon, B&amp;H, CDW, Connection and the HPE Store blocked automated checks or showed no price, so big-box and used-market prices are not included. When a new edition is published, the previous one moves to the price history."
    else:
        changes_intro = f"<p>Prices in {MKT.country} are tracked from {EU_START_LABEL}; the earlier history comes from US sellers. The January and March 2026 US editions were compiled from different sources and rounded, so small differences are noise. The clear moves: LTO-6 and LTO-7 media got more expensive as supply thinned, LTO-8 and LTO-9 rose a little, and LTO-10 30 TB held steady. Between September and October 2026, drive prices rose at many sellers, in {MKT.country} as in the US, while cartridge prices moved less. Compare the October and December columns for {MKT.country} below.</p>"
        drive_para = f"<p>Drive prices look very different. The March 2026 US edition estimated LTO-9 internal drives at $4,500 to $6,500; US seller listings in {CURRENT_LABEL} run from {rng(US.generations['LTO-9']['driveInternal'], False, '$')}. Part of that gap is method (estimates versus listings), so treat it as a warning to get quotes rather than a precise increase.</p>"
        blocked = blocked_not_used()
        method = (f"We load product pages at sellers in {MKT.seller_region} ({esc(and_list(MKT.sellers_used()))} in this edition) and record the listed price, part number and stock note."
                  f" Prices include {round(MKT.vat * 100)}% VAT; where a seller showed a net price, VAT was added. We exclude listings the seller marks as inaccurate and prices that look like listing errors."
                  + (f" {esc(and_list(blocked))} blocked automated checks or showed no price, so {'it is' if len(blocked) == 1 else 'they are'} not included." if blocked else "")
                  + (f" Where no seller in {MKT.country} listed an item, the table shows a listing from Germany and says so in the note." if MKT.fallback_used else "")
                  + " When a new edition is published, the previous one moves to the price history.")

    where = "" if MKT.is_us else f" in {MKT.country}"
    l9, l9_drive = gens["LTO-9"]["cartridge"], gens["LTO-9"].get("driveInternal") or {}
    singles = [(gens[g]["cartridge"], f"a {gens[g]['nativeTB']:g} TB {g} tape") for g in GENS] + [(c40, "a 40 TB LTO-10 tape")]
    singles = [(item, name) for item, name in singles if item.get("low") is not None]
    lowest, highest = min(singles, key=lambda x: x[0]["low"]), max(singles, key=lambda x: x[0]["high"])
    lead_answer = (f"As of {date_text()}, a new 18 TB LTO-9 tape costs {rng(l9, True)}{where}, or {per_tb(l9)} per TB"
                   + (", the lowest cost per terabyte of any LTO generation." if cheap == "LTO-9" else f". {cheap} has the lowest cost per terabyte, at {per_tb(gens[cheap]['cartridge'])}."))
    lead_more = f"LTO tape prices run from {money(lowest[0]['low'], True)} for {lowest[1]} to {money(highest[0]['high'], True)} for {highest[1]}."
    if l9_drive.get("low") is not None:
        lead_more += f" A new internal LTO-9 tape drive costs {rng(l9_drive, False)}{fallback_note(l9_drive)}."
    no_drive = [g for g in GENS if (gens[g].get("driveInternal") or {}).get("low") is None and (gens[g].get("driveExternal") or {}).get("low") is None]
    drive_gap = f" No new {and_list(no_drive)} drive was listed at the sellers checked." if no_drive else ""

    glance = (f"{cheap} media has the lowest cost per native terabyte. LTO-10 30 TB tapes cost {rng0(l10['cartridge'])}"
              + (", and the 40 TB cartridge is now in stock." if c40.get("low") is not None else ".")
              + " Drives cost far more than earlier estimates suggested.")
    body = f"""<section class="hero"><div class="container hero-grid"><div class="hero-copy">
<p class="eyebrow">LTO tape price tracker · {CURRENT_LABEL}</p>
<h1>LTO Tape Prices: LTO-6 to LTO-10</h1>
<p><strong>{esc(lead_answer)}</strong> {esc(lead_more)} The table below lists tape and drive prices for LTO-6 to LTO-10, taken from seller listings, with cost per terabyte. See every LTO-9 listing on the <a href="/lto-tape-price-trend/lto9-price">LTO-9 tape price</a> page.</p>
<div class="signal-row"><span class="signal-chip">{sum(len((gens[g].get(k) or {}).get('datapoints', [])) for g in GENS for k in ('cartridge', 'worm', 'driveInternal', 'driveExternal'))} listings checked</span><span class="signal-chip">{cheap} cheapest per TB</span><span class="signal-chip">Updated {date_text()}</span></div>
</div>
<aside class="hero-panel"><p class="panel-label">At a glance</p><p class="panel-copy">{esc(glance)}</p>
<div class="metrics"><div class="metric"><strong>{esc(short_rng(gens['LTO-9']['cartridge']))}</strong><span>LTO-9 tape</span></div><div class="metric"><strong>{esc(short_rng(l10['cartridge']))}</strong><span>LTO-10 30 TB tape</span></div><div class="metric"><strong>{esc(short_rng(gens['LTO-9']['driveInternal']))}</strong><span>LTO-9 internal drive</span></div></div>
</aside></div></section>
<main class="page"><div class="container"><div class="section-stack">
<section class="section-card" id="summary"><p class="eyebrow">Summary</p><h2>LTO tape and drive prices, {CURRENT_LABEL}</h2>
<p>New items only, {currency_phrase()}. Ranges cover single cartridges; see each generation guide for packs and individual listings.</p>
{summary}
<p class="updated-note">Checked {date_text()}.{esc(drive_gap)}</p></section>
<section class="section-card" id="cost-per-tb"><p class="eyebrow">Cost per TB</p><h2>LTO tape storage cost per TB in 2026</h2>
<ul>{"".join(f"<li><strong>{g}</strong>: {per_tb(gens[g]['cartridge'])} per native TB</li>" for g in GENS if gens[g]['cartridge'].get('perTBLow') is not None)}</ul>
<p>Media is only part of the cost of LTO storage. A drive is a fixed cost of {rng(gens['LTO-9']['driveInternal'], False)} for a new internal LTO-9 drive, so the cost per terabyte of a whole tape storage system falls the more you store. How the parts fit together is in <a href="/lto-storage">LTO storage explained</a>, and the five-year comparison with cloud storage in <a href="/comparisons/tape-vs-cloud-5-year-cost">tape vs cloud cost</a>.</p><p>New to the format? Read <a href="/lto-tape">what LTO tape is, how it works and what each generation holds</a>. Choosing hardware? The <a href="/why-tape/lto-tape-drive">LTO tape drive buying guide</a> covers internal vs external drives, SAS vs Thunderbolt and which drive reads which tape.</p></section>
<section class="section-card" id="changes"><p class="eyebrow">What changed</p><h2>How LTO cartridge prices moved in 2026</h2>
{changes_intro}
{changes}
{drive_para}
<p><a href="/lto-tape-price-trend/history">Full LTO price history</a></p></section>
<section class="section-card" id="market"><p class="eyebrow">Market context</p><h2>What is moving the LTO market</h2><ul class="source-list">{notes}</ul></section>
<section class="section-card" id="guides"><p class="eyebrow">By generation</p><h2>LTO price guides by generation</h2><div class="link-grid">{guides}</div></section>
<section class="section-card" id="archive"><p class="eyebrow">Archive</p><h2>Earlier LTO price snapshots</h2><div class="link-grid">{archive_links}<a href="/lto-tape-price-trend/history">All history<span>Every generation side by side</span></a></div></section>
<section class="section-card" id="method"><p class="eyebrow">Method</p><h2>How we collect LTO prices</h2>
<p>{method}</p></section>
{hubspot_cta("Get the latest LTO pricebook", "Request the pricebook to compare HPE, IBM, Quantum, Fujifilm and Sony media and drives across LTO-6 to LTO-10.")}
{faq_html(faqs, "LTO price FAQ")}
</div></div></main>"""

    hub_title = f"LTO Tape Price Tracker {CURRENT_SHORT}: LTO-6 to LTO-10 Costs"
    desc = f"LTO tape prices for {CURRENT_LABEL}: LTO-6 to LTO-10 cartridges, WORM media and drives from seller listings, with cost per TB and price history."
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": f"LTO Tape Prices: LTO-6 to LTO-10 ({CURRENT_LABEL})", "description": desc, "dateModified": CURRENT_ISO,
         "datePublished": "2025-10-01", "author": {"@type": "Organization", "name": "TapeBackup.org"}, "publisher": {"@type": "Organization", "name": "TapeBackup.org", "url": "https://tapebackup.org"}, "mainEntityOfPage": "https://tapebackup.org" + path},
        breadcrumb_ld([("Home", "/"), ("LTO Prices", path)]),
        faq_ld(faqs),
    ]
    write(path, page(path, hub_title, desc, body, ld, hubspot=True, og_type="article"))
    return path


# ---------------------------------------------------------------- history + archives

# The price history as one file, written by the US build. It must stay in git: the deploy only publishes tracked files.
HISTORY_CSV = "/assets/data/lto-tape-price-history.csv"
# How each edition's cartridge ranges were made. Editions not named here are seller listings.
CSV_BASIS = {
    "aug-2026": "rounded guide ranges",
    "mar-2026": "rounded guide ranges",
    "jan-2026": "vendor listings, rounded",
    "nov-dec-2025": "vendor listings, rounded",
    "sep-oct-2025": "vendor listings, rounded",
}


def range_bounds(text):
    """('$59.99-$79.99') -> (59.99, 79.99); a single price counts as both ends; None without a price."""
    nums = [float(x.replace(",", "")) for x in re.findall(r"\$([\d,]+(?:\.\d+)?)", text or "")]
    return (nums[0], nums[min(1, len(nums) - 1)]) if nums else None


def write_history_csv(current, history):
    """One row per edition, generation and item, oldest first. Returns the number of rows."""
    rows = []

    def add(edition, date, gen, item, bounds, basis, url):
        if not bounds:
            return
        low, high = bounds
        tb = NATIVE[gen]
        per = [f"{x / tb:.2f}" for x in bounds] if item == "cartridge" else ["", ""]
        rows.append([edition, date, gen, f"{tb:g}", item, f"{low:.2f}", f"{high:.2f}", *per, basis, url])

    for s in reversed(history["snapshots"]):
        url = f"https://tapebackup.org/lto-tape-price-trend/{s['slug']}"
        basis = CSV_BASIS.get(s["slug"], "seller listings")
        for gen, c in s["cartridges"].items():
            add(s["label"], s["published"], gen, "cartridge", range_bounds(c["range"]), basis, url)
        for gen, d in (s.get("drives") or {}).items():
            for kind in ("internal", "external"):
                text = d.get(kind, "")
                drive_basis = basis if basis == "seller listings" else "estimate, refurbished" if "refurb" in text else "estimate"
                add(s["label"], s["published"], gen, f"{kind} drive", range_bounds(text), drive_basis, url)
    for gen in GENS:
        g = current["generations"][gen]
        for key, item in (("cartridge", "cartridge"), ("driveInternal", "internal drive"), ("driveExternal", "external drive")):
            x = g.get(key) or {}
            add(CURRENT_LABEL, CURRENT_ISO, gen, item, (x["low"], x["high"]) if x.get("low") is not None else None, "seller listings", "https://tapebackup.org/lto-tape-price-trend")
    path = ROOT + HISTORY_CSV
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["edition", "date", "generation", "native_tb", "item", "low_usd", "high_usd", "low_usd_per_tb", "high_usd_per_tb", "basis", "source"])
        w.writerows(rows)
    return len(rows)


def history_trend(current, first):
    """What moved between the first snapshot and the current edition, only where both ends of the range agree."""
    rose, unclear = [], []
    for gen in GENS:
        old, now = range_bounds(first["cartridges"][gen]["range"]), current["generations"][gen]["cartridge"]
        name = "LTO-10 30 TB" if gen == "LTO-10" else gen
        if now["low"] > old[0] and now["high"] > old[1]:
            rose.append((gen, name, first["cartridges"][gen]["range"], rng(now, True)))
        elif now["low"] <= old[0] and now["high"] >= old[1]:
            unclear.append(name)
    out = []
    if rose:
        gen, _, old, new = next((r for r in rose if r[0] == "LTO-9"), rose[-1])
        out.append(f"From the {first['label']} edition to {CURRENT_LABEL}, both the lowest and the highest price rose for {and_list([r[1] for r in rose])} tapes. {gen} was {old.replace('-', ' to ')} and is now {new}.")
    if unclear:
        out.append(f"For {and_list(unclear)} tapes the range got wider in both directions, so the data shows no clear rise or fall.")
    out.append("The 2025 editions quoted about one price per brand. Editions since September 2026 list every new cartridge we found, which widens a range by itself, so compare the low ends first.")
    return " ".join(out)


def build_history(current, history):
    path = "/lto-tape-price-trend/history"
    snaps = history["snapshots"]
    gens_all = ["LTO-5"] + GENS
    if MKT.is_us:
        head = ["Generation", f"{CURRENT_LABEL} (current)"] + [s["label"] for s in snaps]
    else:
        prev_local = previous_generations(MKT.code)
        head = ["Generation", f"{CURRENT_LABEL}, {MKT.country_short}"] + ([f"{PREV_LABEL}, {MKT.country_short}"] if prev_local else []) + [f"{CURRENT_LABEL}, US"] + [f"{s['label']} (US)" for s in snaps]
    rows = []
    for gen in gens_all:
        cur = current["generations"].get(gen)
        row = [f"<strong>{gen}</strong>", esc(rng(cur["cartridge"], True)) if cur else "Not tracked"]
        if not MKT.is_us:
            if prev_local:
                pc = prev_local.get(gen)
                row.append(esc(rng(pc["cartridge"], True)) if pc else "Not tracked")
            ucur = US.generations.get(gen)
            row.append(esc(rng(ucur["cartridge"], True, "$")) if ucur else "Not tracked")
        for s in snaps:
            c = s.get("cartridges", {}).get(gen)
            row.append(esc(c["range"]) if c else "")
        rows.append(row)
    drive_rows = []
    for gen in GENS:
        cur = current["generations"][gen]
        m = next(s for s in snaps if s["slug"] == "mar-2026")["drives"].get(gen, {})
        r = [f"<strong>{gen}</strong>", esc(rng(cur.get("driveInternal", {}), False)), esc(rng(cur.get("driveExternal", {}), False))]
        if not MKT.is_us:
            ug = US.generations[gen]
            r += [esc(rng(ug.get("driveInternal", {}), False, "$")), esc(rng(ug.get("driveExternal", {}), False, "$"))]
        r += [esc(m.get("internal", "")), esc(m.get("external", ""))]
        drive_rows.append(r)
    cards = "".join(
        f'<a href="/lto-tape-price-trend/{s["slug"]}">{esc(s["label"])}<span>{esc(s["summary"].split(". ")[0].rstrip(".") + ".")}</span></a>' for s in snaps
    )
    if MKT.is_us:
        intro = "Every LTO price snapshot TapeBackup.org has published since September 2025, side by side. For current LTO tape prices, see the <a href=\"/lto-tape-price-trend\">LTO tape price tracker</a>; when a new edition goes out, the previous one is archived here."
        drive_head = ["Generation", f"Internal, {CURRENT_LABEL}", f"External, {CURRENT_LABEL}", "Internal, March 2026", "External, March 2026"]
        drive_intro = f"Drive prices were first tracked in March 2026 as estimated street ranges. The {CURRENT_LABEL} figures are seller listings for new standalone SAS drives."
        panel = f"{len(snaps) + 1} editions from September 2025 to {CURRENT_LABEL}. Older editions mixed individual listings and rounded guide ranges, so read the trend, not the cents."
    else:
        intro = f"Every LTO price snapshot TapeBackup.org has published since September 2025, side by side. Columns marked {MKT.country_short} are prices from sellers there; the others are US snapshots in US dollars before sales tax. For current LTO tape prices, see the <a href=\"/lto-tape-price-trend\">LTO tape price tracker</a>."
        drive_head = ["Generation", f"Internal, {MKT.country_short}", f"External, {MKT.country_short}", f"Internal, US {CURRENT_LABEL}", f"External, US {CURRENT_LABEL}", "Internal, US March 2026", "External, US March 2026"]
        drive_intro = f"US drive prices were first tracked in March 2026 as estimated street ranges. The {CURRENT_LABEL} figures are seller listings for new standalone SAS drives, in {MKT.country} including VAT and in the US before sales tax."
        panel = f"{len(snaps) + 1} US editions from September 2025 to {CURRENT_LABEL}, plus the {MKT.country_short} editions since {EU_START_LABEL}. Older editions mixed individual listings and rounded guide ranges, so read the trend, not the cents."
    trend = download = ""
    desc = "LTO tape price history from September 2025 to 2026: LTO-5 to LTO-10 cartridge and drive prices from every archived TapeBackup.org snapshot."
    ld = [breadcrumb_ld([("Home", "/"), ("LTO Prices", "/lto-tape-price-trend"), ("Price history", path)])]
    if MKT.is_us:
        n_rows = write_history_csv(current, history)
        trend = f"\n<p>{esc(history_trend(current, snaps[-1]))}</p>"
        cite = f"TapeBackup.org, LTO Tape Price History, {CURRENT_LABEL} edition, https://tapebackup.org{path}"
        download = f"""
<section class="section-card" id="data"><p class="eyebrow">Data</p><h2>Download and cite this data</h2>
<p><a href="{HISTORY_CSV}" download>Download the LTO price history as CSV</a>: {n_rows} rows with the lowest and highest price per edition, generation and item, plus cartridge cost per native terabyte.</p>
<p>We open seller product pages, record the listed price of new single cartridges and standalone drives, and keep the lowest and highest price for each generation. Prices are in US dollars before tax and shipping, and LTO-10 rows are the 30 TB cartridge. The basis column marks the editions that used rounded ranges or estimates.</p>
<p>Suggested citation: {esc(cite)}</p>
<p>Free to quote and chart with a link to this page.</p></section>"""
        desc = "LTO tape price history since September 2025: LTO-5 to LTO-10 cartridge and drive prices from every snapshot, with a CSV to download and cite."
        ld.append({"@context": "https://schema.org", "@type": "Dataset", "name": "LTO tape and drive price history",
                   "description": f"Lowest and highest US prices of new LTO cartridges and tape drives, by generation, in every TapeBackup.org edition from September 2025 to {CURRENT_LABEL}, with cartridge cost per native terabyte.",
                   "url": "https://tapebackup.org" + path, "dateModified": CURRENT_ISO, "temporalCoverage": f"2025-09/{CURRENT_ISO}", "isAccessibleForFree": True,
                   "creator": {"@type": "Organization", "name": "TapeBackup.org", "url": "https://tapebackup.org"},
                   "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": "https://tapebackup.org" + HISTORY_CSV}]})
    body = f"""<section class="hero"><div class="container hero-grid"><div class="hero-copy">
<p class="eyebrow">LTO price history</p><h1>LTO Tape Price History</h1>
<p>{intro}</p>
</div><aside class="hero-panel"><p class="panel-label">Snapshots</p><p class="panel-copy">{panel}</p></aside></div></section>
<main class="page"><div class="container"><div class="section-stack">
<section class="section-card" id="cartridges"><p class="eyebrow">Media</p><h2>LTO cartridge price history</h2>{trend}
<p>The August 2026 column holds rounded guide ranges published that month, not seller listings, so leave it out of any trend. That is why its LTO-7 range is lower than in every other edition.</p>
{table(head, rows, "LTO cartridge price history")}</section>
<section class="section-card" id="drives"><p class="eyebrow">Hardware</p><h2>LTO drive price history</h2>
<p>{drive_intro}</p>
{table(drive_head, drive_rows, "LTO drive price history")}</section>{download}
<section class="section-card" id="snapshots"><p class="eyebrow">Archive</p><h2>Archived snapshots</h2><div class="link-grid">{cards}</div></section>
</div></div></main>"""
    write(path, page(path, "LTO Tape Price History: 2025 to 2026 | TapeBackup", desc, body, ld))
    return path


ARCHIVE_TITLES = {
    "oct-2026": "LTO Tape Prices October 2026 (Archive) | TapeBackup",
    "sep-2026": "LTO Tape Prices September 2026 (Archive) | TapeBackup",
    "aug-2026": "LTO Tape Prices August 2026 (Archive) | TapeBackup",
    "mar-2026": "LTO Tape and Drive Prices March 2026 (Archive)",
    "jan-2026": "LTO Tape Prices January 2026 (Archive) | TapeBackup",
    "nov-dec-2025": "LTO Tape Prices Nov to Dec 2025 (Archive) | TapeBackup",
    "sep-oct-2025": "LTO Tape Prices Sep to Oct 2025 (Archive) | TapeBackup",
}


def build_archive(snap, history):
    path = f"/lto-tape-price-trend/{snap['slug']}"
    parts = []
    rows = []
    for gen in ["LTO-5"] + GENS:
        c = snap.get("cartridges", {}).get(gen)
        if not c:
            continue
        rows.append([f"<strong>{gen}</strong>", f"{NATIVE[gen]:g} TB", esc(c["range"]), esc(c.get("perTB") or range_per_tb(c["range"], gen)), esc(c.get("trend", "").capitalize()), esc(c.get("previous", ""))])
    has_trend = any(r[4] for r in rows)
    has_prev = any(r[5] for r in rows)
    headers = ["Generation", "Native", "Cartridge price", "Per native TB"] + (["Trend"] if has_trend else []) + (["Previous range"] if has_prev else [])
    rows = [r[:4] + ([r[4]] if has_trend else []) + ([r[5]] if has_prev else []) for r in rows]
    parts.append(f'<section class="section-card" id="cartridges"><p class="eyebrow">Media</p><h2>LTO cartridge prices, {esc(snap["label"])}</h2>{table(headers, rows, "Cartridge prices")}</section>')

    vendor_blocks = []
    for gen in ["LTO-5"] + GENS:
        c = snap.get("cartridges", {}).get(gen)
        if c and c.get("vendors"):
            vendor_blocks.append(f"<h3>{gen}: {esc(c['range'])}</h3>" + table(["Brand or part", "Price"], [[esc(v), esc(p)] for v, p in c["vendors"]], f"{gen} prices", num_cols=(1,)))
    if vendor_blocks:
        parts.append(f'<section class="section-card" id="by-brand"><p class="eyebrow">By brand</p><h2>Prices by manufacturer</h2>{"".join(vendor_blocks)}</section>')

    if snap.get("drives"):
        drows = [[f"<strong>{g}</strong>", esc(d["internal"]), esc(d["external"])] for g, d in snap["drives"].items()]
        vend = "".join(
            f"<h3>{esc(v['vendor'])}</h3>" + table(["Generation", "Internal or module", "External"], [[esc(a), esc(b), esc(c)] for a, b, c in v["rows"]], v["vendor"])
            for v in snap.get("driveVendors", [])
        )
        parts.append(f'<section class="section-card" id="drives"><p class="eyebrow">Hardware</p><h2>LTO drive prices, {esc(snap["label"])}</h2><p>{esc(snap.get("drivesNote", "Estimated street prices for single standalone drives."))}</p>{table(["Generation", "Internal or module", "External or tabletop"], drows, "Drive prices")}{vend}</section>')

    if snap.get("notes"):
        parts.append('<section class="section-card" id="notes"><p class="eyebrow">Notes</p><h2>Notes on this snapshot</h2><ul>' + "".join(f"<li>{esc(n)}</li>" for n in snap["notes"]) + "</ul></section>")

    others = "".join(
        f'<a href="/lto-tape-price-trend/{s["slug"]}">{esc(s["label"])}<span>Archived snapshot</span></a>' for s in history["snapshots"] if s["slug"] != snap["slug"]
    )
    parts.append(f'<section class="section-card" id="more"><p class="eyebrow">More history</p><h2>Other LTO price snapshots</h2><div class="link-grid"><a href="/lto-tape-price-trend">{CURRENT_LABEL} prices<span>Current edition</span></a><a href="/lto-tape-price-trend/history">All history<span>Every generation side by side</span></a>{others}</div></section>')

    body = f"""<section class="hero"><div class="container hero-grid"><div class="hero-copy">
<p class="eyebrow">Archived LTO prices · {esc(snap['period'])}</p><h1>LTO Tape Prices: {esc(snap['label'])}</h1>
<p>{esc(snap['summary'])}</p></div>
<aside class="hero-panel"><p class="panel-label">Archived snapshot</p><p class="panel-copy">{esc(snap['source'])}</p></aside></div></section>
<main class="page"><div class="container">
<div class="archive-banner">This is an archived price snapshot and is no longer updated. For current prices see the <a href="/lto-tape-price-trend">{CURRENT_LABEL} LTO price tracker</a>.</div>
<div class="section-stack">{''.join(parts)}</div></div></main>"""
    gens_listed = [g for g in ["LTO-5"] + GENS if g in snap.get("cartridges", {})]
    desc = f"Archived LTO tape prices for {snap['period']}: {gens_listed[0]} to {gens_listed[-1]} cartridge prices" + (" and drive prices" if snap.get("drives") else "") + ", kept for price history."
    if len(desc) > 158:
        desc = f"Archived LTO prices for {snap['label']}: {gens_listed[0]} to {gens_listed[-1]} cartridges" + (" and drives" if snap.get("drives") else "") + ", kept for price history."
    ld = [breadcrumb_ld([("Home", "/"), ("LTO Prices", "/lto-tape-price-trend"), ("Price history", "/lto-tape-price-trend/history"), (snap["label"], path)])]
    write(path, page(path, ARCHIVE_TITLES[snap["slug"]], desc, body, ld))
    return path


def build_all(market="us"):
    """Build the price pages for one market. Archives exist only in English (US data)."""
    set_market(market)
    current = current_data()
    history = load("price-history.json")
    paths = [build_hub(current, history), build_history(current, history)]
    for gen in GENS:
        paths.append(build_gen_page(gen, current["generations"][gen], history, current))
    if MKT.is_us:
        for snap in history["snapshots"]:
            paths.append(build_archive(snap, history))
    return paths, current


if __name__ == "__main__":
    print("\n".join(build_all()[0]))
