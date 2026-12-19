"""LTO part number lookup and tape library model pages (December 2026).

Facts: data/research/part-numbers-2026-12.json (vendor QuickSpecs, IBM docs, reseller
pages where noted; checked 19 December 2026). Page text: data/parts-copy.json
(drafted by Antigravity Gemini Helium from those facts, reviewed). Prices: the
current market's seller listings, so a monthly refresh updates every table.
"""

import json
import os
import re

import build_prices as BP
from build_articles import article, sec, table
from build_prices import CURRENT_LABEL, money, rng
from markets import brand_of
from site_shell import ROOT, esc

PUBLISHED = "2026-12-20"
FACTS = os.path.join(ROOT, "data", "research", "part-numbers-2026-12.json")
COPY = os.path.join(ROOT, "data", "parts-copy.json")
GENS = ["LTO-6", "LTO-7", "LTO-8", "LTO-9", "LTO-10"]
ITEM_LABEL = {"cartridge": "Data cartridge", "cartridge40TB": "Data cartridge, 40 TB", "worm": "WORM cartridge",
              "driveInternal": "Internal drive", "driveExternal": "External drive"}
LIBRARIES = {  # path -> model name prefix in the facts file
    "/lto-tape-library/hpe-msl2024": "HPE Storage MSL2024",
    "/lto-tape-library/hpe-msl3040": "HPE Storage MSL3040",
    "/lto-tape-library/hpe-msl4048": "HPE StoreEver MSL4048",
    "/lto-tape-library/hpe-msl6480": "HPE Storage MSL6480",
    "/lto-tape-library/ibm-ts2900": "IBM TS2900",
    "/lto-tape-library/ibm-ts4300": "IBM TS4300",
}


def _load():
    with open(FACTS, encoding="utf-8") as f:
        facts = json.load(f)
    with open(COPY, encoding="utf-8") as f:
        copy = json.load(f)["pages"]
    return facts, copy


def _pn(sku):
    m = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9#\-\.]+)", sku or "")
    return m.group(1).upper() if m else ""


def tracked(current):
    """{part number: {gen, item, brand, prices[]}} from this market's listings (single units only)."""
    out = {}
    for gen in GENS:
        g = current["generations"].get(gen, {})
        for item in ITEM_LABEL:
            for d in (g.get(item) or {}).get("datapoints", []):
                pn = _pn(d.get("sku"))
                if not pn or d.get("pack") or not re.search(r"\d", pn):
                    continue
                e = out.setdefault(pn, {"gen": gen, "item": item, "brand": brand_of(d), "prices": []})
                e["prices"].append(d["price"])
    return out


def _sources(urls):
    return " ".join(f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">[{i}]</a>' for i, u in enumerate(urls[:3], 1))


def _prose(section):
    return "".join(f"<p>{esc(p)}</p>" for p in section["paragraphs"])


def _copy_sections(c, eyebrow_skip=()):
    return [sec(s["eyebrow"], s["heading"], _prose(s)) for s in c["sections"] if s["heading"] not in eyebrow_skip]


def build_lookup(current, facts, copy):
    path = "/lto-part-numbers"
    c = copy[path]
    seen = tracked(current)
    sections = []
    # live prices for every part number we track in this market
    for gen in GENS:
        rows = [[f"<strong>{esc(pn)}</strong>", esc(e["brand"] or "Other"), esc(ITEM_LABEL[e["item"]]),
                 esc(money(min(e["prices"]), True)), str(len(e["prices"]))]
                for pn, e in sorted(seen.items(), key=lambda kv: (list(ITEM_LABEL).index(kv[1]["item"]), kv[0])) if e["gen"] == gen]
        if rows:
            slug = gen.lower().replace("-", "")
            sections.append(sec(f"{gen} prices", f"{gen} part numbers with current prices",
                                table(["Part number", "Brand", "Type", "Lowest listing", "Listings"], rows, f"{gen} part numbers")
                                + f'<p>Lowest single-unit listing seen at the sellers we checked, {esc(BP.date_text())}. Full listings are on the <a href="/lto-tape-price-trend/{slug}-price">{gen} price page</a>.</p>'))
    # cross-reference from vendor documents
    for gen in ["LTO-4", "LTO-5"] + GENS:
        rows = [[f"<strong>{esc(x['pn'])}</strong>", esc(x["brand"]), esc(x.get("type", "")),
                 esc(f"{x['native_tb']:g} TB" if x.get("native_tb") else ""), esc(x.get("notes", "")), _sources(x.get("sources", []))]
                for x in facts["cartridges"] if x.get("generation") == gen]
        if rows:
            sections.append(sec("Cross-reference", f"{gen} cartridge part numbers by brand",
                                table(["Part number", "Brand", "Type", "Native", "Notes", "Source"], rows, f"{gen} cartridge cross-reference")))
    other = [[f"<strong>{esc(x['pn'])}</strong>", esc(x["brand"]), esc(x.get("type", "")), esc(x.get("notes", "")), _sources(x.get("sources", []))]
             for x in facts["cartridges"] if x.get("generation") not in ["LTO-4", "LTO-5"] + GENS]
    if other:
        sections.append(sec("Cross-reference", "Cleaning and other cartridges",
                            table(["Part number", "Brand", "Type", "Notes", "Source"], other, "Cleaning and other cartridges")))
    drives = [[f"<strong>{esc(x['pn'])}</strong>", esc(x["brand"]), esc(x.get("model_name", "")), esc(x.get("generation", "")),
               esc(x.get("form", "")), esc(x.get("interface", "")), _sources(x.get("sources", []))] for x in facts["drives"]]
    sections.append(sec("Drives", "LTO drive and drive kit part numbers",
                        table(["Part number", "Brand", "Name", "Generation", "Form", "Interface", "Source"], drives, "LTO drive part numbers")))
    libs = []
    for x in facts["libraries"]:
        link = next((p for p, name in LIBRARIES.items() if x["model"].startswith(name)), None)
        name = f'<a href="{link}">{esc(x["model"])}</a>' if link else esc(x["model"])
        libs.append([name, esc(", ".join(x.get("base_part_numbers") or [])), esc(x.get("slots", "")), esc(x.get("supported_lto_generations", "")), esc(x.get("status", ""))])
    sections.append(sec("Libraries", "Tape library and autoloader part numbers",
                        table(["Model", "Base part numbers", "Slots", "LTO generations", "Status"], libs, "Tape library part numbers")))
    sections = _copy_sections(c)[:2] + sections + _copy_sections(c)[2:]
    return article(path, c["title"], c["description"], c["h1"], c["answer"], "Part number lookup", sections, c["faqs"],
                   PUBLISHED, [("Home", "/"), ("LTO tape", "/lto-tape"), ("Part numbers", path)], modified=PUBLISHED)


def build_library_page(path, current, facts, copy):
    c = copy[path]
    x = next(l for l in facts["libraries"] if l["model"].startswith(LIBRARIES[path]))
    spec = [[esc(k), esc(v if isinstance(v, str) else ", ".join(v))] for k, v in (
        ("Base part numbers", x.get("base_part_numbers") or []), ("Form factor", x.get("form_factor", "")),
        ("Cartridge slots", x.get("slots", "")), ("Drives", x.get("max_drives", "")),
        ("Most slots when expanded", x.get("max_slots_expanded", "")), ("LTO generations", x.get("supported_lto_generations", "")),
        ("Interfaces", x.get("interfaces", "")), ("Status", x.get("status", "")), ("Successor", x.get("successor", "")),
        ("Notes", x.get("notes", ""))) if v]
    g = current["generations"]
    media = [[esc(gen), esc(rng(g[gen]["cartridge"], True)), esc(BP.per_tb(g[gen]["cartridge"]))]
             for gen in ("LTO-8", "LTO-9", "LTO-10") if gen in x.get("supported_lto_generations", "") and g.get(gen, {}).get("cartridge", {}).get("low")]
    sections = _copy_sections(c)[:1]
    sections.append(sec("Specifications", f"{x['model']} specifications",
                        table(["Item", "Detail"], spec, f"{x['model']} specifications") + f"<p>Sources: {_sources(x.get('sources', []))}</p>"))
    if media:
        sections.append(sec("Media prices", f"Cartridge prices for this library, {CURRENT_LABEL}",
                            table(["Generation", "New data cartridge", "Per native TB"], media, "Cartridge prices")
                            + '<p>From the <a href="/lto-tape-price-trend">LTO price tracker</a>. Part numbers for each brand are in the <a href="/lto-part-numbers">LTO part number lookup</a>.</p>'))
    sections += _copy_sections(c)[1:]
    others = "".join(f'<li><a href="{p}">{esc(LIBRARIES[p])}</a></li>' for p in LIBRARIES if p != path)
    sections.append(sec("Compare", "Other library models", f'<ul>{others}</ul><p>How a library compares with a single drive or an autoloader: <a href="/lto-tape-library">LTO tape library guide</a>.</p>'))
    return article(path, c["title"], c["description"], c["h1"], c["answer"], "Tape library model", sections, c["faqs"],
                   PUBLISHED, [("Home", "/"), ("LTO tape library", "/lto-tape-library"), (x["model"], path)], modified=PUBLISHED)


def build_all(current):
    facts, copy = _load()
    return [build_lookup(current, facts, copy)] + [build_library_page(p, current, facts, copy) for p in LIBRARIES]
