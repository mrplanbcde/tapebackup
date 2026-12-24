"""Build the non-price pages: restored guides, tools, contact, homepage, 404.

The guides under data/legacy-pages/ were captured from the React app that ran
the site until June 2026. When that app was replaced by a homepage-only file,
these URLs silently started rendering the homepage. They are now plain HTML.
"""

import html
import json
import os
import re

from bs4 import BeautifulSoup, NavigableString, Tag

import build_prices as BP
from build_articles import GIB_PER_TB, cloud_data, restore_usd, sec, table, tape_cost
from markets import brand_of
from site_shell import GENS, ROOT, SITE, breadcrumb_ld, disclosure, esc, faq_html, faq_ld, hubspot_cta, page, slug_for, write, figure

KEEP_BLOCK = {"h1", "h2", "h3", "h4", "p", "ul", "ol", "table", "blockquote", "pre", "hr"}
INLINE = {"strong", "b", "em", "i", "a", "code", "br", "span", "sup", "sub", "small"}
DROP = {"svg", "script", "style", "input", "select", "textarea", "form", "canvas", "nav", "img", "label", "noscript"}
ALLOWED_ATTRS = {"a": {"href"}, "td": {"colspan", "rowspan"}, "th": {"colspan", "rowspan"}}

LEGACY = {
    "/why-tape": ("why-tape", "Tape Backup: How It Works and Why LTO Still Wins", "What tape backup is, how it works, what a tape backup system needs, and why LTO still wins for archives: low cost per TB, offline copies and long life."),
    "/why-tape/lto-vs-hdd": ("why-tape__lto-vs-hdd", "Tape vs HDD: LTO Tape vs Hard Drive for Backup", "Tape vs HDD for backup: the cost of a 100 TB copy, where LTO tape starts to cost less than hard drives, and how speed, lifespan and failures compare."),
    "/resources": ("resources", "Tape Backup Resources and LTO Guides | TapeBackup", "LTO tape backup resources: price guides, buying advice for used tapes, backup software reviews, vendor links and official LTO references in one place."),
    "/resources/cheap-lto-tapes": ("resources__cheap-lto-tapes", "Cheap LTO Tapes: How to Buy Used Tape Safely", "How to buy cheap or used LTO tapes without losing data: what to check, which sellers and generations to avoid, and when new media is worth paying for."),
    "/resources/tape-backup-software/catalogicdpx": ("resources__tape-backup-software__catalogicdpx", "Catalogic DPX Review: Tape Backup and LTO Support", "Catalogic DPX reviewed as tape backup software: LTO drive and library support, NDMP, disk to tape workflows, encryption and where it fits."),
    "/about": ("about", "About TapeBackup.org: How We Check LTO Prices", "Who TapeBackup.org is for, how we collect LTO tape and drive prices and how often, how to report an error, and our disclosure of paid work."),
    "/comparisons": ("comparisons", "Tape Backup vs Cloud Backup vs Disk: Cost and Restores", "Tape backup vs cloud backup vs disk: restore time, offline protection, lifespan and cost from 100 TB to 1 PB, with a source for each price."),
    "/lto-tape-brand": ("lto-tape-brand", "LTO Tape Brands: Who Really Makes Your Cartridges", "Only Fujifilm and Sony make LTO tape. See how HPE, IBM, Quantum and Dell cartridges compare, and whether the brand on the label matters."),
    "/best-tape-backup-software": ("best-tape-backup-software", "Tape Backup Software 2026: Best LTO Options Compared", "Tape backup software for LTO drives and libraries compared: Catalogic DPX, Veeam, Commvault, and Bacula, Bareos or Proxmox Backup Server for small setups."),
}

# Date of the last real content change; other pages keep the date they were restored.
MODIFIED = {
    "/about": "2027-01-01",
    "/comparisons": "2027-01-19",
    "/why-tape": "2027-01-19",
    "/why-tape/lto-vs-hdd": "2027-01-26",
    "/best-tape-backup-software": "2026-12-01",
}


# New Seagate and WD enterprise drives of 20 to 24 TB, lowest and highest listing per TB, seen 24 December 2026:
# Exos X20 20 TB at $829.99 to Ultrastar DC HC590 24 TB at $1,360. Update the date and links with the numbers.
HDD_USD_PER_TB = (42, 57)
HDD_USD_TOP = 73  # WD Ultrastar 20 TB, the highest listing on the same page
HDD_SEEN = "24 December 2026"
HDD_SOURCES = (("20 TB", "https://datacenterdisk.com/hdd/20tb"), ("24 TB", "https://datacenterdisk.com/hdd/24tb"))


def hdd_note():
    """Where the disk price comes from, for pages that quote it."""
    links = " and ".join(f'<a href="{u}" rel="nofollow noopener" target="_blank">{t}</a>' for t, u in HDD_SOURCES)
    conv = "" if BP.MKT.is_us else " (converted from US dollars)"
    return (f"The disk price of {price_facts()['hdd_pertb']} per TB{conv} covers most new Seagate and WD enterprise drives on Amazon US "
            f"on {HDD_SEEN}, from DatacenterDisk's {links} listings. A few 20 TB models were listed higher, up to about {fxm(HDD_USD_TOP, 1)} per TB.")


def fx_round(usd, step):
    """A rough USD estimate in the current market's currency, rounded to a sensible step."""
    v = BP.MKT.from_usd(usd)
    if not BP.MKT.is_us:
        step = step * (5 if BP.MKT.currency == "PLN" and step < 50 else 1)
    return int(round(v / step) * step) if step else v


def fxm(usd, step):
    return f"{BP.MKT.sym}{fx_round(usd, step):,}"


def five_year_facts(g):
    """Five-year cost of one LTO-9 copy against S3 Glacier Deep Archive, from the model on /comparisons/tape-vs-cloud-5-year-cost."""
    deep = cloud_data()[0]["providers"]["aws_glacier_deep_archive"]
    out = {}
    for tb in (1, 100, 500, 1000):
        t = tape_cost(tb, g, 1)
        gib = tb * GIB_PER_TB
        cloud = BP.MKT.from_usd(gib * deep["storagePerGBMonth"] * 60)
        restore = BP.MKT.from_usd(restore_usd(deep, tb))
        out.update({f"tape{tb}": f"{BP.money0(t['lo'])} to {BP.money0(t['hi'])}", f"tape{tb}_lo": t["lo"], f"tape{tb}_hi": t["hi"],
                    f"tape{tb}_kit": f"{t['cartridges']} cartridges, {t['drives']} drive{'s' if t['drives'] > 1 else ''}",
                    f"cloud{tb}": BP.money0(cloud), f"cloud{tb}_v": cloud, f"restore{tb}": BP.money0(restore), f"restore{tb}_v": restore})
    return out


def tape_break_even(g, hdd):
    """TB kept (one copy) at which a new tape drive plus cartridges matches bare hard drives, rounded to 10 TB."""
    def span(gen):
        t, d = g[gen]["cartridge"], g[gen]["driveInternal"]
        return (round(d["low"] / (hdd[1] - t["perTBLow"]), -1), round(d["high"] / (hdd[0] - t["perTBHigh"]), -1))
    lto8, lto9 = span("LTO-8"), span("LTO-9")
    return {"tape_wins_from": f"{lto8[0]:.0f}", "tape9_wins": f"{lto9[0]:.0f} to {lto9[1]:.0f}"}


def price_facts():
    """Figures the guides quote, computed from the current market's listings."""
    g = BP.MKT.generations
    c = lambda gen: g[gen]["cartridge"]
    drive = lambda gen: g[gen].get("driveInternal") or {}
    l8, l9 = c("LTO-8"), c("LTO-9")
    sym = BP.MKT.sym
    lo89 = min(x for x in (l8.get("perTBLow"), l9.get("perTBLow")) if x is not None)
    hi89 = max(x for x in (l8.get("perTBHigh"), l9.get("perTBHigh")) if x is not None)
    cur_plural = {"USD": "dollars", "EUR": "euros", "PLN": "złoty"}[BP.MKT.currency]
    hdd = [fx_round(v, 1) for v in HDD_USD_PER_TB]
    return {
        "lto9_pertb0": BP.per_tb0(l9), "lto9_pertb": BP.per_tb(l9), "lto8_pertb": BP.per_tb(l8),
        "lto10_pertb": BP.per_tb(c("LTO-10")), "lto10_pertb0": BP.per_tb0(c("LTO-10")),
        "lto6_rng0": BP.rng0(c("LTO-6")), "lto7_rng0": BP.rng0(c("LTO-7")), "lto8_rng0": BP.rng0(l8),
        "lto9_rng0": BP.rng0(l9), "lto10_rng0": BP.rng0(c("LTO-10")),
        "media_pertb_89": f"{sym}{round(lo89)} to {sym}{round(hi89)}",
        "drive_lo8": BP.money0(drive("LTO-8").get("low")) if drive("LTO-8").get("low") else "n/a",
        "drive_hi9": BP.money0(drive("LTO-9").get("high")) if drive("LTO-9").get("high") else "n/a",
        "drive8_rng0": BP.rng0(drive("LTO-8")), "drive9_rng0": BP.rng0(drive("LTO-9")),
        **tape_break_even(g, hdd),
        "hdd_pertb": " to ".join(f"{sym}{v:,}" for v in hdd), "hdd_pertb_low": hdd[0], "hdd_pertb_high": hdd[1],
        **five_year_facts(g),
        "cloud_pertb_year": f"{fxm(20, 5)} to {fxm(50, 5)}+",
        "ext_premium": f"{fxm(1000, 500)} to {fxm(2000, 500)}", "lib_from": fxm(5000, 500),
        "tco_tape": fxm(75000, 5000), "tco_disk": fxm(300000, 10000), "tco_cloud": fxm(2000000, 100000),
        "tco10y_tape": f"{fxm(5, 1)} to {fxm(10, 1)}", "tco10y_cloud": f"{fxm(200, 10)} to {fxm(500, 10)}+",
        "month": BP.CURRENT_LABEL, "cur_plural": cur_plural,
        "temp_install": "50-110°F (10-43°C)" if BP.MKT.is_us else "10-43°C",
        "temp_store": "60-90°F (16-32°C)" if BP.MKT.is_us else "16-32°C",
        "usd_word": "$" if BP.MKT.is_us else "USD ",
    }


def brand_split(gen):
    """Price range of major-brand (HPE/IBM/Quantum/Dell) and OEM (Fujifilm/Sony) single cartridges."""
    dps = [d for d in (BP.MKT.generations[gen]["cartridge"].get("datapoints") or []) if not d.get("pack")]
    major = [d["price"] for d in dps if brand_of(d) in ("HPE", "IBM", "Quantum", "Dell")]
    oem = [d["price"] for d in dps if brand_of(d) in ("Fujifilm", "Sony")]
    f = lambda xs: BP.rng0({"low": min(xs), "high": max(xs)}) if xs else "Not listed"
    return f(major), f(oem)


def price_rewrites():
    """(old, new) replacements for prices quoted in the restored guides, filled from current listings."""
    F = price_facts()
    rw = [
        ("Drives range from $3,000 (LTO-8) to $6,500 (LTO-9).", "New standalone drives list from about {drive_lo8} (LTO-8) to {drive_hi9} (LTO-9) as of {month}."),
        ("LTO-9 tapes cost ~$70-90 (18 TB = $4-5/TB). LTO-10 approaches $3-4/TB.", "LTO-9 tapes cost about {lto9_rng0} in {month} ({lto9_pertb} per TB). LTO-10 30 TB tapes run about {lto10_pertb} per TB."),
        ("tape media costing approximately $3-6 per TB", "tape media costing roughly {media_pertb_89} per TB on LTO-8 and LTO-9"),
        ("LTO-8 tapes (12 TB native) typically cost $70-90, translating to approximately $6-7.50 per TB", "LTO-8 tapes (12 TB native) cost about {lto8_rng0} in {month}, roughly {lto8_pertb} per TB"),
        ("LTO-9 tapes (18 TB native) provide similar per-TB pricing, while LTO-10 (30 TB native) is expected to approach $3-4 per TB at volume.", "LTO-9 tapes (18 TB native) cost {lto9_pertb} per TB, while LTO-10 30 TB tapes still cost {lto10_pertb} per TB."),
        ("The primary investment is the tape drive itself ($3,000-$6,500)", "The primary investment is the tape drive itself (about {drive_lo8} to {drive_hi9} for new LTO-8 and LTO-9 drives in {month})"),
        ("with tape libraries ranging from $5,000 to hundreds of thousands of dollars", "with tape libraries ranging from {lib_from} to hundreds of thousands of {cur_plural}"),
        ("cost-efficiency ($3-6/TB)", "cost-efficiency (about {lto9_pertb0} per TB on LTO-9)"),
        ("<strong>$3-6/TB</strong> for LTO-10 media (vs $15-30/TB for disk)", "<strong>{lto9_pertb0} per TB</strong> for LTO-9 media and {lto10_pertb0} for LTO-10 (vs {hdd_pertb} per TB for disk)"),
        ("<td>$3-6</td><td>$15-30</td><td>$20-50+/year</td>", "<td>{media_pertb_89}</td><td>{hdd_pertb}</td><td>{cloud_pertb_year}/year</td>"),
        ("<td>$5-10</td><td>$15-30</td><td>$200-500+</td>", "<td>{tco10y_tape}</td><td>{hdd_pertb}</td><td>{tco10y_cloud}</td>"),
        ("<p>$5-10</p><p>per TB</p>", "<p>{media_pertb_89}</p><p>per TB</p>"),
        ("<p>$15-30</p><p>per TB</p>", "<p>{hdd_pertb}</p><p>per TB</p>"),
        ("<p>$20-50+</p><p>per TB/year</p>", "<p>{cloud_pertb_year}</p><p>per TB/year</p>"),
        ("Tape = ~$75K | Disk = ~$300K | Cloud = ~$2M+", "Tape = ~{tco_tape} | Disk = ~{tco_disk} | Cloud = ~{tco_cloud}+"),
        ("~$75K", "~{tco_tape}"), ("~$300K", "~{tco_disk}"), ("~$2M+", "~{tco_cloud}+"),
        ("<h4>LTO-8 Drives</h4><p>$3,000-4,500</p>", "<h4>LTO-8 Drives</h4><p>{drive8_rng0}</p>"),
        ("<h4>LTO-9 Drives</h4><p>$4,500-6,500</p>", "<h4>LTO-9 Drives</h4><p>{drive9_rng0}</p>"),
        ("$1.12 billion in 2024", "{usd_word}1.12 billion in 2024"),
        ("$1.85 billion by 2033", "{usd_word}1.85 billion by 2033"),
        ("(50-110°F, 20-80% humidity)", "({temp_install}, 20-80% humidity)"),
        ("at 60-90°F with 20-80% humidity", "at {temp_store} with 20-80% humidity"),
        ("<h3>Modern Standard (Readily Available)Recommended</h3>", "<h3>Modern Standard (Readily Available), Recommended</h3>"),
        ("<h3>Bleeding Edge (New Release)New</h3>", "<h3>Bleeding Edge (New Release)</h3>"),
        ("Data centers spend approximately 75% of their energy consumption on cooling systems.", "Cooling can account for 30 to 40% of a data center's energy use."),
        ("<p>Tier 1:Disk", "<p>Tier 1: Disk"),
        ("supporting the latest LTO-9 drives", "supporting current LTO-9 and LTO-10 drives"),
        ("<p>80 MB/s • Added WORM and encryption</p>", "<p>80 MB/s • Added WORM</p>"),
        ("Compact 1U rackmount size, most common for libraries", "Compact form factor, most common in desktop units and libraries"),
        ("<p>400 MB/s • 45 TB compressed • Current gen</p>", "<p>400 MB/s • 45 TB compressed • Mainstream generation</p>"),
        ("<h4>LTO-10 (2026)</h4>", "<h4>LTO-10 (2025)</h4>"),
        ("which will double capacities again.", "which raises capacity to 30 TB per cartridge, and 40 TB with the newer cartridge."),
        ("(often exceeding 400 MB/s native)", "(up to 400 MB/s native)"),
        ("with the two vendors explicitly requested for deep-dive analysis:", "with two vendors that deserve a closer look:"),
        (" Criteria 1:", " Criterion 1:"), (" Criteria 2:", " Criterion 2:"), (" Criteria 3:", " Criterion 3:"), (" Criteria 4:", " Criterion 4:"), (" Criteria 5:", " Criterion 5:"), ("<p>Tier 2:Cl", "<p>Tier 2: Cl"), ("<p>Tier 3:", "<p>Tier 3: "),
        ("<td>~$250 - $350+</td>", "<td>~{lto10_rng0} (30 TB)</td>"),
    ]
    # Brand guide: LTO-3 to LTO-5 are estimates (converted); LTO-6 to LTO-9 come from the listings, split by brand.
    for old, lo, hi in (("~$30 - $50", 30, 50), ("~$15 - $20", 15, 20), ("~$35 - $60", 35, 60), ("~$20 - $25", 20, 25), ("~$30 - $45", 30, 45)):
        rw.append((f"<td>{old}</td>", f"<td>~{fxm(lo, 5)} to {fxm(hi, 5)}</td>"))
    rows = []
    for gen, old_major, old_oem in (("LTO-6", "~$40 - $55", "~$30 - $35"), ("LTO-7", "~$60 - $80", "~$50 - $60"),
                                    ("LTO-8", "~$70 - $80", "Rarely worth it, new is ~$70 - $80"),
                                    ("LTO-9", "~$92 - $112", "Rarely worth it, new is ~$92 - $112")):
        major, oem = brand_split(gen)
        rows.append((gen, old_major, old_oem, major, oem))
    return [(o, n.format(**F)) for o, n in rw], rows


def apply_price_rewrites(flow):
    rw, brand_rows = price_rewrites()
    for old, new in rw:
        flow = flow.replace(esc(old).replace("&#x27;", "'"), new).replace(old, new)
    for gen, old_major, old_oem, major, oem in brand_rows:
        # the brand table rows, whose price cells follow the generation and capacity cells
        pat = re.compile(r"(<tr><td>" + re.escape(gen) + r"(?: ⭐)?</td><td>[^<]*</td><td>)[^<]*(</td><td>)[^<]*(</td>)")
        flow = pat.sub(lambda m: f"{m.group(1)}{esc(major)}{m.group(2)}{esc(oem)}{m.group(3)}", flow)
    return flow


DROP_SECTIONS = {"Downloadable Resources"}


# ---------------------------------------------------------------- lists to tables
# Pages with more than five bullet groups read better with the parallel ones as tables.

def _table(headers, rows):
    th = "".join(f"<th>{h}</th>" for h in headers)
    return '<div class="table-wrap"><table><tr>' + th + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table></div>"


def _items(ul_html):
    return [re.sub(r"^\s*(?:<p>)?\s*[•✓]?\s*", "", re.sub(r"</p>\s*$", "", li.strip())).strip() for li in re.findall(r"<li>(.*?)</li>", ul_html, re.S)]


def _split(item):
    label, _, text = item.partition(": ")
    return [f"<strong>{label.strip()}</strong>", text.strip()]


def _ul_after(flow, marker):
    i = flow.index(marker)
    m = re.compile(r"<ul>.*?</ul>", re.S).search(flow, i)
    return m


def _replace_ul(flow, marker, build):
    m = _ul_after(flow, marker)
    return flow[:m.start()] + build(_items(m.group(0))) + flow[m.end():]


def lists_to_tables(path, flow):
    if path == "/best-tape-backup-software":
        flow = _replace_ul(flow, "2.3 Criterion 3", lambda it: _table(["Requirement", "Why it matters"], [_split(x) for x in it]))
        # DPX: the block-level mechanism and the tape features become one feature table
        m1 = _ul_after(flow, "Technical Deep Dive: The Block-Level Advantage")
        m2 = _ul_after(flow, "Enterprise Tape Features:")
        feats = [_split(x) for x in _items(m1.group(0)) + _items(m2.group(0))]
        flow = flow[:m2.start()] + flow[m2.end():]
        flow = flow.replace("<h4>Enterprise Tape Features:</h4>", "", 1)
        flow = flow[:m1.start()] + _table(["Catalogic DPX feature", "How it works"], feats) + flow[m1.end():]
        flow = _replace_ul(flow, "Technical Deep Dive: Byte-Level Replication", lambda it: _table(["i2Backup feature", "How it works"], [_split(x) for x in it]))
        # ICBC: challenges and outcomes pair up row by row
        before = _ul_after(flow, "4.1 The Challenge")
        after = _ul_after(flow, "4.3 The Outcome")
        b_items, a_items = [_split(x) for x in _items(before.group(0))], [_split(x) for x in _items(after.group(0))]
        pair = {"Cost": "Cost Reduction", "Complexity": "Simplified Operations", "Agility": "Efficiency Gains"}
        a_by = {re.sub("<[^>]+>", "", a[0]): a for a in a_items}
        rows = [[b[0], b[1], a_by[pair[re.sub("<[^>]+>", "", b[0])]][0] + "<br>" + a_by[pair[re.sub("<[^>]+>", "", b[0])]][1]] for b in b_items]
        flow = flow[:after.start()] + flow[after.end():]
        flow = flow[:before.start()] + _table(["Problem with NBU", "Detail", "Result after i2Backup"], rows) + flow[before.end():]
    if path == "/why-tape":
        # cost, energy and tier cards
        m = re.search(r"<h3>LTO Tape</h3><p>(.*?)</p><p>(.*?)</p><p>(.*?)</p><h3>Disk Storage</h3><p>(.*?)</p><p>(.*?)</p><p>(.*?)</p><h3>Cloud Storage</h3><p>(.*?)</p><p>(.*?)</p><p>(.*?)</p>", flow)
        g = m.groups()
        flow = flow[:m.start()] + _table(["Storage", "Cost", "Unit", "What drives the cost"], [["LTO Tape", g[0], g[1], g[2]], ["Disk Storage", g[3], g[4], g[5]], ["Cloud Storage", "About " + price_facts()["cloud1"], "per TB for five years in AWS S3 Glacier Deep Archive", "Monthly storage fees, plus retrieval and transfer charges when you read data back"]]) + f"<p>{hdd_note()}</p>" + flow[m.end():]
        flow = _replace_ul(flow, "<h3>Comparison</h3>", lambda it: _table(["Storage", "Typical lifespan"], [_split(x) for x in it]))
        flow = _replace_ul(flow, "The 3-2-1-1-0 Backup Rule", lambda it: _table(["Number", "Rule"], [[re.match(r"<strong>(.*?)</strong>", x).group(1), re.sub(r"^<strong>.*?</strong>\s*", "", x)] for x in it]))
        p = _ul_after(flow, "<h3>Protection Against</h3>")
        s = _ul_after(flow, "<h3>Additional Security</h3>")
        pi, si = _items(p.group(0)), _items(s.group(0))
        flow = flow[:s.start()] + flow[s.end():]
        flow = flow.replace("<h3>Additional Security</h3>", "", 1)
        flow = flow[:p.start()] + _table(["Protection against", "Additional security"], list(map(list, zip(pi, si)))) + flow[p.end():]
        flow = flow.replace("<h3>Protection Against</h3>", "<h3>Protection and security</h3>", 1)
        m = re.search(r"<h3>Tape Storage</h3><p>(.*?)</p><p>(.*?)</p><h3>Disk Arrays</h3><p>(.*?)</p><p>(.*?)</p><h3>Cloud Storage</h3><p>(.*?)</p><p>(.*?)</p>", flow)
        g = m.groups()
        flow = flow[:m.start()] + _table(["Storage", "Power", "Note"], [["Tape Storage", g[0], g[1]], ["Disk Arrays", g[2], g[3]], ["Cloud Storage", g[4], g[5]]]) + flow[m.end():]
        m = re.search(r"<p>1</p><h3>(.*?)</h3><p>(.*?)</p><p>2</p><h3>(.*?)</h3><p>(.*?)</p><p>3</p><h3>(.*?)</h3><p>(.*?)</p>", flow)
        g = m.groups()
        flow = flow[:m.start()] + _table(["Tier", "Storage", "Role"], [["1", g[0], g[1]], ["2", g[2], g[3]], ["3", g[4], g[5]]]) + flow[m.end():]
    return flow

# SEO fixes from the October 2026 Search Console review (pages ranking 9 to 100).
H1_FIX = {
    "/why-tape/lto-vs-hdd": "LTO Tape vs Hard Drive for Backup",
    "/best-tape-backup-software": "Best Tape Backup Software for LTO",
    "/why-tape": "What Is Tape Backup, and Why Use It?",
}
LEAD_FIX = {
    "/why-tape": "Tape storage keeps a copy of your data offline, on media that costs little per terabyte and lasts decades on a shelf. Here is where it beats disk and cloud, and where it does not.",
    "/best-tape-backup-software": "Start with the tables: what each product documents for tape, and what suits a small setup. Longer notes on the main vendors follow.",
    "/resources": "Guides, charts and references for buying and running LTO tape: prices, capacity, drives, software, migration and data recovery.",
}
# (insert after section card n, figure file, alt text, caption)
LEGACY_FIGURES = {
    "/why-tape": [
        (2, ("tape-air-gap.svg", "Ransomware reaches networked disks; a cartridge on a shelf is out of reach",
             "Ransomware can encrypt anything it can reach over the network. A cartridge ejected to a shelf, especially a WORM cartridge, is out of its reach.")),
    ],
    "/comparisons": [
        (0, ("tape-disk-cloud-scorecard.svg", "Tape, disk and cloud rated on cost, restore speed, offline safety, lifespan and energy",
             "More dots are better. Tape leads on cost per terabyte, offline safety, lifespan and energy; disk leads on restore speed; cloud sits in between and charges to read data back.")),
    ],
    "/resources": [
        (0, ("lto-guide-map.svg", "Prices, capacity, drives and software: the path through the LTO guides",
             "A practical order: check <a href=\"/lto-tape-price-trend\">prices</a>, size the archive with the <a href=\"/backup-calculator\">calculator</a>, choose a <a href=\"/why-tape/lto-tape-drive\">drive</a>, then pick <a href=\"/best-tape-backup-software\">software</a> or <a href=\"/resources/ltfs\">LTFS</a>.")),
    ],
}

# AEO: a direct, quotable answer shown first on each guide (checked against the page content and Sep 2026 prices).
ANSWERS = {
    "/why-tape": "Tape is used for archives because it has the lowest cost per terabyte for data you rarely read (about {lto9_pertb0} per TB on LTO-9 in {month}), a cartridge on a shelf is offline and out of reach of ransomware, and it draws no power when idle.",
    "/why-tape/lto-tape-drive": "An LTO tape drive reads and writes Linear Tape-Open cartridges. Each generation roughly doubles capacity (LTO-9 holds 18 TB native, LTO-10 holds 30 TB or 40 TB), and drives up to LTO-9 read and write the previous generation, while LTO-10 drives only use LTO-10 media.",
    "/why-tape/lto-vs-hdd": "For backup, use a hard drive for recent copies and quick file restores, and LTO tape for large copies kept offline for years. Tape costs less per terabyte, but the tape drive costs thousands, so for a single copy hard drives cost less below about {tape_wins_from} TB.",
    "/comparisons": "Cloud backup costs less to start and puts a copy offsite with no hardware. Tape backup costs less at large sizes or once you restore a full archive, and an ejected cartridge is offline. Disk is the fastest to restore from, so it suits recent backups.",
    "/best-tape-backup-software": "The best tape backup software depends on how central tape is: Catalogic DPX is strongest when tape is the main archive target, Veeam and Commvault suit virtualized or large mixed estates that use tape as a secondary copy, and Nakivo is a lower-cost option for small environments.",
    "/resources": "Start with the LTO price tracker for current tape and drive prices, the buying guide for used tapes, the backup software comparison, and the official LTO Program site for specifications.",
    "/resources/cheap-lto-tapes": "Used LTO tapes are safe to buy if you verify them before trusting data to them: buy from sellers who state load counts and offer returns, avoid unknown-history bulk lots, and run a full write and read-back test on every cartridge.",
    "/resources/tape-backup-software/catalogicdpx": "Catalogic DPX is enterprise backup software with strong native tape support: it drives most LTO drives and libraries, handles NDMP, supports disk-to-tape and direct-to-tape jobs, and encrypts tape copies for air-gapped retention.",
    "/lto-tape-brand": "Only Fujifilm and Sony manufacture LTO tape. HPE, IBM, Quantum and Dell cartridges contain tape from one of those two, so any certified cartridge of the right generation works in any brand of LTO drive.",
    "/about": "TapeBackup.org is a reference site about LTO tape backup. It publishes tape and drive prices taken from seller listings, keeps earlier price editions online, and explains how to choose and run tape hardware and software."
}


GUIDE_FAQS = {
    "/why-tape": [
        [
            "What is tape backup?",
            "Tape backup is copying data to magnetic tape cartridges, today almost always LTO, that can be removed from the drive and stored offline or offsite. It is used for long-term retention and as the offline copy in a 3-2-1 backup plan, while disk or cloud keeps recent copies for fast restores."
        ],
        [
            "What is a backup tape?",
            "A backup tape is a removable cartridge of magnetic tape that holds a copy of your data. The common type today is LTO: a current LTO-9 cartridge stores 18 TB before compression. It needs a tape drive to be written or read, and once it is ejected it is offline."
        ],
        [
            "How does tape backup work?",
            "Backup software streams data to an LTO tape drive, records which files went to which cartridge, and the drive reads each block back as it writes. The cartridge is then ejected and stored. To restore, you load the cartridge the catalogue names and copy the data back."
        ],
        [
            "Is tape backup still used in 2026?",
            "Yes. The LTO Program reported 160.3 exabytes of LTO capacity shipped in 2025, and shipped capacity in the first quarter of 2026 was 57% higher than a year earlier. Tape is used for long-term archives, offline copies and compliance retention rather than day-to-day restores."
        ],
        [
            "How much does tape cost per terabyte?",
            "New LTO-9 cartridges cost about {lto9_pertb} per native terabyte in {month}, and LTO-8 about {lto8_pertb}. A drive is a separate one-off cost, from roughly {drive_lo8} for LTO-8 to {drive_hi9} for LTO-9."
        ],
        [
            "How does tape protect against ransomware?",
            "A cartridge that has been removed from the drive is offline, so no network attack can reach it. WORM cartridges add a second layer by physically preventing overwrites, and LTO drives support hardware AES-256 encryption for tapes that leave the building."
        ],
        [
            "How long does LTO tape last?",
            "LTO cartridges are rated for about 30 years of archival life in controlled storage. The practical limit is usually drive availability rather than the media, because each drive generation reads only a few older ones: LTO-9 reads LTO-8, and LTO-10 reads LTO-10 only."
        ]
    ],
    "/why-tape/lto-tape-drive": [
        [
            "Which LTO tapes work in which drive?",
            "From LTO-8 onwards a drive reads and writes its own generation and the one before it. LTO-9 drives use LTO-9 and LTO-8 media; LTO-10 drives are the exception and use LTO-10 media only, so keep an older drive if you still need to read LTO-9 or earlier tapes."
        ],
        [
            "How fast is an LTO tape drive?",
            "LTO-9 writes at up to 400 MB/s native, which is about 1.4 TB per hour. Real throughput depends on whether your source can feed the drive steadily; if it cannot, the drive stops and repositions, which is slower and wears the media."
        ],
        [
            "Do I need a special card for a tape drive?",
            "Yes, almost always. Standalone LTO drives are SAS, so the host needs a SAS HBA and the right cable. Thunderbolt models exist for workstations and cost more."
        ],
        [
            "Should I buy an internal or external drive?",
            "Internal half-height drives are cheaper and fit a server or library. External desktop units include a power supply and enclosure and cost roughly {ext_premium} more for the same mechanism."
        ]
    ],
    "/why-tape/lto-vs-hdd": [
        [
            "Is tape cheaper than hard drives?",
            "Per terabyte, yes. LTO-9 media costs about {lto9_pertb0} per TB against {hdd_pertb} for new enterprise hard drives. An LTO-9 tape drive adds {drive9_rng0}, so for a single copy hard drives cost less until you keep roughly {tape9_wins} TB. A lower-priced LTO-8 drive brings that down to about {tape_wins_from} TB."
        ],
        [
            "Which lasts longer, tape or a hard drive?",
            "Tape. HPE rates LTO cartridges for up to 30 years of archival life in recommended storage conditions. The data sheet for WD Gold enterprise hard drives gives a 5-year warranty and no shelf life."
        ],
        [
            "Is tape slower than disk?",
            "For a single file, yes: a tape has to load and wind to the right spot, which takes tens of seconds to minutes. For large sequential reads, one LTO-9 drive streams up to 400 MB/s, more than the 298 MB/s maximum of the fastest WD Gold hard drive."
        ],
        ("Is a tape drive or hard drive better for backup?", "Use a hard drive for recent backups and frequent file restores. Use tape for a separate offline copy with long retention. Keep the software catalog and encryption keys available so the offline copy can be restored."),
        ("Can an external hard drive provide an air gap too?", "Yes, when it is physically disconnected. A mounted backup disk remains reachable by its host. Eject tape or disconnect the disk after the backup, and check that another usable copy remains available."),
    ],
    "/comparisons": [
        [
            "Is tape backup cheaper than cloud backup?",
            "It depends on size and restores. Over five years, 100 TB costs about {cloud100} in AWS S3 Glacier Deep Archive against {tape100} for one LTO-9 copy with a drive, and one full restore from the cloud adds about {restore100}. At 1 PB the tape copy costs {tape1000} against {cloud1000}."
        ],
        [
            "What is the 3-2-1 backup rule?",
            "Keep three copies of your data on two different kinds of media with one copy offsite. Tape is commonly the offsite or offline copy because a cartridge can be removed and stored elsewhere."
        ],
        [
            "Can I use tape and cloud together?",
            "Yes. Recent backups sit on disk for fast restores, an offline tape copy covers ransomware and long retention, and a cloud copy covers site loss."
        ],
        [
            "What is cloud tape backup?",
            "A virtual tape library that stores its tapes in cloud storage. Backup software writes to it as if it were a tape library, and ejected tapes move to an archive tier. AWS Tape Gateway is one example."
        ],
        [
            "Is cloud tape backup air-gapped?",
            "Not physically. An archived virtual tape stays reachable through the cloud account and its APIs. WORM tapes and retention locks protect it from deletion, but only an ejected cartridge on a shelf is truly offline."
        ],
        [
            "How long does it take to restore from cloud tape?",
            "With AWS Tape Gateway, a tape still in the virtual library is available at once. An archived tape typically takes 3 to 5 hours to come back from S3 Glacier or 12 hours from S3 Glacier Deep Archive, before the download starts."
        ]
    ],
    "/resources/cheap-lto-tapes": [
        [
            "Is it safe to buy used LTO tapes?",
            "It can be, if you test them. Buy from sellers who state the load count and accept returns, avoid unknown-history bulk lots, and write and read back a full cartridge before trusting any data to it."
        ],
        [
            "How many times can an LTO tape be used?",
            "LTO cartridges are specified for hundreds of full file passes, but a used tape's remaining life is unknown unless the seller shares the load count. Drives log this in the cartridge memory, which your backup software can read."
        ],
        [
            "Are cheap LTO tapes fake?",
            "Counterfeit and relabelled cartridges do appear in marketplace listings, often as an older generation relabelled as a newer one. A drive will reject or misreport these, which is another reason to test before use."
        ]
    ],
    "/lto-tape-brand": [
        [
            "Does the brand of LTO tape matter?",
            "Not much. Only Fujifilm and Sony make LTO tape, so an HPE, IBM, Quantum or Dell cartridge contains tape from one of them. Any certified cartridge of the right generation works in any brand of LTO drive."
        ],
        [
            "Why do some brands cost more?",
            "Price differences come from packaging, barcode labelling, warranty terms and the reseller channel rather than the tape itself. Pre-labelled library packs and WORM versions carry a premium."
        ],
        [
            "Do tape libraries require matching media?",
            "No. Libraries need the right generation and, for automation, barcode labels in the format the library expects. The brand on the shell is not a requirement."
        ]
    ],
    "/best-tape-backup-software": [
        [
            "What is the best tape backup software for a small business or homelab?",
            "For one drive on Linux, Bareos, Bacula Community and Proxmox Backup Server are open source and support LTO drives and libraries. On Windows, Uranium Backup Pro and Iperius Backup are low-cost perpetual licences, and Veeam Community Edition is free for up to 10 workloads but only runs File to Tape jobs. On a Mac, LTFS tools such as Hedge Canister or YoYotta suit file archives."
        ],
        [
            "What software do I need for an LTO tape drive?",
            "Any backup product with native tape support, or LTFS if you want to use the tape like a filesystem. LTFS is free and good for media archives; backup software adds catalogues, scheduling, verification and retention."
        ],
        [
            "Is LTFS enough on its own?",
            "For a small media archive, often yes. It breaks down when you need a searchable catalogue across many cartridges, automated rotation, verification records or multi-copy retention policies."
        ],
        [
            "Which backup software is cheapest for tape?",
            "Catalogic DPX is usually the lowest total cost when tape is the main target, and Nakivo is the cheaper option for small environments. Veeam and Commvault cost more but cover large virtual estates more thoroughly."
        ],
        ("What should tape library backup software support?", "Check the library and its drives against the vendor's current compatibility list. Confirm media changer control and offsite media tracking. Before purchase, run a backup and restore with your intended software release."),
    ],
    "/backup-calculator": [
        [
            "How many LTO tapes do I need?",
            "Divide your data by the native capacity of the generation and multiply by the number of copies, ignoring compression: 100 TB with two copies is about 12 LTO-9 cartridges. Compression only helps with compressible data and should not be counted on for planning."
        ],
        [
            "When is tape cheaper than disk or cloud?",
            "For one copy, hard drives cost less below about {tape_wins_from} TB, because the tape drive costs thousands. A second tape copy needs no second drive, so with two copies the break-even falls to about half the data. Below that, tape is worth it mainly for the offline copy."
        ],
        [
            "Does compression change the number of tapes?",
            "Only for compressible data. Vendors quote 2.5:1, but video and images are already compressed and encrypted files cannot be compressed, so they store close to native capacity."
        ]
    ],
    "/backup-software-finder": [
        [
            "What is the best software for backing up to LTO tape?",
            "It depends on your estate. Veeam is the usual choice for mostly virtual environments that keep tape as a second copy, Commvault suits large mixed physical, virtual and cloud estates, and Nakivo is a lower-cost option for smaller environments. The finder above narrows it down in four questions."
        ],
        [
            "Do I need backup software to write to LTO tape?",
            "Not for a simple archive. LTFS lets you copy files to an LTO-5 or newer cartridge like a drive, using free tools from the drive vendors. Backup software adds what LTFS lacks: scheduling, a searchable catalogue across many cartridges, verification, retention rules and library control."
        ],
        [
            "Does Veeam back up to tape?",
            "Yes. Veeam Backup & Replication can write backups to tape libraries and standalone tape drives, usually as a second or long-term copy of backups that live on disk. Check that your drive or library and its generation are on the vendor's supported list before you buy."
        ],
        [
            "Can I back up Microsoft 365 to tape?",
            "Not directly. Back up the SaaS data with a tool such as Veeam for Microsoft 365, then copy its repository to tape if you need an offline or long-retention copy."
        ],
        [
            "What should I check before choosing tape backup software?",
            "Check that it supports your LTO generation and your drive or library interface (SAS or Fibre Channel), whether it can write LTFS, how it handles encryption, WORM and offsite media tracking, and how fast and how reliably it can restore from a catalogue. Test a full restore before you commit."
        ],
        [
            "Is there free tape backup software?",
            "Yes. Bacula Community, Bareos and Amanda are open-source backup systems that support tape drives and libraries, and tar with LTFS works for simple jobs. They cost no licence fee, but you build and maintain the catalogue, scheduling and monitoring yourself."
        ]
    ]
}


def clean_inline(node):
    """Return sanitized inline HTML for a node."""
    if isinstance(node, NavigableString):
        return esc(str(node)).replace("&#x27;", "'").replace("&quot;", '"')
    if not isinstance(node, Tag) or node.name in DROP:
        return ""
    if node.name == "button":
        return "".join(clean_inline(c) for c in node.children)
    inner = "".join(clean_inline(c) for c in node.children)
    name = {"b": "strong", "i": "em"}.get(node.name, node.name)
    if name == "br":
        return "<br>"
    if name == "a":
        href = node.get("href", "")
        if not href or href == "#":
            return inner
        ext = ' rel="noopener" target="_blank"' if href.startswith("http") else ""
        return f'<a href="{esc(href)}"{ext}>{inner}</a>'
    if name in ("strong", "em", "code", "sup", "sub"):
        return f"<{name}>{inner}</{name}>" if inner.strip() else inner
    return inner


def clean_block(node):
    name = node.name
    if name in ("h5", "h6"):
        name = "h4"
    if name in ("ul", "ol"):
        items = "".join(f"<li>{render_flow(li)}</li>" for li in node.find_all("li", recursive=False))
        return f"<{name}>{items}</{name}>" if items else ""
    if name == "table":
        rows = []
        for tr in node.find_all("tr"):
            cells = "".join(f"<{c.name}>{''.join(clean_inline(x) for x in c.children).strip()}</{c.name}>" for c in tr.find_all(["th", "td"], recursive=False))
            rows.append(f"<tr>{cells}</tr>")
        return f'<div class="table-wrap"><table>{"".join(rows)}</table></div>'
    if name == "hr":
        return ""
    inner = "".join(clean_inline(c) for c in node.children).strip()
    if not inner:
        return ""
    return f"<{name}>{inner}</{name}>"


def render_flow(container):
    """Flatten arbitrary nested markup into clean block HTML."""
    out, inline_buf = [], []

    def flush():
        text = "".join(inline_buf).strip()
        inline_buf.clear()
        if text and re.sub(r"<[^>]+>", "", text).strip():
            out.append(f"<p>{text}</p>")

    for child in container.children:
        if isinstance(child, NavigableString):
            if str(child).strip():
                inline_buf.append(clean_inline(child))
            continue
        if not isinstance(child, Tag) or child.name in DROP:
            continue
        if child.get("aria-label", "").lower() == "breadcrumb":
            continue
        if child.name in KEEP_BLOCK or child.name in ("h5", "h6"):
            if child.name == "p" and child.find(["div", "ul", "table", "h2", "h3"]):
                flush()
                out.append(render_flow(child))
                continue
            flush()
            out.append(clean_block(child))
        elif child.name in INLINE or child.name == "button":
            if child.find(["div", "p", "h2", "h3", "ul", "table"]):
                flush()
                out.append(render_flow(child))
            else:
                inline_buf.append(clean_inline(child))
        else:
            flush()
            out.append(render_flow(child))
    flush()
    return "".join(x for x in out if x)


def split_sections(flow_html):
    """Group the flat flow into section cards at each h2."""
    parts = re.split(r"(?=<h2>)", flow_html)
    sections = []
    for part in parts:
        if not part.strip():
            continue
        m = re.match(r"<h2>(.*?)</h2>", part)
        heading = re.sub(r"<[^>]+>", "", m.group(1)) if m else ""
        if heading in DROP_SECTIONS or heading.startswith("Continue with official"):
            continue
        sections.append(f'<section class="section-card legacy-content">{part}</section>')
    return "".join(sections)


def backup_comparison_sections():
    """/why-tape/lto-vs-hdd: one 100 TB copy on each, the break-even, speed and failures, and which to use.
    HPE, WD, Fujifilm and Backblaze pages opened 24 December 2026."""
    native_tb = float(BP.SPECS["LTO-9"]["native"].split()[0])
    payload_tb, disk_tb = 100, 20
    F = price_facts()
    media, drive = BP.MKT.generations["LTO-9"]["cartridge"], BP.MKT.generations["LTO-9"]["driveInternal"]
    link = lambda url, text: f'<a href="{url}" rel="noopener" target="_blank">{text}</a>'

    def plan(tb):
        tapes, disks = int(-(-tb // native_tb)), tb // disk_tb + 1  # one extra disk leaves room for formatting
        tape = {k: tapes * media[k] + drive[k] for k in ("low", "high")}
        disk = {k: F[f"hdd_pertb_{k}"] * disks * disk_tb for k in ("low", "high")}
        return tapes, disks, tape, disk
    tapes, disks, tape_total, disk_total = plan(payload_tb)
    total = {k: tapes * media[k] for k in ("low", "high")}
    rows = [
        ["Media required", f"{tapes} cartridges at {BP.SPECS['LTO-9']['native']} native each", f"{disks} drives at {disk_tb} TB each, allowing room for formatting"],
        ["Media cost", f"{BP.rng(total, True)}", f"{BP.rng(disk_total, False)}, at {F['hdd_pertb']} per TB"],
        ["Hardware to add", f"LTO-9 internal drive: {BP.rng(drive, False)}", "Enclosure or server as required"],
        ["Total to start", f"{BP.rng(tape_total, False)}", f"{BP.rng(disk_total, False)} plus the enclosure"],
        ["Lifespan", "Up to 30 years on a shelf in recommended conditions", "5-year warranty. No shelf life is given"],
        ["Power while idle", "None on a shelf. A powered drive or library still uses some", "About 5.6 W for each spinning 24 TB drive, none when disconnected"],
        ["Restoring one file", "Load the cartridge, then wind to the file", "Immediate, with direct access"],
        ["Offline copy / air gap", "Eject the cartridge and store it away from the system", "Physically disconnect the drive. An online array is still reachable"],
    ]
    even = [[f"<strong>{tb} TB</strong>", BP.rng(plan(tb)[2], False), BP.rng(plan(tb)[3], False)] for tb in (50, 100, 200, 400)]
    vat = "" if BP.MKT.is_us else " Tape prices include VAT and disk prices do not."
    return sec("Same backup size", "Tape vs HDD: cost of one 100 TB copy", f"""
<p>Both columns hold the same 100 TB of uncompressed data once, with no RAID and no second copy.</p>
{table(["Backup requirement", "LTO-9 tape", "Hard drives"], rows, "LTO tape vs hard drive for a 100 TB backup")}
<p>Tape prices are from the <a href="/lto-tape-price-trend">LTO price tracker</a>, checked on {BP.date_text()}. {hdd_note()}{vat} Lifespan and power figures are from {link(HPE_LTO9, "HPE")} and the {link(WD_GOLD, "WD Gold data sheet")}. Add backup software to both.</p>""") + sec("Break-even", "When tape costs less than hard drives", f"""
{table(["Data kept, one copy", "LTO-9 cartridges and one drive", "Hard drives only"], even, "Cost of tape and hard drives by data size")}
<p>The tape drive is most of the tape cost, and you buy it once. With an LTO-9 drive, tape starts to cost less than bare hard drives at about {F['tape9_wins']} TB for one copy. New internal LTO-8 drives list from {F['drive_lo8']}, which brings the lowest break-even down to about {F['tape_wins_from']} TB.</p>
<p>A second copy needs more cartridges but no second drive, so with two copies the break-even falls to about half the data.</p>""") + sec("Speed and reliability", "Tape drive vs hard drive: speed, failures and read errors", f"""
<ul>
<li><strong>Speed.</strong> An LTO-9 drive streams up to {BP.SPECS['LTO-9']['speed']} MB/s of uncompressed data ({link(FUJIFILM_LTO9, "Fujifilm")}). The fastest WD Gold hard drive sustains up to 298 MB/s. Tape suits long sequential jobs, and disk suits many small files.</li>
<li><strong>Drive failures.</strong> Backblaze measured a 1.30% annualized failure rate across 369,682 hard drives in the {link(BACKBLAZE_Q3, "third quarter of 2026")}. When a tape drive fails, the cartridges can be read in another compatible drive. When a hard drive fails, its data goes with it unless there is another copy.</li>
<li><strong>Read errors.</strong> HPE quotes one uncorrectable bit in 10<sup>20</sup> for LTO-9 against one in 10<sup>15</sup> for SATA hard drives. HPE sells LTO media, so treat it as a vendor figure.</li>
<li><strong>Compatibility.</strong> An LTO-9 drive reads LTO-8 and LTO-9 cartridges only, so an archive has to move to newer tape before the old drives run out. See <a href="/resources/lto-tape-migration">LTO tape migration</a>.</li>
</ul>""") + sec("Backup choice", "Which to use for backup", table(["Use tape when", "Use hard drives when"], [
        ["You keep a large amount of data for years and rarely read it", "You restore single files often"],
        ["You need an offline copy that ransomware cannot reach", "The data changes every day"],
        ["You keep two or more copies of the same archive", "You keep one small backup and the tape drive would be most of the cost"],
    ], "When to use tape or hard drives for backup") + """
<p><strong>Many setups need both: recent backups on disk for quick restores, and the offline, long-retention copy on tape.</strong> For the tape copy, budget for an <a href="/why-tape/lto-tape-drive">LTO tape drive</a> and <a href="/best-tape-backup-software">tape backup software</a>. An <a href="/lto-tape-library">LTO tape library</a> is worth considering when changing cartridges by hand takes too long. Test a restore from the offline copy before relying on it.</p>
<p>For what counts as an offline copy, read <a href="https://backupcentral.com/what-air-gap-backup-really-means-and-why-most-arent/" rel="noopener" target="_blank">what air gap backup really means</a> by W. Curtis Preston at Backup Central. He separates a tape taken out of the drive from copies that are only protected by access rules.</p>""")


def tape_backup_sections():
    """/why-tape: what tape backup is, how it works and what a system needs (for 'tape backup' searches)."""
    steps = [
        ["1. Back up", "Backup software reads the data from servers, NAS or virtual machines and streams it to the tape drive. Many setups write to disk first and copy to tape afterwards."],
        ["2. Catalogue", "The software records which files are on which cartridge, so a restore knows which tape to load. LTFS tapes carry their own file index instead."],
        ["3. Verify", "LTO drives read each block back as they write it. A scheduled test restore checks the whole chain, including the catalogue and encryption keys."],
        ["4. Eject and store", "Cartridges come out of the drive or library and go on a shelf or offsite. An ejected cartridge is offline, so ransomware on the network cannot reach it."],
        ["5. Rotate and restore", "Tapes are reused on a schedule or kept for retention. To restore, load the cartridge the catalogue names and copy the data back."],
    ]
    parts = [
        ["LTO tape drive", "Reads and writes one or two cartridge generations. Internal, external desktop or inside a library.", '<a href="/why-tape/lto-tape-drive">Drive buying guide</a>'],
        ["SAS host adapter", "Most standalone drives connect over SAS, so the server needs a SAS HBA. Thunderbolt and USB desktop drives are the exception.", '<a href="/why-tape/lto-tape-drive">Interfaces</a>'],
        ["Tape cartridges", "Enough data cartridges for every copy you keep, plus spares. A cleaning cartridge for the drive.", '<a href="/lto-tape-price-trend">LTO prices</a>'],
        ["Backup software or LTFS", "Software that supports your drive model, or LTFS to mount a tape like a disk.", '<a href="/best-tape-backup-software">Tape backup software</a>'],
        ["Library or autoloader (optional)", "Changes cartridges automatically when one tape is not enough for a backup.", '<a href="/lto-tape-library">Tape libraries</a>'],
    ]
    g9 = CURRENT["generations"]["LTO-9"]
    tape, drive_in, drive_ex = g9["cartridge"], g9.get("driveInternal") or {}, g9.get("driveExternal") or {}

    def media(n):
        return f"{BP.money0(n * tape['low'])} to {BP.money0(n * tape['high'])}"
    sizes = []
    for tb, kit in ((15, "One external drive on one server" + (f" ({BP.rng(drive_ex)})" if drive_ex.get("low") else "")),
                    (100, "One drive and someone to change tapes" + (f" (internal drive {BP.rng(drive_in)})" if drive_in.get("low") else "") + ", or an autoloader"),
                    (500, "A tape library with two or more drives")):
        n = -(-tb // 18)
        sizes.append([f"{tb} TB", kit, f"{n} per copy, {2 * n} for two copies", media(2 * n)])
    return sec("Tape backup", "What tape backup is", """
<p>Tape backup means copying data to magnetic tape cartridges that can be removed and stored offline. Today that almost always means LTO (Linear Tape-Open) cartridges written by an LTO tape drive. A tape backup system is the drive, the cartridges and the software that runs the jobs. Disk or cloud usually holds the recent copies for fast restores, and tape holds the copy you keep offline and for years.</p>""") + sec("How it works", "How tape backup works, step by step", _table(["Step", "What happens"], steps) + """
<p>A full walk-through with commands for Linux, Windows, TrueNAS and Proxmox Backup Server is in <a href="/resources/how-to-back-up-to-tape">how to back up a server to LTO tape</a>.</p>""") + sec("Equipment", "What a tape backup system needs", _table(["Part", "What it does", "Guide"], parts) + f"""
<h3>Tape backup systems by size</h3>
<p>What the hardware looks like at three data sizes, with LTO-9 at 18 TB native per tape and {BP.CURRENT_LABEL} prices. Backup software, a SAS adapter, spare tapes and library prices are extra.</p>""" + _table(["Data in one full backup", "Hardware", "LTO-9 tapes", "Tape cost, two copies"], sizes) + """
<p>To size the media and cost for your data, use the <a href="/backup-calculator">backup calculator</a>.</p>""")


def about_sections():
    """/about: who the site is for, how prices are checked, corrections and contact. Nothing here that the price pages do not support."""
    us = BP.MKT.is_us
    sellers = "specialist tape resellers in the United States" if us else f"sellers in {BP.MKT.seller_region}"
    since = "August 2026" if us else BP.EU_START_LABEL
    money_note = "Prices are listed prices in US dollars, before tax and shipping." if us else f"Prices are in {BP.currency_phrase()}."
    return sec("Readers", "Who the site is for", """
<p>TapeBackup.org is for people who buy or run LTO tape: backup and storage teams, media archives, small businesses and home labs. The guides cover drives, libraries, cartridges, backup software, storage and migration.</p>
<p>New to the format? Start with <a href="/lto-tape">what LTO tape is and how it works</a>. The <a href="/lto-tape-capacity">LTO capacity chart</a> lists every generation and the current roadmap.</p>""") + sec("Method", "How prices are collected", f"""
<ul>
<li>We load product pages at {sellers} and record the listed price, the part number and the stock note.</li>
<li>The price pages cover new tapes and drives from LTO-6 to LTO-10. Price ranges are for single cartridges, and packs are shown separately.</li>
<li>We leave out listings the seller marks as inaccurate and prices that look like listing errors.</li>
<li>{money_note}</li>
</ul>
<p>Since {since} a new edition has come out every month or two. Every price page shows the date it was checked, and the current edition was checked on {BP.date_text()}. Current prices are on the <a href="/lto-tape-price-trend">LTO price tracker</a> and earlier editions are in the <a href="/lto-tape-price-trend/history">LTO price history</a>.</p>""") + sec("Corrections", "How corrections work", """
<p>If a price, a specification or a statement on this site is wrong, tell us through the <a href="/contact">contact form</a>. Send the address of the page and, if you have one, a link to a source. If the report is right, we correct the page. We reply by email.</p>
<p>A price that changed after the check date is updated in the next edition. Archived editions are not updated, so the history shows what we published at the time.</p>""") + sec("Contact", "How to contact us", """
<p>Use the <a href="/contact">contact form</a> for corrections, questions about LTO drives and media, or a request for the LTO pricebook. For a volume quote, include the LTO generation and the number of cartridges.</p>""")


HPE_LTO9 = "https://buy.hpe.com/us/en/storage/storage-media/tape-media/hpe-lto-9-ultrium-45tb-rw-data-cartridge/p/q2079a"
WD_GOLD = "https://documents.westerndigital.com/content/dam/doc-library/en_us/assets/public/western-digital/product/internal-drives/wd-gold/product-brief-wd-gold-hdd.pdf"
FUJIFILM_LTO9 = "https://asset.fujifilm.com/www/us/files/2024-01/ce72cf783970aa0d05d4463e4febcb62/FB_LTO9_SellSheet_V1.pdf"
BACKBLAZE_Q3 = "https://www.backblaze.com/blog/backblaze-drive-stats-for-q3-2026/"
AWS_RETRIEVAL = "https://docs.aws.amazon.com/AmazonS3/latest/userguide/restoring-objects-retrieval-options.html"


def comparison_sections():
    """/comparisons: tape, cloud and disk side by side, then priced for the same archive. HPE, WD and AWS pages opened 24 December 2026."""
    F = price_facts()
    l9, us = BP.MKT.generations["LTO-9"], BP.MKT.is_us
    region = "US East" if us else "Frankfurt"
    hours = round(100e12 / (BP.SPECS["LTO-9"]["speed"] * 1e6) / 3600, -1)
    rows = [
        ["Storage cost", f"{BP.per_tb(l9['cartridge'])} per TB, once", f"About {F['cloud1']} per TB for five years", f"About {F['hdd_pertb']} per TB, once"],
        ["Hardware to buy first", f"An LTO-9 drive: {BP.rng(l9['driveInternal'], False)}", "None", "A NAS or server to hold the drives"],
        ["Reading 100 TB back", f"No fee. About {hours:.0f} hours on one LTO-9 drive at full native speed", f"About {F['restore100']}. Bulk retrieval takes up to 48 hours before the download starts", "No fee, and the copy can start at once"],
        ["Restoring one file", "Minutes: load the cartridge and wind to the file", "Within 12 hours at the standard rate", "Immediate"],
        ["Offline copy", "Yes, once the cartridge is ejected", "No. It stays reachable through the account", "Only when the drives are unplugged"],
        ["Lifespan", "Up to 30 years on a shelf in recommended conditions", "As long as you pay", "5-year warranty on current enterprise drives"],
        ["Minimum term", "None", "180 days", "None"],
        ["Power when idle", "None on a shelf", "Included in the price", "About 5.6 W for each spinning 24 TB drive"],
    ]
    cost = []
    for tb, label in ((100, "100 TB"), (500, "500 TB"), (1000, "1 PB")):
        raw = (tb // 20 + 1) * 20  # whole 20 TB drives, with room for formatting
        disk = [BP.money0(raw * F[f"hdd_pertb_{k}"]) for k in ("low", "high")]
        cost.append([f"<strong>{label}</strong>", f"{F[f'tape{tb}']}<br><span class='updated-note'>{F[f'tape{tb}_kit']}</span>", F[f"cloud{tb}"],
                     BP.money0(F[f"cloud{tb}_v"] + F[f"restore{tb}_v"]), f"{disk[0]} to {disk[1]}"])
    with_restore = F["cloud100_v"] + F["restore100_v"]
    small = "which is more than the tape copy and its drive" if with_restore > F["tape100_hi"] else "which is inside the price range of the tape copy and its drive"
    mid = "At 500 TB tape costs less over five years even without a restore." if F["cloud500_v"] > F["tape500_hi"] else "At 500 TB the two cost about the same over five years without a restore."
    vat = "" if us else " Tape prices include VAT. Cloud and disk prices do not."
    link = lambda url, text: f'<a href="{url}" rel="noopener" target="_blank">{text}</a>'
    return sec("Comparison", "Cost, restore time and protection side by side", table(["", "LTO tape", "Cloud archive", "Disk"], rows, "Tape backup vs cloud backup vs disk") + f"""
<p>Tape prices come from the <a href="/lto-tape-price-trend">LTO price tracker</a>, checked on {BP.date_text()}. Cloud is {link("https://aws.amazon.com/s3/pricing/", "AWS S3 Glacier Deep Archive")} at list price in {region}, and restores add internet transfer. {hdd_note()}</p>
<p>Tape shelf life is from {link(HPE_LTO9, "HPE")}. Disk warranty and idle power are from the {link(WD_GOLD, "WD Gold data sheet")}. Retrieval times are from {link(AWS_RETRIEVAL, "AWS")}.</p>""") + sec("Cost", "What 100 TB to 1 PB costs on tape, cloud and disk", table(
        ["Archive", "LTO-9 tape, one copy with drives", "Cloud storage", "Cloud storage plus one full restore", "Disk drives only"], cost, "Five-year cost of tape, cloud and disk backup") + f"""
<p>At 100 TB, cloud archive costs less if you never need all of it back. One full restore takes it to {BP.money0(with_restore)}, {small}. {mid} At 1 PB tape costs {F['tape1000']} against {F['cloud1000']}.</p>
<p>The disk column is bare 20 TB drives with room for formatting, and no NAS, server, RAID or spares. After the first drive purchase, each extra terabyte adds {BP.per_tb(l9['cartridge'])} on tape and {F['hdd_pertb']} on disk.</p>
<p>Staff, software, request charges and electricity are left out.{vat} The <a href="/comparisons/tape-vs-cloud-5-year-cost">tape vs cloud 5-year cost</a> page has two-copy figures, break-even years and other cloud providers.</p>""") + sec("Which to use", "When to use tape, cloud or disk", table(["Backup", "Good fit", "Poor fit"], [
        ["LTO tape", "Large copies kept for years, an offline copy against ransomware, archives you may have to read back in full", "Small data sets, and files people open every day"],
        ["Cloud", "An offsite copy with no hardware, and sites with nobody to handle cartridges", "Large archives you expect to restore in full, and sites with a slow internet link"],
        ["Disk", "Backups from the last 30 to 90 days, and quick restores of single files", "The only copy, because a connected disk is exposed to the same attack as the server"],
    ], "When to use tape, cloud or disk for backup") + """
<p>They work together. Keep recent backups on disk, send one copy offsite to the cloud or on tape, and keep at least one copy offline.</p>""")


def cloud_tape_sections():
    """/comparisons: what "cloud tape backup" means (AWS Tape Gateway as the documented example) and how it differs from LTO.
    Gateway facts: AWS Tape Gateway docs and Storage Gateway FAQ, checked 19 December 2026. Deep Archive storage rate:
    data/cloud-prices-<month>.json (US East), which AWS says applies to tapes in the Deep Archive pool."""
    from datetime import date
    from markets import PRICE_MONTH
    cp = BP.load(f"cloud-prices-{PRICE_MONTH}.json")
    gda = cp["providers"]["aws_glacier_deep_archive"]
    d = date.fromisoformat(cp["asOf"])
    asof_text = f"{d.day} {d.strftime('%B %Y')}"
    per_tb_month = f"${gda['storagePerGBMonth'] * 1000:.2f}"
    gw = "https://docs.aws.amazon.com/storagegateway/latest/tgw/WhatIsStorageGateway.html"
    faq = "https://aws.amazon.com/storagegateway/faqs/"
    rows = [
        ["Where the copy lives", "In AWS: S3 while the tape is in the virtual library, then S3 Glacier Flexible Retrieval or S3 Glacier Deep Archive after it is ejected", "On cartridges in your library, on a shelf or in an offsite vault"],
        ["Offline?", "No. It sits behind account access and APIs; WORM tapes and Tape Retention Lock guard against deletion", "Yes, once the cartridge is ejected and stored"],
        ["Restore time", "Instant while in the virtual library; typically 3 to 5 hours from S3 Glacier, 12 hours from Deep Archive, then the download", "Minutes in a library; longer if the cartridge has to come back from another site"],
        ["Storage cost", f"Deep Archive storage rate: {per_tb_month} per TB a month in AWS US East ({asof_text})", f'One-off cartridge cost: see the <a href="/lto-tape-price-trend">LTO price tracker</a>'],
        ["Minimum period", "Early deletion fee if a tape is deleted within 3 months in S3 Glacier or 6 months in Deep Archive", "None"],
        ["Transfer charges", "$0.01 per GB written to AWS, at most $125 a month per gateway; data downloaded to the gateway is billed as internet transfer", "None for reading your own cartridges"],
        ["Encryption", "SSL in transit; server-side encryption at rest with S3-managed or AWS KMS keys", "AES-256 in LTO-4 and later drives, with keys you manage"],
        ["Who handles media", "AWS", "You: drives, cartridges, rotation, restore tests and migration"],
    ]
    return sec("Cloud tape backup", "Cloud tape backup: virtual tapes in cloud storage", f"""
<p>Cloud tape backup usually means a virtual tape library (VTL) in front of cloud storage: your backup software keeps writing to what it sees as a tape library, and the tapes are stored in the cloud. <a href="{gw}">AWS Tape Gateway</a> is the documented example. It runs on premises as a virtual machine (VMware ESXi, KVM, Hyper-V or Nutanix AHV) or a hardware appliance, or in AWS on EC2, and presents an iSCSI tape library to the backup application.</p>
<ul>
<li>Virtual tapes are 100 GiB to 15 TiB, and you pay for the data on them, not their size.</li>
<li>One gateway holds up to 1,500 virtual tapes and 1 PB in its library. Ejected tapes are archived to S3 Glacier Flexible Retrieval or S3 Glacier Deep Archive, with no limit on archived tapes.</li>
<li>An archived tape comes back to the library typically in 3 to 5 hours from S3 Glacier or 12 hours from Deep Archive.</li>
<li>Writing to AWS costs $0.01 per GB, capped at $125 a month per gateway, according to the <a href="{faq}">Storage Gateway FAQ</a>.</li>
<li>AWS lists tested setups for backup software including Veeam Backup &amp; Replication, Commvault, Veritas Backup Exec, Bacula, Arcserve Backup, Dell EMC NetWorker, IBM Spectrum Protect and Quest NetVault Backup.</li>
</ul>""") + sec("Cloud tape vs LTO", "Cloud tape vs physical LTO tape", table(["", "Cloud tape (AWS Tape Gateway)", "Physical LTO tape"], rows, "Cloud tape backup vs physical LTO tape") + """
<p>An archived virtual tape is still online in the sense that matters for ransomware: anyone with the right account access can reach it. A shelved cartridge is not. Which costs less over time depends on how much you keep and how often you restore; the <a href="/comparisons/tape-vs-cloud-5-year-cost">tape vs cloud 5-year cost</a> works it out from 50 TB to 1 PB.</p>""")


def tape_software_sections():
    nd = "Not documented"
    rows = [
        ["Catalogic DPX", "Yes", "Yes", nd, "LTO-3 to LTO-10", "https://docs.catalogicsoftware.com/dpx/installation-and-configuration/tape-libraries/"],
        ["Information2 (Info2soft) i2Backup", "Yes", "Yes", nd, nd, "https://www.info2soft.com/blogs/windows-server-backup-to-tape.html"],
        ["Veritas NetBackup", "Yes", "Yes", nd, nd, "https://www.veritas.com/support/en_US/doc/150157642-171921002-0/v41399626-171921002"],
        ["Commvault", "Yes", "Yes", nd, nd, "https://documentation.commvault.com/11.40/software/media_recovery_tape_media.html"],
        ["Veeam Backup &amp; Replication", "Yes", "Yes", nd, "LTO-3 to LTO-10, Veeam 13", "https://helpcenter.veeam.com/docs/vbr/userguide/system_requirements_tape.html?ver=13"],
        ["Arcserve UDP", nd, "Via Arcserve Backup", nd, nd, "https://documentation.arcserve.com/Arcserve-UDP/Available/V6/ENU/Bookshelf_Files/HTML/Solutions%20Guide/udp_add_arch_2_tape_task.htm"],
        ["Dell NetWorker / Avamar", "NetWorker: Yes; Avamar: Not documented", "NetWorker: Yes; Avamar: Not documented", nd, nd, "https://www.dell.com/support/manuals/en-us/networker/nw_p_nwadmin_19.9/overview-of-tape-device-storage?guid=guid-45ea2d3f-3956-4890-aa44-db554f1db3da&lang=en-us"],
        ["Cohesity", nd, "Via QStar Archive Manager", nd, nd, "https://www.cohesity.com/blogs/archiving-data-tape/"],
        ["Rubrik", nd, "Via QStar Archive Manager", nd, nd, "https://www.rubrik.com/blog/products-solutions/18/1/rubrik-qstar-tape-integration"],
        ["OpenText Data Protector", "Yes", "Yes", nd, nd, "https://www.opentext.com/en/media/product-overview/opentext-data-protector-license-and-upgrade-overview-po-en.pdf"],
        ["NAKIVO Backup &amp; Replication", "Yes", "Yes", nd, "LTO-3 to LTO-8 in overview; confirm newer devices", "https://helpcenter.nakivo.com/User-Guide/Content/Overview/Backup-to-Tape.htm"],
    ]
    matrix = [[f'<a href="{esc(r[-1])}">{r[0]}</a>'] + r[1:3] + r[4:-1] for r in rows]
    return sec("Compatibility", "Tape support at a glance", """
<p>Each product name links to the vendor source used for its row. Not documented means that source does not establish the capability. It does not mean the vendor rules it out. Confirm your exact drive and software release before purchase.</p>""" + table(["Software / vendor source", "Standalone drives", "Tape libraries / autoloaders", "Documented LTO generations"], matrix, "Tape backup software support matrix")) + sec("Small setups", "Tape backup software for a small business or homelab", """
<p>With one LTO drive and a few servers, enterprise suites are often more than you need. These options were checked on the vendors' own pages on 5 December 2026:</p>""" + table(["Software", "Runs on", "Tape support", "Price"], [
        ['<a href="https://docs.bareos.org/TasksAndConcepts/AutochangerSupport.html">Bareos</a>', "Linux storage daemon; Linux and Windows clients", "Drives and autochangers, including multi-drive libraries", "Open source (AGPLv3)"],
        ['<a href="https://www.bacula.org/free-tape-backup-software/">Bacula Community</a>', "Linux and Unix storage daemon; Windows clients", "Most tape drives and listed autochangers; no LTFS", "Open source (AGPLv3)"],
        ['<a href="https://pbs.proxmox.com/docs/tape-backup.html">Proxmox Backup Server</a>', "Linux (Proxmox Backup Server)", "LTO-5 and newer drives and libraries, built in", "Open source"],
        ['<a href="https://helpcenter.veeam.com/docs/vdp/features/native-tape-support.html">Veeam Community Edition</a>', "Windows", "File to Tape jobs only", "Free, up to 10 workloads"],
        ['<a href="https://www.uranium-backup.com/tape-backup/">Uranium Backup Pro</a>', "Windows", "Single drives, with an LTFS mode; no libraries or autoloaders", "From 150 EUR, perpetual"],
        ['<a href="https://www.iperiusbackup.com/tape-backup-software.aspx">Iperius Backup</a>', "Windows", "LTO drives in the Advanced and FULL editions", "From 199 EUR, perpetual"],
        ['<a href="https://hedge.co/store">Hedge Canister</a>', "macOS", "LTFS archiving, with a library tier", "399 USD per activation"],
        ['<a href="https://www.yoyotta.com/">YoYotta</a>', "macOS", "LTFS on LTO-5 to LTO-10, drives and libraries", "12-month licences"],
    ], "Tape backup software for small setups") + """
<p>Linux users can also write archives with tar or mount tapes with LTFS at no cost. Step-by-step commands are in <a href="/resources/how-to-back-up-to-tape">how to back up a server to LTO tape</a>.</p>""") + sec("Choose a workflow", "Backup tape software or LTFS?", """
<p>For scheduled backups, start with the products above that document your drive or library. Ask for a demonstration of a restore from an exported cartridge, including recovery of the catalog.</p>
<p>Catalogic DPX documents copying between tape generations. Commvault documents a Tape to Tape Copy operation. For a refresh of an old archive, see the <a href="/resources/lto-tape-migration">tape migration tools and workflow</a>.</p>
<p>For a file archive, consider <a href="/resources/ltfs">LTFS software</a>. The right download depends on your drive brand and operating system, and the LTFS guide lists them.</p>""") + sec("Before purchase", "Check server support and the tape licence", """
<p>Confirm the operating system for the server that actually connects to tape. Client backup support alone does not establish that server's tape support. Ask the vendor to confirm your hardware combination in writing.</p>
<p>Ask whether the quote includes the library features you need. Arcserve UDP's Copy to Tape task uses Arcserve Backup. Its multiple-drive library support requires the Tape Library Option. OpenText documents component licensing and capacity licensing for Data Protector Premium. Match the quote to the edition you intend to run.</p>
<p>For Cohesity or Rubrik, include the QStar archive gateway in the design. Keep the gateway's compatibility checks separate from the backup application's checks. Use the <a href="/backup-software-finder">tape backup software finder</a> to narrow the workflow after checking the support matrix.</p>""")


def build_legacy(path, key, title, desc):
    with open(os.path.join(ROOT, "data", "legacy-pages", key + ".json"), encoding="utf-8") as f:
        raw = json.load(f)["html"]
    soup = BeautifulSoup(raw, "html.parser")
    flow = render_flow(soup)
    flow = re.sub(r"<li>(?:\s*[\u2713\u2714\u221a\u2022\u2705]\s*)+", "<li>", flow)
    flow = re.sub(r"<p>(?:\s*[\u2713\u2714\u221a\u2705]\s*)+</p>", "", flow)
    flow = apply_price_rewrites(flow)
    flow = lists_to_tables(path, flow)
    h1 = re.search(r"<h1>(.*?)</h1>", flow)
    h1_text = H1_FIX.get(path, h1.group(1) if h1 else title)
    flow = flow.replace(h1.group(0), "", 1) if h1 else flow
    lead = ""
    m = re.match(r"\s*<p>(.*?)</p>", flow)
    if m:
        lead = LEAD_FIX.get(path, m.group(1))
        flow = flow[m.end():]
    body_sections = (comparison_sections() if path == "/comparisons" else "") + split_sections(flow)
    for after, (name, alt, cap) in sorted(LEGACY_FIGURES.get(path, []), reverse=True):
        cards = list(re.finditer(r"</section>", body_sections))
        at = cards[min(after, len(cards) - 1)].end()
        body_sections = body_sections[:at] + f'<section class="section-card">{figure(name, alt, cap)}</section>' + body_sections[at:]
    if path == "/why-tape/lto-vs-hdd":
        body_sections = backup_comparison_sections() + body_sections
    if path == "/why-tape":
        body_sections = tape_backup_sections() + body_sections
    if path == "/about":
        body_sections = about_sections() + body_sections
    if path == "/comparisons":
        body_sections = body_sections + cloud_tape_sections()
    if path == "/best-tape-backup-software":
        # Sourced support matrix first, then the existing vendor report.
        # Generic report chapters with unsourced claims are left out (Dec 2026); vendor notes stay, without report numbering.
        body_sections = re.sub(r'<section[^>]*><h2>(?:Executive Summary|1\. The Strategic|2\. Methodology)(?:(?!</section>).)*</section>', '', body_sections, flags=re.S)
        body_sections = re.sub(r"<(h[23])>\d+(?:\.\d+)*\.? ", r"<\1>", body_sections)
        body_sections = tape_software_sections() + body_sections.replace("\u2014", ", ").replace("\u2013", " to ")
    related = ""
    if path == "/resources":
        related = """<section class="section-card"><p class="eyebrow">Price guides and tools</p><h2>LTO price guides and buying tools</h2><div class="link-grid">
<a href="/lto-tape-price-trend">LTO price tracker<span>Current tape and drive prices</span></a>
<a href="/lto-tape-price-trend/history">LTO price history<span>Snapshots since September 2025</span></a>
<a href="/backup-calculator">Backup calculator<span>Cartridges and cost for your data</span></a>
<a href="/backup-software-finder">Software finder<span>Match software to your tape use</span></a>
<a href="/comparisons/tape-vs-cloud-5-year-cost">Tape vs cloud, 5-year cost<span>What an archive really costs</span></a>
<a href="/resources/lto-tape-migration">LTO tape migration<span>Move an archive to newer media</span></a>
<a href="/resources/tape-storage-market">Tape storage market<span>Shipments, supply and prices</span></a>
<a href="/lto-tape">What is LTO tape<span>The format in one page</span></a>
<a href="/lto-storage">LTO storage<span>How tape storage works and costs</span></a>
<a href="/resources/how-to-store-lto-tapes">How to store LTO tapes<span>Conditions, cases and cabinets</span></a>
<a href="/resources/how-to-back-up-to-tape">How to back up to tape<span>Linux, Windows, Proxmox and NAS steps</span></a>
<a href="/resources/owc-lto-tape-drives">OWC LTO drives<span>Mercury Pro and Archive Pro</span></a>
<a href="/lto-tape-capacity">LTO capacity chart<span>LTO-1 to LTO-14</span></a>
<a href="/why-tape/lto-tape-drive">LTO tape drive buying guide<span>Which drive to buy</span></a>
<a href="/lto-tape-library">LTO tape libraries<span>Autoloaders and libraries</span></a>
<a href="/resources/ltfs">LTFS explained<span>Tape as a file system</span></a>
<a href="/resources/lto-tape-data-recovery">LTO tape data recovery<span>Reading old tapes</span></a>
<a href="/why-tape/lto-tape-lifespan">LTO tape lifespan<span>How long tapes last</span></a>
<a href="/resources/lto-cleaning-tapes-and-labels">Cleaning tapes and labels<span>Supplies and handling</span></a>
<a href="/lto-tape-news">LTO tape news<span>What changed this month</span></a>
<a href="/lto-tape-brand">LTO tape brands<span>Who really makes the tape</span></a>
<a href="/tape-q-and-a">Tape Q&amp;A<span>Short answers to tape questions</span></a></div></section>"""
    if path == "/comparisons":
        related += '<section class="section-card"><p class="eyebrow">More comparisons</p><h2>Tape against other storage</h2><div class="link-grid"><a href="/comparisons/tape-vs-cloud-5-year-cost">Tape vs cloud, 5-year cost<span>What an archive really costs</span></a><a href="/comparisons/lto-vs-object-storage">LTO vs object storage<span>S3, Wasabi, Glacier and tape</span></a><a href="/why-tape/lto-vs-hdd">LTO vs HDD<span>Tape against hard drives</span></a></div></section>'
    if path == "/about":
        related += '<section class="section-card"><p class="eyebrow">Start here</p><h2>Tape storage guides</h2><div class="link-grid"><a href="/lto-storage">Tape storage explained<span>How LTO tape storage works and costs</span></a><a href="/lto-tape">What is LTO tape<span>The format in one page</span></a><a href="/why-tape">Why tape backup<span>Where tape beats disk and cloud</span></a></div></section>'
    if path == "/best-tape-backup-software":
        related += '<section class="section-card"><p class="eyebrow">Tools</p><h2>Get a shortlist for your own setup</h2><div class="link-grid"><a href="/backup-software-finder">Tape backup software finder<span>Four questions, one match</span></a><a href="/tape-archive-advisor">Tape archive advisor<span>Ranked shortlist of 14 archive products</span></a></div></section>'
    if re.search(r"[$€]|zł", body_sections) and path in ("/why-tape/lto-tape-drive", "/about", "/resources/cheap-lto-tapes", "/comparisons", "/why-tape"):
        related += '<section class="section-card"><p class="eyebrow">Current prices</p><h2>Check current LTO prices</h2><p>For every seller listing, checked on ' + BP.date_text() + ', see the <a href="/lto-tape-price-trend">LTO price tracker</a> and the <a href="/lto-tape-price-trend/history">price history</a>.</p></section>'
    crumbs = [("Home", "/")]
    segs = path.strip("/").split("/")
    if len(segs) > 1:
        parent = "/" + segs[0]
        crumbs.append(("Why tape" if parent == "/why-tape" else LEGACY[parent][1].split(":")[0].split("|")[0].strip() if parent in LEGACY else segs[0].title(), parent))
    crumbs.append((html.unescape(re.sub(r"<[^>]+>", "", h1_text)), path))
    facts = price_facts()
    answer = f'<p><strong>{esc(ANSWERS[path].format(**facts))}</strong></p>' if path in ANSWERS else ""
    body = f"""<section class="hero"><div class="container"><div class="hero-copy" style="max-width:860px">
<h1 style="max-width:none">{h1_text}</h1>{answer}{f'<p>{lead}</p>' if lead else ''}{disclosure(path)}</div></div></section>
<main class="page"><div class="container"><div class="section-stack">{body_sections}{related}</div></div></main>"""
    faqs = [(q, a.format(**facts)) for q, a in GUIDE_FAQS.get(path, [])]
    if faqs:
        body = body.replace("</div></div></main>", faq_html(faqs, "Frequently asked questions") + "</div></div></main>", 1)
    ld = [breadcrumb_ld(crumbs), {"@context": "https://schema.org", "@type": "Article", "headline": html.unescape(re.sub(r"<[^>]+>", "", h1_text)), "description": desc, "dateModified": MODIFIED.get(path, "2026-09-20"),
          "author": {"@type": "Organization", "name": "TapeBackup.org"}, "publisher": {"@type": "Organization", "name": "TapeBackup.org", "url": SITE}, "mainEntityOfPage": SITE + path}]
    if faqs:
        ld.append(faq_ld(faqs))
    write(path, page(path, title, desc, body, ld, og_type="article"))
    return path


# ---------------------------------------------------------------- tools

JS_LOCALE = {"en": "en-US", "de": "de-DE", "fr": "fr-FR", "it": "it-IT", "es": "es-ES", "nl": "nl-NL", "pl": "pl-PL", "ja": "ja-JP", "zh": "zh-CN"}


def i18n_json(el_id, strings):
    """Strings a page script needs, in a JSON block that scripts/i18n.py translates like page text."""
    blob = json.dumps(strings, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/json" id="{el_id}" data-i18n>{blob}</script>'


def build_calculator(current):
    path = "/backup-calculator"
    gens = current["generations"]
    mid = lambda item: round((item["low"] + item["high"]) / 2, 2) if (item or {}).get("low") is not None else None
    model = {g: {"tb": gens[g]["nativeTB"], "tape": mid(gens[g]["cartridge"]), "drive": mid(gens[g].get("driveInternal")) or mid(gens[g].get("driveExternal"))} for g in ["LTO-8", "LTO-9", "LTO-10"]}
    cfg = {"model": model, "locale": JS_LOCALE[BP.MKT.lang], "currency": BP.MKT.currency}
    facts = price_facts()
    L = {
        "est": "<p><strong>{gen} estimate:</strong> {n} cartridges ({tb} TB native each), about {media} in media.</p>",
        "est_drive": "<p><strong>{gen} estimate:</strong> {n} cartridges ({tb} TB native each), about {media} in media plus about {drive} for one drive.</p>",
        "h_invalid": "Enter your data size",
        "t_invalid": "<p>Type the total amount of data you need to protect, in terabytes.</p>",
        "h_conflict": "Check these requirements",
        "t_conflict": "<p>You chose real-time backups but accept recovery taking days. Teams that need continuous protection usually need fast recovery too. Choose a faster recovery time, or a daily or weekly recovery point.</p>",
        "h_small_instant": "Recommended: SSD or HDD plus cloud",
        "h_small": "Recommended: NAS (HDD) plus cloud archive",
        "t_small": "<p>With {tb} TB, the cost of a tape drive is hard to justify. Keep a local disk copy for fast restores and a cloud cold-tier copy offsite.</p>",
        "h_instant": "Recommended: disk or flash first, LTO tape second",
        "t_instant": "<p>Instant recovery means your first copy must be on disk or flash. For {total} TB across all copies, keep only recent restore points on disk and put long-term, offline copies on LTO tape.</p>",
        "h_tape": "Recommended: {gen} tape",
        "h_tape_big": "Recommended: LTO-9 or LTO-10 tape",
        "t_lto8": "<p>LTO-8 (12 TB native) keeps drive cost down for this data size and still gives you offline copies.</p>",
        "t_lto9": "<p>LTO-9 (18 TB native) has the lowest media cost per terabyte in 2026 and fewer cartridges to handle than LTO-8.</p>",
        "t_big": "<p>At this size density matters. LTO-9 has the lowest cost per TB; LTO-10 needs fewer cartridges and library slots but costs more per TB and needs new full-height drives.</p>",
        "t_airgap": "<p>With {total} TB across all copies, tape gives you an air gap against ransomware and avoids cloud restore fees.</p>",
        "t_continuous": "<p><em>Real-time recovery points need a disk buffer in front of tape (disk to disk to tape).</em></p>",
    }
    body = f"""<section class="hero"><div class="container hero-grid"><div class="hero-copy">
<p class="eyebrow">Tool</p><h1>LTO Tape Backup Calculator</h1>
<p><strong>For one copy, hard drives cost less below about {facts['tape_wins_from']} TB, because the tape drive costs thousands. Above that, LTO-8 or LTO-9 media at about {facts['media_pertb_89']} per TB costs less, and with two copies the break-even is about half that size.</strong></p>
<p>Enter how much data you protect, how many copies you keep and how fast you need it back. The calculator recommends tape, disk, cloud or a mix, and estimates cartridges and media cost from {BP.CURRENT_LABEL} LTO prices{'' if BP.MKT.is_us else ' in ' + BP.MKT.country}.</p></div>
<aside class="hero-panel"><p class="panel-label">Prices used</p><p class="panel-copy">Midpoints of seller listings from the <a href="/lto-tape-price-trend">LTO price tracker</a>: LTO-8 tapes {BP.money0(model['LTO-8']['tape'])}, LTO-9 tapes {BP.money0(model['LTO-9']['tape'])}, LTO-10 30 TB tapes {BP.money0(model['LTO-10']['tape'])}.</p></aside></div></section>
<main class="page"><div class="container"><div class="section-stack">
<section class="section-card"><h2>Calculate your backup setup</h2>
<form class="tool-form" id="calc" novalidate>
<div><label for="capacity">Total data to protect (TB)</label><input id="capacity" type="number" min="1" step="1" value="50" inputmode="decimal" required></div>
<div><label for="copies">Number of copies</label><select id="copies"><option value="1">1 copy (risky)</option><option value="2" selected>2 copies</option><option value="3">3 copies (3-2-1 standard)</option></select></div>
<div><label for="rto">Recovery time objective</label><p class="hint">How fast do you need data back?</p><select id="rto"><option value="instant">Minutes (mission critical)</option><option value="hours" selected>Within hours (standard)</option><option value="days">Within days (archive)</option></select></div>
<div><label for="rpo">Recovery point objective</label><p class="hint">How much recent data can you afford to lose?</p><select id="rpo"><option value="continuous">Seconds (real time)</option><option value="daily" selected>24 hours (daily backups)</option><option value="weekly">A week (weekly backups)</option></select></div>
<button class="tool-submit" type="submit">Show my recommendation</button>
</form>
<div class="tool-result" id="calc-result" hidden aria-live="polite"></div>
{figure("lto-cartridges-per-100tb.svg", "Cartridges needed for 100 TB: 9 LTO-8, 6 LTO-9 or 4 LTO-10", "One copy of 100 TB needs 9 LTO-8, 6 LTO-9 or 4 LTO-10 cartridges at native capacity, before compression.", 960, 440)}
</section>
<section class="section-card"><p class="eyebrow">How it works</p><h2>How the calculator decides</h2>
<ul><li>Under 15 TB the calculator recommends disk plus cloud, because the tape drive would be nearly all of the cost.</li><li>If you need recovery in minutes, the first copy has to live on disk or flash, with tape for long-term and offline copies.</li><li>Otherwise LTO-8 is suggested under 50 TB, LTO-9 up to 500 TB, and LTO-9 or LTO-10 above that.</li><li>Cartridge counts use native capacity with no compression, and costs use the midpoint of current seller listings. Drive cost is one new internal drive where one is listed.</li></ul>
<p>Estimates exclude software, HBAs, libraries, {'tax' if BP.MKT.is_us else 'delivery'} and shipping. See the <a href="/lto-tape-price-trend">LTO price tracker</a> for the listings behind these numbers.</p></section>
{faq_html([(q, a.format(**facts)) for q, a in GUIDE_FAQS["/backup-calculator"]], "Backup calculator FAQ")}
</div></div></main>
<script type="application/json" id="calc-cfg">{json.dumps(cfg)}</script>
{i18n_json("calc-i18n", L)}
<script>
(function(){{
var C=JSON.parse(document.getElementById('calc-cfg').textContent),L=JSON.parse(document.getElementById('calc-i18n').textContent),M=C.model;
var f=document.getElementById('calc'),out=document.getElementById('calc-result');
var nf=new Intl.NumberFormat(C.locale),cf=new Intl.NumberFormat(C.locale,{{style:'currency',currency:C.currency,maximumFractionDigits:0}});
function fill(s,v){{return s.replace(/\{{(\w+)\}}/g,function(m,k){{return k in v?v[k]:m;}});}}
function est(gen,total){{var g=M[gen];var n=Math.ceil(total/g.tb);var v={{gen:gen,n:nf.format(n),tb:nf.format(g.tb),media:cf.format(n*g.tape)}};if(g.drive){{v.drive=cf.format(g.drive);return fill(L.est_drive,v);}}return fill(L.est,v);}}
f.addEventListener('submit',function(e){{
e.preventDefault();
var tb=parseFloat(document.getElementById('capacity').value),copies=parseInt(document.getElementById('copies').value,10),rto=document.getElementById('rto').value,rpo=document.getElementById('rpo').value;
var h,t,tape=false;
if(!tb||tb<=0){{h=L.h_invalid;t=L.t_invalid;}}
else if(rpo==='continuous'&&rto==='days'){{h=L.h_conflict;t=L.t_conflict;}}
else{{
var total=tb*copies,v={{tb:nf.format(tb),total:nf.format(total)}};
if(tb<15){{h=rto==='instant'?L.h_small_instant:L.h_small;t=fill(L.t_small,v)+est('LTO-8',total);}}
else if(rto==='instant'){{h=L.h_instant;t=fill(L.t_instant,v)+est(tb<500?'LTO-9':'LTO-10',total);tape=true;}}
else{{var gen=tb<50?'LTO-8':(tb<500?'LTO-9':'LTO-10');h=tb<500?fill(L.h_tape,{{gen:gen}}):L.h_tape_big;tape=true;
t=tb<50?L.t_lto8:(tb<500?L.t_lto9:L.t_big);
t+=est(tb<500?gen:'LTO-9',total);if(tb>=500){{t+=est('LTO-10',total);}}
t+=fill(L.t_airgap,v);}}
if(rpo==='continuous'&&tape){{t+=L.t_continuous;}}
}}
out.innerHTML='<h3>'+h+'</h3>'+t;out.hidden=false;
}});
}})();
</script>"""
    desc = "Free tape backup calculator: enter data size, copies and recovery targets to get a tape, disk or cloud recommendation with 2026 LTO cartridge costs."
    ld = [faq_ld([(q, a.format(**facts)) for q, a in GUIDE_FAQS["/backup-calculator"]]), breadcrumb_ld([("Home", "/"), ("Backup calculator", path)]),
          {"@context": "https://schema.org", "@type": "WebApplication", "name": "LTO Tape Backup Calculator", "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "url": SITE + path, "offers": {"@type": "Offer", "price": "0", "priceCurrency": BP.MKT.currency}}]
    write(path, page(path, "LTO Calculator: Tapes Needed and Tape Backup Cost", desc, body, ld))
    return path


def build_finder():
    path = "/backup-software-finder"
    q = [
        ("env", "1. What is your primary environment?", [("virtual", "Mostly virtual machines"), ("physical", "Heavy physical or Unix"), ("mixed", "Mixed or hybrid"), ("saas", "Microsoft 365 or SaaS only")], "mixed"),
        ("tape", "2. How will you use tape?", [("heavy", "Primary archive or large library"), ("secondary", "Secondary copy"), ("none", "No tape, disk or cloud only")], "secondary"),
        ("scale", "3. How many workloads?", [("small", "1 to 50"), ("mid", "51 to 500 or more")], "mid"),
        ("prio", "4. What matters most?", [("value", "Cost effectiveness"), ("feature", "Modern and cloud features")], "value"),
    ]
    fields = "".join(
        f'<fieldset class="choice-grid"><legend>{esc(label)}</legend>' + "".join(
            f'<label><input type="radio" name="{name}" value="{v}"{" checked" if v == default else ""}>{esc(t)}</label>' for v, t in opts) + "</fieldset>"
        for name, label, opts, default in q
    )
    L = {
        "match": "Your match: {v}",
        "compare": '<a href="/best-tape-backup-software">Compare all tape backup software</a> or <a href="/contact">contact us to know more vendors</a>.',
        "r_saas": "For SaaS data, Veeam for Microsoft 365 is the market leader. If you also run Kubernetes, look at CloudCasa.",
        "r_virtual": "For a virtual, disk-based estate Veeam is the standard choice. It works well with disk and cloud targets, and it can copy backups to tape when you want an offline copy.",
        "v_mixed_notape": "Acronis or Commvault",
        "r_mixed_notape": "For mixed environments without tape, Acronis has strong security features and Commvault has deep cloud integration.",
        "r_small": "For smaller environments that need tape support without an enterprise price, Nakivo is a solid option.",
        "r_veeam_tape": "Veeam Backup & Replication writes backups to tape libraries and standalone drives, so it suits a mostly virtual estate that uses tape as a second or long-term copy.",
        "r_commvault": "Commvault is built for large mixed estates with physical servers, virtual machines and cloud workloads, and it supports tape libraries for long-term retention.",
        "v_default": "Veeam or Commvault",
        "r_default": "Both write to tape libraries. Veeam is the common choice for virtual estates and Commvault for large mixed ones, so ask each for a quote and compare licence cost against the tape features you need.",
    }
    cmp_rows = [
        ("Veeam Backup &amp; Replication", "Mostly virtual estates (VMware, Hyper-V)", "Writes to tape libraries and standalone drives, usually as a second or long-term copy of disk backups."),
        ("Commvault", "Large mixed physical, virtual and cloud estates", "Supports tape libraries and a very wide range of workloads; more to license and manage."),
        ("Nakivo", "Small and mid-size environments on a budget", "Supports tape libraries and autoloaders at a lower price than the large suites."),
        ("Veeam for Microsoft 365", "Microsoft 365 data", "Not written to tape directly: back up first, then copy the repository to tape."),
        ("CloudCasa", "Kubernetes workloads", "Cloud-native backup for Kubernetes clusters."),
        ("More vendors", "Not sure which one fits?", 'Contact us to know more vendors: <a href="/contact">ask about your estate</a>.'),
    ]
    cmp_table = ('<div class="table-wrap"><table class="price-table" aria-label="Tape backup software compared"><thead><tr><th>Software</th><th>Best for</th><th>Tape support</th></tr></thead><tbody>'
                 + "".join(f"<tr><td><strong>{n}</strong></td><td>{f}</td><td>{t}</td></tr>" for n, f, t in cmp_rows) + "</tbody></table></div>")
    check_rows = [
        ("LTO generation and interface", "Confirm the software supports your LTO generation and your drive or library connection (SAS or Fibre Channel). An unsupported drive can block the purchase."),
        ("LTFS", "Software that can write LTFS leaves tapes readable without it later, which helps when you change vendors or restore years on."),
        ("Streaming speed", "An LTO drive needs a steady flow of data. Check how the software stages or multiplexes jobs so the drive does not keep stopping and restarting."),
        ("Encryption and WORM", "LTO-4 and newer drives encrypt with AES-256, and WORM cartridges protect against overwrites. Check how the software manages the keys and WORM media."),
        ("Catalogue and restore", "Searching across many cartridges and restoring a single file quickly depends on the catalogue. Test a full restore before you commit."),
        ("Offsite and retention", "Look for media tracking for tapes that leave the building, expiry and recycling rules, and a record of where every cartridge is."),
    ]
    check_table = ('<div class="table-wrap"><table class="price-table" aria-label="What to check in tape backup software"><thead><tr><th>Check</th><th>Why it matters</th></tr></thead><tbody>'
                   + "".join(f"<tr><td><strong>{n}</strong></td><td>{t}</td></tr>" for n, t in check_rows) + "</tbody></table></div>")
    fig1 = figure("finder-decision-map.svg", "Four questions about environment, tape use, size and budget lead to Veeam, Commvault, Nakivo or Veeam for Microsoft 365", "A mostly virtual estate points to Veeam, a large mixed estate to Commvault, a small budget to Nakivo and Microsoft 365 data to Veeam for Microsoft 365. Answer the four questions above for your own match.", 960, 420)
    fig2 = figure("tape-software-job.svg", "Backup software sits between your servers and the LTO library and should be checked against six tape features", "Backup software connects servers and virtual machines to the LTO library with a catalogue, a schedule and encryption. Check LTO and LTFS support, drive interface, WORM, AES-256 encryption and NDMP before you choose.", 960, 420)
    body = f"""<section class="hero"><div class="container hero-grid"><div class="hero-copy">
<p class="eyebrow">Tool</p><h1>Tape Backup Software: Find the Right One for LTO</h1>
<p>For documented LTO drive and library support, read <a href="/best-tape-backup-software">tape backup software compared</a>.</p>
<p><strong>The best tape backup software depends on how you use tape: Veeam suits mostly virtual estates that keep tape as a second copy, Commvault suits large mixed estates, Nakivo suits smaller budgets, and LTFS is free for simple archives.</strong></p>
<p>Hardware is half the job. Answer four questions to get a shortlist of backup software for your LTO drives or library, based on your environment, how you use tape, the size of your estate and your budget.</p>{disclosure(path)}</div>
<aside class="hero-panel"><p class="panel-label">Want the detail?</p><p class="panel-copy">Read the <a href="/best-tape-backup-software">best tape backup software comparison</a>, the <a href="/resources/ltfs">LTFS guide</a> for the free route, or the <a href="/why-tape/lto-tape-drive">LTO drive buyer's guide</a>.</p><p class="panel-copy">Choosing archive software rather than backup software? The <a href="/tape-archive-advisor">tape archive advisor</a> ranks 14 tape archive products for your data, drives and budget.</p></aside></div></section>
<main class="page"><div class="container"><div class="section-stack">
<section class="section-card"><h2>Find your tape backup software</h2>
<form class="tool-form" id="finder">{fields}<button class="tool-submit" type="submit">Show my match</button></form>
<div class="tool-result" id="finder-result" hidden aria-live="polite"></div>
{fig1}</section>
<section class="section-card"><p class="eyebrow">Shortlist</p><h2>Tape backup software compared</h2>
<p>These are the products this finder recommends from. All of them write to the same LTO cartridges, so the choice is about your estate and your budget rather than the tape.</p>
{cmp_table}</section>
<section class="section-card"><p class="eyebrow">Checklist</p><h2>What to check before you choose tape backup software</h2>
<p>Whichever product you shortlist, check these six points against your own drives or library. The <a href="/lto-tape-library">library guide</a> and the <a href="/backup-calculator">backup calculator</a> help with the hardware side.</p>
{fig2}{check_table}</section>
{faq_html([tuple(x) for x in GUIDE_FAQS["/backup-software-finder"]], "Tape backup software FAQ")}
</div></div></main>
{i18n_json("finder-i18n", L)}
<script>
(function(){{
var L=JSON.parse(document.getElementById('finder-i18n').textContent);
var f=document.getElementById('finder'),out=document.getElementById('finder-result');
function val(n){{return f.querySelector('input[name="'+n+'"]:checked').value;}}
f.addEventListener('submit',function(e){{
e.preventDefault();
var env=val('env'),tape=val('tape'),scale=val('scale'),prio=val('prio'),v,r;
if(env==='saas'){{v='Veeam for Microsoft 365';r=L.r_saas;}}
else if(tape==='none'){{if(env==='virtual'){{v='Veeam Backup & Replication';r=L.r_virtual;}}else{{v=L.v_mixed_notape;r=L.r_mixed_notape;}}}}
else if(scale==='small'){{v='Nakivo';r=L.r_small;}}
else if(env==='virtual'){{v='Veeam Backup & Replication';r=L.r_veeam_tape;}}
else if(prio==='feature'||tape==='heavy'){{v='Commvault';r=L.r_commvault;}}
else{{v=L.v_default;r=L.r_default;}}
out.innerHTML='<h3>'+L.match.replace('{{v}}',v)+'</h3><p>'+r+'</p><p>'+L.compare+'</p>';out.hidden=false;
}});
}})();
</script>"""
    desc = "Find tape backup software for LTO: answer four questions and compare Veeam, Commvault and Nakivo, with a checklist and FAQ for tape libraries and drives."
    names = ["Veeam Backup & Replication", "Commvault", "Nakivo", "Veeam for Microsoft 365", "CloudCasa"]
    ld = [faq_ld([tuple(x) for x in GUIDE_FAQS["/backup-software-finder"]]), breadcrumb_ld([("Home", "/"), ("Software finder", path)]),
          {"@context": "https://schema.org", "@type": "WebApplication", "name": "Tape backup software finder", "url": SITE + path,
           "applicationCategory": "BusinessApplication", "operatingSystem": "Any", "description": desc, "dateModified": "2026-12-01",
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": {"@type": "Organization", "name": "TapeBackup.org", "url": SITE}},
          {"@context": "https://schema.org", "@type": "ItemList", "name": "Tape backup software compared",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n} for i, n in enumerate(names)]}]
    write(path, page(path, "Tape Backup Software Finder: Best LTO Software", desc, body, ld))
    return path


def build_contact():
    path = "/contact"
    body = f"""<section class="hero"><div class="container hero-grid"><div class="hero-copy">
<p class="eyebrow">Contact</p><h1>Contact TapeBackup.org</h1>
<p>Ask for the LTO pricebook, send a question about tape backup, or suggest a correction to our price data. Use the form below and we will reply by email.</p></div>
<aside class="hero-panel"><p class="panel-label">We welcome</p><ul class="source-list"><li>LTO pricing and pricebook requests</li><li>Technical questions about LTO drives and media</li><li>Corrections to prices or guides</li><li>Partnerships, guest articles and case studies</li></ul></aside></div></section>
<main class="page"><div class="container"><div class="section-stack">
{hubspot_cta("Send us a message", "Tell us what you need, including the LTO generation and quantity if you are asking about prices.")}
<section class="section-card"><p class="eyebrow">Before you write</p><h2>Answers that may already exist</h2><div class="link-grid">
<a href="/lto-tape-price-trend">Current LTO prices<span>Tapes and drives, updated monthly</span></a>
<a href="/tape-q-and-a">Tape Q&amp;A<span>Short answers to common questions</span></a>
<a href="/backup-calculator">Backup calculator<span>Estimate cartridges and cost</span></a></div></section>
</div></div></main>"""
    desc = "Contact TapeBackup.org to request the LTO tape pricebook, ask a tape backup question, or send a correction to our LTO price data."
    write(path, page(path, "Contact TapeBackup.org: LTO Pricebook and Questions", desc, body, [breadcrumb_ld([("Home", "/"), ("Contact", path)])], hubspot=True))
    return path


def build_404():
    body = """<section class="hero"><div class="container"><div class="hero-copy" style="max-width:760px"><p class="eyebrow">404</p><h1 style="max-width:none">Page not found</h1><p>The page you asked for does not exist or has moved.</p></div></div></section>
<main class="page"><div class="container"><div class="section-stack"><section class="section-card"><h2>Try one of these</h2><div class="link-grid">
<a href="/">Home<span>TapeBackup.org</span></a><a href="/lto-tape-price-trend">LTO prices<span>Updated monthly</span></a><a href="/tape-q-and-a">Tape Q&amp;A<span>Answers</span></a><a href="/blog">Blog<span>Real-world LTO</span></a></div></section></div></div></main>"""
    html_ = page("/404", "Page Not Found | TapeBackup.org", "The page you are looking for does not exist on TapeBackup.org. Try the LTO price tracker, Tape Q&A or the blog.", body, robots="noindex, follow")
    write("/404.html", html_)
    return None


# ---------------------------------------------------------------- homepage

def build_home(current):
    gens = current["generations"]
    l9 = gens["LTO-9"]["cartridge"]
    sym = BP.MKT.sym
    per_tb_9 = f"{sym}{l9['perTBLow']:.0f}-{sym}{l9['perTBHigh']:.0f}"
    with open(os.path.join(ROOT, "data", "home-template.html"), encoding="utf-8") as f:
        tpl = f.read()
    blog = json.load(open(os.path.join(ROOT, "data", "home-blog.json"), encoding="utf-8"))
    cards = "".join(
        f'<article class="news-card"><a href="{esc(b["href"])}" style="display:contents"><div class="news-thumb"><span class="gloss"></span><span class="tcart"></span><span class="cat">{esc(b["cat"])}</span></div><div class="news-body"><span class="date">{esc(b["date"])}</span><h3>{esc(b["h"])}</h3><div class="more"><span class="textlink">Read more<span class="arr">{ARROW}</span></span></div></div></a></article>'
        for b in blog
    )
    where = "" if BP.MKT.is_us else f" in {BP.MKT.country}"
    out = (tpl.replace("{{PER_TB_9}}", per_tb_9).replace("{{LTO9_RANGE}}", f"{sym}{l9['low']:.0f} to {sym}{l9['high']:.0f}")
           .replace("for an 18 TB LTO-9 cartridge in September 2026)", f"for an 18 TB LTO-9 cartridge{where} in {BP.CURRENT_LABEL})").replace("{{BLOG_CARDS}}", cards).replace("September 2026", BP.CURRENT_LABEL).replace("Sep 2026", BP.CURRENT_SHORT))
    write("/", out)
    return "/"


ARROW = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>'


CURRENT = None  # price data of the market being built


def build_all(current):
    global CURRENT
    CURRENT = current
    paths = []
    for path, (key, title, desc) in LEGACY.items():
        paths.append(build_legacy(path, key, title, desc))
    paths += [build_calculator(current), build_finder(), build_contact(), build_home(current)]
    if BP.MKT.is_us:
        build_404()
    return paths
