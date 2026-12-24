"""LTO guide pages from the October 2026 SEO plan (docs/seo/seo-plan-2026-10.md).

Each page targets one keyword cluster from docs/seo/keyword-map-us.csv. Prices
come from the current market (build_prices), specs from build_prices.SPECS, and
news from data/news.json, so a monthly refresh updates every page.
"""

import json
import os

import build_prices as BP
from build_articles import article, sec, table
from build_prices import CURRENT_LABEL, GENS, READ_BY, ROADMAP, SPECS, date_text, fallback_note, per_tb, rng
from site_shell import ROOT, esc, figure

PUBLISHED = "2026-10-03"


def drive_rng(item):
    return rng(item, False) + fallback_note(item) if (item or {}).get("low") is not None else "Not listed"


def spec_rows(gens):
    return [[g if g not in GENS else f'<a href="/lto-tape-price-trend/{g.lower().replace("-", "")}-price">{g}</a>',
             str(SPECS[g]["year"]), SPECS[g]["native"], f"{SPECS[g]['compressed']} ({SPECS[g]['ratio']})", f"{SPECS[g]['speed']} MB/s"] for g in gens]


def link_grid(items):
    return '<div class="link-grid">' + "".join(f'<a href="{h}">{esc(t)}<span>{esc(s)}</span></a>' for t, h, s in items) + "</div>"


GUIDE_LINKS = [
    ("What is LTO tape", "/lto-tape", "The format in one page"),
    ("LTO storage", "/lto-storage", "How tape storage works and costs"),
    ("LTO capacity chart", "/lto-tape-capacity", "LTO-1 to LTO-14"),
    ("LTO tape drive buying guide", "/why-tape/lto-tape-drive", "Which drive to buy"),
    ("LTO tape library", "/lto-tape-library", "Autoloaders and libraries"),
    ("LTO tape lifespan", "/why-tape/lto-tape-lifespan", "How long tapes last"),
    ("LTFS explained", "/resources/ltfs", "Tape as a file system"),
    ("LTO tape data recovery", "/resources/lto-tape-data-recovery", "Reading old tapes"),
    ("Cleaning tapes and labels", "/resources/lto-cleaning-tapes-and-labels", "Supplies and handling"),
    ("LTO tape news", "/lto-tape-news", "What changed this month"),
]


def more_guides(skip):
    return sec("More guides", "Other LTO guides", link_grid([x for x in GUIDE_LINKS if x[1] != skip]))


# ---------------------------------------------------------------- pillar

def drive_matrix():
    """One row per drive generation: cartridges it reads and writes, and those it only reads.
    Checked against lto.org, the IBM LTO drive manual and the IBM TS4500 media table."""
    names, rows = list(SPECS), []
    for i, drive in enumerate(names):
        if drive == "LTO-10":
            both, only = "LTO-10 (30 TB and 40 TB cartridges)", "None"
        elif drive == "LTO-8":
            both, only = "LTO-7, LTO-7 Type M, LTO-8", "None"
        else:
            both = ", ".join(names[max(0, i - 1):i + 1])
            only = names[i - 2] if 2 <= i < names.index("LTO-8") else "None"
        rows.append([f"{drive} drive", both, only])
    return table(["Drive", "Cartridges it reads and writes", "Cartridges it only reads"], rows, "LTO drive and cartridge compatibility")


def build_pillar(current):
    from build_pages import price_facts
    path = "/lto-tape"
    g = current["generations"]
    l9, l10 = g["LTO-9"], g["LTO-10"]
    where = "" if BP.MKT.is_us else f" in {BP.MKT.country}"
    sections = [
        sec("The basics", "What LTO stands for and how the tape works", """
<p>"Linear" describes how the tape is written. A cartridge holds a single reel of half-inch tape, and the drive pulls it past a head that writes many parallel tracks, end to end and back again. "Open" means that drives and cartridges from different licensed vendors work together. HP, IBM and Seagate <a href="https://www.computerhistory.org/storageengine/tape-storage-thrives-in-archival-applications/">announced the LTO standard in 1997</a>, and the first drives came out in 2000. HPE, IBM and Quantum run the <a href="https://www.lto.org/what-is-lto/">LTO Program</a> today. How tape works as a storage system, and what it costs per terabyte, is in <a href="/lto-storage">LTO storage explained</a>.</p>
<p>Only two companies make LTO tape: Fujifilm and Sony. Cartridges sold under HPE, IBM, Quantum or Dell labels contain tape from one of them, and every certified cartridge of a generation works in every brand of drive of that generation. See <a href="/lto-tape-brand">LTO tape brands</a>.</p>"""),
        sec("The equipment", "Cartridge, drive, library and software", table(["Part", "What it does", "Guide"], [
            ["LTO tape cartridge", "Holds the magnetic tape and the stored data. It needs a compatible drive to read it.", '<a href="/lto-tape-capacity">LTO tape capacity</a> and <a href="/lto-part-numbers">part numbers</a>'],
            ["LTO tape drive", "Reads and writes supported cartridge generations. A newer drive does not read every older tape.", '<a href="/why-tape/lto-tape-drive">LTO tape drives</a>'],
            ["Library or autoloader", "Holds cartridges and uses a robot to load them into its drives.", '<a href="/lto-tape-library">LTO tape library</a>'],
            ["Software", "Backup software manages backup jobs and a catalogue. LTFS presents files on a mounted tape.", '<a href="/best-tape-backup-software">Tape backup software</a> or <a href="/resources/ltfs">LTFS</a>'],
        ], "Parts of an LTO tape storage system")),
        sec("Cartridge types", "Data, WORM and cleaning cartridges", table(["Type", "Purpose", "Before buying"], [
            ["Rewritable data", "Stores backups or archive files; can be reused.", "Match the cartridge generation to the drive."],
            ["WORM: Write Once, Read Many", "Stores records that must not be overwritten.", "Choose WORM media and confirm software support."],
            ["Cleaning", "Cleans the tape drive.", 'Use an approved cleaning cartridge when the drive requests it. See <a href="/resources/lto-cleaning-tapes-and-labels">LTO cleaning tapes</a>.'],
        ], "LTO cartridge types") + '<p>IBM lists these media types in its <a href="https://www.ibm.com/docs/en/ts4300-tape-library?topic=reference-lto-media">LTO media guide</a>.</p>'),
        sec("Generations", "LTO generations at a glance", f"""
<p>A new generation arrives every two to four years and raises native capacity by half or more. The current generation is LTO-10, and LTO-9 is the one most people buy.</p>
{table(["Generation", "Released", "Native capacity", "Compressed", "Native speed"], spec_rows(list(SPECS)[4:]), "LTO generations")}
<p>Compressed figures assume data that compresses 2.5 to 1. Video, images and encrypted files do not, so plan on native capacity. For older tapes, see <a href="/lto-tape-capacity#lto-5-lto-6">LTO-5 and LTO-6 tape capacity</a>. Every generation and the roadmap to LTO-14 are in the <a href="/lto-tape-capacity">LTO capacity chart</a>.</p>"""),
        sec("Compatibility", "Which drive reads which tape", """
<p>Drives up to LTO-7 read two generations back and write one back. LTO-8 and LTO-9 drives read and write one generation back only. LTO-10 drives use LTO-10 media only, so they cannot read an LTO-9 tape. An older drive never reads a newer cartridge.</p>
""" + drive_matrix() + """
<p>LTO-7 Type M is a new LTO-7 cartridge that an LTO-8 drive has initialised to hold 9 TB native, where a standard LTO-7 cartridge holds 6 TB. Its barcode label ends in M8. Only LTO-8 drives read or write it: LTO-7 and LTO-9 drives cannot, and it <a href="https://www.ibm.com/docs/en/STAKKZ/con_LTOdrive_cartridges_M8.html">cannot be changed back</a> to a standard LTO-7 cartridge.</p>
<p>Sources: the <a href="https://www.lto.org/lto-generation-compatibility/">LTO Program compatibility page</a>, IBM's <a href="https://www.ibm.com/support/pages/system/files/inline-files/ibm_lto_drives.pdf">LTO drive manual</a> for LTO-1 to LTO-9, and IBM's <a href="https://www.ibm.com/docs/en/ts4500-tape-library/1.12.2?topic=media-cartridges-that-are-compatible-lto-tape-drives">TS4500 media table</a> for LTO-10.</p>
<p>This is the rule that decides when an archive has to be migrated: once no drive you own can read a generation, its tapes become a recovery job. See <a href="/resources/lto-tape-migration">LTO tape migration</a>.</p>"""),
        sec("Cost", "What LTO tape costs", f"""
<p>As of {date_text()}, an 18 TB LTO-9 cartridge costs {rng(l9['cartridge'], True)}{where}, or {per_tb(l9['cartridge'])} per TB, which makes it the cheapest LTO media per terabyte. A 30 TB LTO-10 cartridge costs {rng(l10['cartridge'], True)}. The drive is the larger cost: a new internal LTO-9 drive is listed at {drive_rng(l9.get('driveInternal'))}.</p>
<p>Because the drive is a fixed cost and media is cheap, tape gets cheaper per terabyte the more you store. For one copy, hard drives cost less below roughly {price_facts()['tape_wins_from']} TB, and cloud archive can cost less at 100 TB. For large archives tape costs less. See the <a href="/lto-tape-price-trend">LTO tape price tracker</a> and the <a href="/comparisons/tape-vs-cloud-5-year-cost">tape vs cloud cost comparison</a>.</p>
<p>Price by generation: <a href="/lto-tape-price-trend/lto9-price">LTO-9 price</a> and <a href="/lto-tape-price-trend/lto10-price">LTO-10 price</a>. Ready to buy hardware? See the <a href="/why-tape/lto-tape-drive">LTO tape drive buying guide</a> and the <a href="/lto-tape-capacity">LTO capacity chart</a>.</p>"""),
        sec("Why use it", "What LTO tape is good at", """
<ul>
<li><strong>Cheap capacity.</strong> The lowest media cost per terabyte of any storage you can buy and keep yourself.</li>
<li><strong>Offline copies.</strong> A cartridge on a shelf is out of reach of ransomware and of mistakes made on the network. WORM cartridges cannot be overwritten at all.</li>
<li><strong>Long life.</strong> Manufacturers rate cartridges for 30 years of archival storage in the right conditions. See <a href="/why-tape/lto-tape-lifespan">LTO tape lifespan</a>.</li>
<li><strong>No power when idle.</strong> A stored cartridge uses no electricity.</li>
<li><strong>Fast streaming.</strong> Current drives write up to 400 MB/s native, faster than a single hard drive.</li>
</ul>
<p>The trade-offs: access is sequential, so finding one file takes tens of seconds to minutes, you need a drive and backup software or LTFS, and old generations must be migrated before their drives disappear.</p>"""),
        sec("How it is used", "How people use LTO tape", """
<p><strong>Backup software</strong> such as Veeam, Commvault or Bacula writes backup copies to tape and keeps the catalogue. Compare <a href="/best-tape-backup-software">tape backup software</a>.</p>
<p><strong>LTFS</strong> formats a tape so it mounts like a disk, with files you can drag and drop; it is common in film and video work. See <a href="/resources/ltfs">LTFS explained</a>.</p>
<p><strong>Libraries and autoloaders</strong> hold many cartridges and change them automatically. See <a href="/lto-tape-library">LTO tape library</a>.</p>"""),
        more_guides(path),
    ]
    faqs = [
        ("What does LTO stand for?", "LTO stands for Linear Tape-Open, an open standard for magnetic data tape. HP, IBM and Seagate announced it in 1997, and HPE, IBM and Quantum run it today. The tape format itself is called Ultrium."),
        ("How much data does an LTO tape hold?", "LTO-9 holds 18 TB native and LTO-10 holds 30 TB, or 40 TB on the newer cartridge. Vendors also quote compressed figures 2.5 times higher, which only apply to data that compresses."),
        ("Is LTO the same as Ultrium?", "Yes in this context. LTO means Linear Tape-Open, and LTO Ultrium is the tape format name printed on cartridges and drives."),
        ("What is LTO tape used for?", "LTO tape stores backup copies and long-term archives, including video files. Cartridges can be removed from the drive and kept offline or offsite."),
        ("Can I read an LTO tape without a drive?", "No. You need an LTO tape drive that reads the cartridge generation, plus the software that understands its format. A recovery service can read it for you if you do not have the equipment."),
        ("Is LTO tape still used?", "Yes. LTO shipped 160.3 exabytes of capacity in 2025, and shipments in the first quarter of 2026 were up 57% on a year earlier."),
        ("How long does LTO tape last?", "Manufacturers rate LTO cartridges for 30 years of archival storage at 16 to 25 °C and 20 to 50% humidity. In practice the limit is usually drive availability, so plan to migrate every two or three generations."),
        ("How much does LTO tape cost?", f"An 18 TB LTO-9 cartridge costs {rng(l9['cartridge'], True)}{where} as of {date_text()}, about {per_tb(l9['cartridge'])} per TB. A new LTO-9 drive costs {drive_rng(l9.get('driveInternal'))}."),
        ("Do I need special software for LTO tape?", "Yes, either backup software that supports tape drives or LTFS, which lets the operating system mount a tape like a disk. LTFS software is free on Linux. On Windows and macOS it depends on the drive brand."),
    ]
    return article(path, "What Is LTO? LTO Tape Meaning, Drives and Compatibility",
                   "LTO stands for Linear Tape-Open, the tape format for backups and archives. How it works, which drive reads which tape, and capacity up to 40 TB.",
                   "What Is LTO Tape?",
                   f"LTO stands for Linear Tape-Open, an open standard for magnetic tape used for backups and archives. Its tape format is called Ultrium. An LTO-9 cartridge holds {SPECS['LTO-9']['native']} native and costs {rng(l9['cartridge'], True)}{where}. You need a compatible LTO drive and software to read or write it.",
                   "LTO tape guide", sections, faqs, PUBLISHED, [("Home", "/"), ("LTO tape", path)], modified="2027-01-22")


# ---------------------------------------------------------------- capacity chart

def old_capacity():
    """LTO-5 and LTO-6 side by side: capacity, full-tape time at native speed, drives and part numbers (all from SPECS and the parts file)."""
    def full_time(tb, mbs):
        m = round(tb * 1e6 / mbs / 60)
        return f"{m // 60} h {m % 60:02d} min"
    nat = {"LTO-5": 1.5, "LTO-6": 2.5}
    s5, s6 = SPECS["LTO-5"], SPECS["LTO-6"]
    rows = [
        ["Native capacity", s5["native"], s6["native"]],
        ["Compressed capacity", f"{s5['compressed']} (2:1)", f"{s6['compressed']} (2.5:1)"],
        ["Time to fill one tape at native speed", f"{full_time(1.5, s5['speed'])} at {s5['speed']} MB/s", f"{full_time(2.5, s6['speed'])} at {s6['speed']} MB/s"],
        ["Tapes for 10 TB, one copy", str(-(-100 // 15)), str(-(-100 // 25))],
        ["Full tapes that fit on one LTO-9 (18 TB)", str(int(18 / nat["LTO-5"])), str(int(18 / nat["LTO-6"]))],
        ["Drives that read it", "LTO-5, LTO-6 and LTO-7", "LTO-6 and LTO-7"],
        ["Common part numbers", "HPE C7975A, IBM 46X1290", "HPE C7976A, IBM 00V7590"],
    ]
    return table(["", "LTO-5", "LTO-6"], rows, "LTO-5 and LTO-6 capacity") + """
<p>An LTO-5 tape holds 1.5 TB and an LTO-6 tape holds 2.5 TB before compression. The 3 TB and 6.25 TB printed on many labels are the compressed figures. LTO-8 and newer drives cannot read either one, so keep an LTO-7 or older drive until the data has been copied. <a href="/resources/lto-tape-migration">LTO tape migration</a> has the steps, and other brands' numbers are in the <a href="/lto-part-numbers">part number lookup</a>.</p>"""


def build_capacity(current):
    path = "/lto-tape-capacity"
    rm = [[x[0], "Roadmap", x[1], f"{x[2]} (2.5:1)", "Not announced"] for x in ROADMAP]
    sections = [
        sec("Chart", "LTO capacity by generation", f"""
{table(["Generation", "Released", "Native capacity", "Compressed", "Native speed"], spec_rows(list(SPECS)) + rm, "LTO capacity chart")}
<p>Native capacity is what the tape holds. Compressed capacity assumes the drive can compress the data 2 to 1 (up to LTO-5) or 2.5 to 1 (LTO-6 onward). LTO-10 has two cartridges: the standard 30 TB cartridge and a 40 TB cartridge that shipped in 2026 and works in the same drives.</p>"""),
        sec("Native or compressed", "Which number to plan with", """
<p>Plan with native capacity. Video, photos, audio, already-compressed backups and encrypted data barely compress, so they fill a cartridge at about its native size. Databases, logs and text can beat the 2.5 to 1 ratio. Turn on drive compression anyway: it costs nothing and helps when the data allows it.</p>
<p>Formatting also takes a little space: LTFS reserves room for its index partition, so a formatted LTO-9 cartridge offers slightly less than 18 TB to files.</p>"""),
        sec("Older tapes", "LTO-5 and LTO-6 tape capacity", old_capacity(), anchor="lto-5-lto-6"),
        sec("How many tapes", "How many cartridges you need", f"""
{table(["Data", "LTO-8 (12 TB)", "LTO-9 (18 TB)", "LTO-10 (30 TB)"], [[f"{tb} TB"] + [str(-(-tb // n)) for n in (12, 18, 30)] for tb in (10, 50, 100, 500, 1000)], "Cartridges per data size")}
<p>One copy, native capacity, full cartridges. Multiply by the number of copies you keep, and allow extra when many small jobs leave cartridges part full. The <a href="/backup-calculator">backup calculator</a> does this with prices.</p>"""),
        sec("Roadmap", "LTO-11 to LTO-14", """
<p>In November 2025 the LTO Program cut its future capacity targets to favour reliability and cost per terabyte: LTO-11 is now planned at 70 TB native (175 TB compressed) and LTO-14 at 365 TB native (913 TB compressed). No LTO-11 product or release date has been announced. Past generations have arrived two to four years apart, and LTO-10 shipped in 2025.</p>"""),
        sec("Physical size", "Cartridge dimensions", """
<p>Every LTO generation uses the same cartridge shell: 102 × 105.4 × 21.5 mm (about 4.0 × 4.1 × 0.8 inches). That is why one library slot fits any generation and why the label, not the size, tells cartridges apart.</p>"""),
        more_guides(path),
    ]
    faqs = [
        ("What is the capacity of LTO-9?", "18 TB native, or 45 TB with 2.5 to 1 compression."),
        ("What is the capacity of LTO-8?", "12 TB native, or 30 TB with 2.5 to 1 compression."),
        ("What is the capacity of LTO-10?", "30 TB native (75 TB compressed) on the standard cartridge, and 40 TB native (100 TB compressed) on the cartridge that shipped in 2026."),
        ("What is the capacity of LTO-7?", "LTO-7 holds 6 TB native, or 15 TB with 2.5 to 1 compression."),
        ("What is the capacity of an LTO-5 tape?", "1.5 TB native, or 3 TB with 2 to 1 compression. LTO-5 tapes can be read in LTO-5, LTO-6 and LTO-7 drives, but not in LTO-8 or newer."),
        ("What is the native storage capacity of an LTO-6 tape?", "2.5 TB native, or 6.25 TB with 2.5 to 1 compression. LTO-6 drives read LTO-4 to LTO-6 cartridges and write LTO-5 and LTO-6."),
        ("What is the difference between raw and actual LTO storage capacity?", "Raw, or native, capacity is what the cartridge holds before compression. The space available to files is slightly less once LTFS reserves its index partition, and the compressed figure is only reached when data compresses 2.5 to 1, which video, images and encrypted files do not."),
        ("How much can an LTO storage library hold?", "Multiply the cartridge capacity by the number of slots: a 16-slot autoloader with LTO-9 holds 288 TB native, and large libraries hold thousands of cartridges. See the tape library guide for common sizes."),
        ("When will LTO-11 come out?", "No date has been announced. The November 2025 roadmap plans LTO-11 at 70 TB native; generations have historically arrived two to four years apart."),
        ("Are all LTO tapes the same size?", "Yes. Every generation uses the same 102 × 105.4 × 21.5 mm cartridge, so they fit the same slots and cases."),
    ]
    return article(path, "LTO Tape Capacity Chart: LTO-1 to LTO-14 Storage Sizes",
                   "Native and compressed capacity of every LTO generation from LTO-1 to LTO-10, the LTO-11 to LTO-14 roadmap, speeds, release years and cartridges per TB.",
                   "LTO Tape Storage Capacity by Generation",
                   "LTO-9 holds 18 TB native (45 TB compressed), LTO-10 holds 30 TB or 40 TB native (75 or 100 TB compressed), and LTO-8 holds 12 TB native; plan with native capacity, because video, images and encrypted data do not compress.",
                   "Capacity chart", sections, faqs, PUBLISHED, [("Home", "/"), ("LTO tape", "/lto-tape"), ("Capacity chart", path)])


# ---------------------------------------------------------------- drive buying guide

def drive_meta(g):
    """Meta description: cheapest new internal drive per generation, shortened to fit 155 chars."""
    lows = [(gen, BP.money0((g[gen].get("driveInternal") or {}).get("low"))) for gen in ("LTO-7", "LTO-8", "LTO-9", "LTO-10")
            if (g[gen].get("driveInternal") or {}).get("low") is not None]
    base = f"LTO tape drive prices, {CURRENT_LABEL}: new internal drives from " + ", ".join(f"{p} ({gen})" for gen, p in lows) + "."
    for tail in (" Which drive reads which tape, and setup costs.", " Compatibility and setup costs.", ""):
        if len(base + tail) <= 155:
            return base + tail
    return f"LTO tape drive prices, {CURRENT_LABEL}: LTO-9 internal {BP.short_rng(g['LTO-9']['driveInternal'])}. Which drive reads which tape, and setup costs."


def build_drive_guide(current):
    path = "/why-tape/lto-tape-drive"
    g = current["generations"]
    rows = []
    for gen in ("LTO-10", "LTO-9", "LTO-8", "LTO-7", "LTO-6"):
        gg = g[gen]
        rows.append([f'<a href="/lto-tape-price-trend/{gen.lower().replace("-", "")}-price">{gen}</a>', SPECS[gen]["native"].replace(" or ", " / "),
                     esc(drive_rng(gg.get("driveInternal"))), esc(drive_rng(gg.get("driveExternal"))), SPECS[gen]["reads"]])
    l9 = g["LTO-9"]
    sections = [
        sec("Prices", "LTO tape drive prices by generation", f"""
{table(["Generation", "Native capacity", "Internal drive", "External drive", "Reads"], rows, "LTO drive prices")}
<p>New standalone drives listed at the sellers we checked on {date_text()}. Internal drives fit a 5.25-inch bay; external drives come in a desktop enclosure with their own power supply. LTO-10 drives so far ship only as full-height units.</p>
{figure("lto-drive-compatibility.svg", "Which LTO drive reads and writes which cartridge generation", "Filled squares: the drive reads and writes that generation. Half squares: read only. From LTO-8 on, drives reach back one generation, and LTO-10 drives read only LTO-10.", 960, 450)}"""),
        sec("How it works", "What an LTO tape drive is and how it works", f"""
<p>An LTO tape drive reads and writes removable LTO Ultrium cartridges. The cartridge is only a reel of half-inch tape in a plastic shell; the heads, the motors and the servo system that keeps the heads on track are all in the drive. The drive pulls the tape past its head and writes a band of parallel tracks along the whole length, then reverses and writes the next band on the way back. It reads each block back just after writing it and rewrites any block that fails.</p>
<p>Access is sequential. Streaming a large backup is fast, but finding one file means winding the tape to it, which takes tens of seconds to a couple of minutes. That is why backup software keeps a catalogue of which file sits on which cartridge, and why LTFS tapes carry their own index.</p>
{table(["Generation", "Native capacity", "Compressed (2.5:1)", "Native speed"], [[gen, SPECS[gen]["native"], SPECS[gen]["compressed"], f"{SPECS[gen]['speed']} MB/s"] for gen in ("LTO-8", "LTO-9", "LTO-10")], "LTO drive capacity and speed by generation")}
<p>Plan on native capacity: video, images and encrypted files barely compress. Older generations are in the <a href="/lto-tape-capacity">LTO capacity chart</a>.</p>"""),
        sec("Reading tapes", "Is there an LTO tape reader?", """
<p>An LTO tape reader is an LTO tape drive used for reading. You need a compatible read/write drive even if you only plan to read tapes. The cartridge generation decides which drive can read it:</p>""" + table(["Cartridge", "Compatible readers"], [[gen, esc(READ_BY[gen])] for gen in GENS], "LTO tape reader compatibility") + """
<p>For an old tape, identify its generation before shopping for hardware. Then find the original backup software and catalogue, or use <a href="/resources/ltfs">LTFS</a> if that is how it was written. Keep encryption keys with the recovery records. If this is a one-off job, ask a tape transfer or recovery service for a quote that covers your generation and format. See <a href="/resources/lto-tape-data-recovery">LTO tape data recovery</a>.</p>"""),
        sec("Budget", "Why LTO tape drives are expensive", (f"""
<p>On current tracker prices a new internal LTO-9 drive costs {drive_rng(l9.get('driveInternal'))}, about as much as {round(l9['driveInternal']['low'] / l9['cartridge']['low'])} LTO-9 cartridges at {rng(l9['cartridge'], True)} each. That split is how tape works: the cartridge is cheap removable media, and almost all the precision parts sit in the drive.</p>""" if (l9.get('driveInternal') or {}).get('low') else "") + """
<p>The drive contains the recording hardware that each removable cartridge relies on. Its head must follow narrow tracks while the tape moves through the tape path. IBM describes servo bands that keep the head aligned in its <a href="https://www.redbooks.ibm.com/redbooks/pdfs/sg248235.pdf">tape library technical guide</a>. This precision mechanism is part of the equipment you buy once and reuse across cartridges.</p>
<p>The host connection also affects the setup: SAS and Fibre Channel drives need a compatible host adapter and cabling. The <a href="https://www.hpe.com/us/en/collaterals/collateral.c04123270.html">HPE drive specifications</a> list the drive interfaces and recommended adapters. A cartridge price does not include that equipment.</p>
<p>Use the drive price table above as the starting point. Add the HBA and cables, software if a paid licence is needed, data cartridges and a cleaning cartridge. Check what the drive bundle includes before comparing quotes. Compare hardware prices with the <a href="/lto-tape-price-trend">LTO price tracker</a> and choose <a href="/best-tape-backup-software">tape backup software</a> that supports the exact drive.</p>"""),
        sec("Which generation", "Which LTO generation to buy", table(["", "LTO-8", "LTO-9", "LTO-10"], [
            ["Native capacity"] + [SPECS[x]["native"] for x in ("LTO-8", "LTO-9", "LTO-10")],
            ["Cartridge price"] + [esc(rng(g[x]["cartridge"], True)) for x in ("LTO-8", "LTO-9", "LTO-10")],
            ["Media cost per TB"] + [esc(per_tb(g[x]["cartridge"])) for x in ("LTO-8", "LTO-9", "LTO-10")],
            ["New internal drive"] + [esc(drive_rng(g[x].get("driveInternal"))) for x in ("LTO-8", "LTO-9", "LTO-10")],
            ["New external drive"] + [esc(drive_rng(g[x].get("driveExternal"))) for x in ("LTO-8", "LTO-9", "LTO-10")],
            ["Reads older tapes"] + [SPECS[x]["reads"] for x in ("LTO-8", "LTO-9", "LTO-10")],
        ], f"LTO-8 vs LTO-9 vs LTO-10, {CURRENT_LABEL} prices") + f"""
<p>Prices from the sellers we checked on {date_text()}.</p>
<ul>
<li><strong>LTO-9 for most buyers.</strong> The cheapest media per terabyte ({per_tb(l9['cartridge'])} per TB), mature half-height drives, and it reads your LTO-8 tapes.</li>
<li><strong>LTO-10 for large archives.</strong> 30 TB or 40 TB per cartridge means fewer tapes to handle, but media costs more per terabyte and the drive reads nothing older.</li>
<li><strong>LTO-8 to match an existing estate</strong> or to read LTO-7 tapes. New drives are still on sale.</li>
<li><strong>LTO-7 or LTO-6 only to read old tapes.</strong> Buy one to recover or migrate an archive, not to start one.</li>
</ul>"""),
        sec("Form factor", "Internal, external or in a library", f"""
<p><strong>Internal half-height</strong> drives are the cheapest way in if your server has a free 5.25-inch bay and airflow. <strong>External desktop</strong> drives cost more but sit next to any server or workstation. <strong>Full-height</strong> drives are faster on some generations and are mostly used in libraries. <strong>Library drives</strong> are sold as modules for a specific library and do not work standalone. If you will need more than one cartridge per backup run, look at an <a href="/lto-tape-library">LTO tape library</a> instead of a single drive.</p>
{figure("lto-drive-form-factors.svg", "Internal half-height, external desktop and library LTO tape drives", "Left to right: an internal half-height SAS drive in a 5.25-inch bay, an external desktop drive (SAS, Thunderbolt or USB), and full-height drives inside a library.")}"""),
        sec("Your setup", "Which LTO drive setup for home, office or business", """
<ul>
<li><strong>Mac or video workstation, home archive:</strong> an external Thunderbolt desktop drive with <a href="/resources/ltfs">LTFS</a> for drag-and-drop archiving. No SAS card needed.</li>
<li><strong>Scheduled server backups in a small office:</strong> a half-height SAS drive, internal or external, on a SAS HBA, with <a href="/best-tape-backup-software">tape backup software</a> that lists the exact drive model.</li>
<li><strong>Backups that span several cartridges or run unattended:</strong> an autoloader or library, whose drives are sold as modules for that library. See the <a href="/lto-tape-library">LTO tape library guide</a>.</li>
</ul>"""),
        sec("Interface", "SAS, Fibre Channel, Thunderbolt or USB", """
<ul>
<li><strong>SAS</strong> is the standard for standalone drives. The host needs a SAS HBA, not a RAID controller; external drives use SFF-8088 or, on newer models, SFF-8644 cables, so match the HBA port to the drive.</li>
<li><strong>Fibre Channel</strong> is used in libraries and SAN environments.</li>
<li><strong>Thunderbolt and USB</strong> desktop drives (MagStor, mLogic, OWC, Symply and others) wrap a SAS drive in an enclosure with a bridge. They are the easy option for Mac and video workstations.</li>
</ul>
<p>A drive also needs software: backup software that lists the drive model as supported, or LTFS for drag-and-drop use. See <a href="/resources/ltfs">LTFS explained</a>.</p>"""),
        sec("Brands", "HPE, IBM, Quantum, Dell or a desktop brand", """
<p>Current LTO drive mechanisms come from IBM, and the brands differ in firmware, enclosure, bundled software, support and warranty. Pick the brand your backup software and server vendor support, then compare the exact part number between sellers, because the same drive is often listed thousands apart.</p>"""),
        sec("Models", "LTO drive models by brand", table(["Brand and model", "Generation", "Form", "Interface", "Status"], [
            ['<a href="https://support.hpe.com/hpesc/public/api/document/c04123270" rel="nofollow noopener" target="_blank">HPE StoreEver LTO-9 Ultrium 45000</a> (BC040A internal, BC042A external)', "LTO-9", "Half-height, internal or external", "12 Gb/s SAS", "Current"],
            ["HPE StoreEver LTO-8 Ultrium 30750 (BC022A internal, BC023A external)", "LTO-8", "Half-height, internal or external", "6 Gb/s SAS", "Current"],
            ["HP LTO-6 Ultrium 6250 (EH969A internal, EH970A external)", "LTO-6", "Half-height, internal or external", "SAS", "Legacy, used market"],
            ["HP LTO-5 Ultrium 3000 SAS External (EH958B)", "LTO-5", "External", "SAS", "Legacy, used market"],
            ['<a href="https://www.ibm.com/products/stand-alone-drive" rel="nofollow noopener" target="_blank">IBM TS2290</a> (3580 H9S)', "LTO-9", "External half-height, desktop or rack shelf", "12 Gb/s SAS, two ports, plus Ethernet", "Current"],
            ["IBM TS2280 (3580 H8S)", "LTO-8", "External half-height", "6 Gb/s SAS", "Still listed"],
            ['<a href="https://www.ibm.com/products/lto-tape-drive" rel="nofollow noopener" target="_blank">IBM LTO-10 drive</a>', "LTO-10", "Full-height, inside IBM libraries only", "12 Gb/s SAS or 32 Gb/s Fibre Channel", "Current, library only"],
            ['<a href="https://www.quantum.com/en/products/tape-storage/lto-tape-drives/" rel="nofollow noopener" target="_blank">Quantum LTO Tape Drive, Half Height</a>', "LTO-7 to LTO-9", "Tabletop, internal or 1U rackmount", "12 Gb/s SAS on LTO-9", "Current"],
            ["Quantum LTO-10", "LTO-10", "Full-height, in Scalar libraries only", "Library", "Current, library only"],
            ['<a href="https://www.dell.com/support/home/en-us/product-support/product/powervault-lto9/docs" rel="nofollow noopener" target="_blank">Dell PowerVault LTO9</a>', "LTO-9", "Half-height, internal or external", "12 Gb/s SAS", "Supported; check stock with Dell"],
            ['<a href="/resources/owc-lto-tape-drives">OWC Archive Pro</a>', "LTO-7 to LTO-9", "Desktop enclosure", "Thunderbolt", "Current"],
        ], "LTO drive models by brand") + """
<p>As of December 2026 no brand sells a half-height LTO-10 drive: LTO-10 drives are full-height and mostly sold inside libraries. Older drives labelled <strong>IBM TotalStorage</strong> carry IBM's former brand name for its 3580 Ultrium drives, so check the generation on the label before buying one used. Models and part numbers come from HPE QuickSpecs and PartSurfer and from the IBM, Quantum and Dell product and support pages, checked in October 2026; prices are in the <a href="/lto-tape-price-trend">LTO price tracker</a>.</p>"""),
        sec("Rack mounting", "Rack mount kits and enclosures", """
<p>A half-height internal drive needs a 5.25-inch bay in a server, a desktop enclosure, or a rack kit. External drives can also sit on a rack shelf. The vendors' own options:</p>
""" + table(["Option", "Holds", "Note"], [
            ["HPE StoreEver 1U Generic Rack Mount Kit (BC029A)", "Up to two internal half-height SAS LTO-8 or LTO-9 drives", "No drives included; HPE lists cable P35174-B21 for it"],
            ["IBM rack mount shelf for TS2290 and TS2280", "Two external half-height drives side by side on a 19 inch shelf", "Sold as part 00NV426 through the Lenovo channel"],
            ["IBM 7226 Multimedia Enclosure", "Up to four devices in 1U, including half-height LTO drives", "Aimed at IBM Power servers"],
            ["Quantum LTO Tape Drive, Half Height, Single, 1U Rackmount", "One or two Quantum half-height drives", "Ordered as a rackmount drive model"],
        ], "LTO drive rack mount kits") + """
<p>A rack kit only holds drives; someone still loads cartridges by hand. When that becomes a chore, look at an autoloader or library, covered in <a href="/lto-tape-library">LTO tape library</a>.</p>"""),
        sec("Used drives", "Buying a used or refurbished drive", """
<p>A used drive is reasonable for reading old tapes. Ask for the head and tape-motion hours, a recent firmware version and a return period, and test it with a cartridge you can afford to lose before trusting it with an archive. Avoid drives sold as untested; a bad head can damage the tapes you put in it.</p>"""),
        sec("Before you buy", "Checklist", """
<ol>
<li>Generation: which tapes do you need to read, and which will you write?</li>
<li>Interface: does the host have a SAS HBA with the right port, or Thunderbolt?</li>
<li>Software: is the exact drive model on your backup software's compatibility list?</li>
<li>Capacity: how many cartridges per backup? More than one or two means an autoloader.</li>
<li>Cleaning cartridge and labels: see <a href="/resources/lto-cleaning-tapes-and-labels">cleaning tapes and labels</a>.</li>
</ol>"""),
        sec("After you buy", "Running backups on the drive", """
<ul>
<li><strong>Take a copy offline.</strong> Eject finished cartridges and keep one set on a shelf or at another site, out of reach of ransomware. Use WORM cartridges for records that must never be overwritten.</li>
<li><strong>Keep the keys and the catalogue apart from the drive.</strong> An encrypted tape without its key cannot be read, and a tape without its backup catalogue is slow to restore.</li>
<li><strong>Test restores.</strong> Read a sample back on a schedule, with the write-protect switch on when you restore from an old archive.</li>
<li><strong>Plan the next migration.</strong> LTO-8 and LTO-9 drives read one generation back and LTO-10 drives read none, so copy old tapes forward before the last drive that reads them fails. See <a href="/resources/lto-tape-migration">LTO tape migration</a>.</li>
</ul>
<p>Step-by-step commands for Linux, Windows, TrueNAS and Proxmox Backup Server are in <a href="/resources/how-to-back-up-to-tape">how to back up to tape</a>.</p>"""),
        more_guides(path),
    ]
    faqs = [
        ("Can I buy a read-only LTO reader?", "Choose a read/write LTO tape drive that supports your cartridge generation. Reading a tape does not require writing to it; use the cartridge write-protect switch when recovering an archive."),
        ("Why does the drive cost more than the tape?", "The drive contains the reusable recording mechanism and host interface. Each cartridge holds the removable tape. Budget for an adapter, cables and software as well as the drive."),
        ("How much does an LTO-9 tape drive cost?", f"New internal LTO-9 drives were listed at {drive_rng(l9.get('driveInternal'))} and external desktop drives at {drive_rng(l9.get('driveExternal'))} as of {date_text()}."),
        ("Which LTO drive should I buy?", "LTO-9 for most new setups: cheapest media per terabyte and it reads LTO-8. Choose LTO-10 for very large archives, and LTO-6 or LTO-7 only to read old tapes."),
        ("Can a new LTO drive read old tapes?", "Only one generation back from LTO-8 onward: LTO-9 drives read LTO-8, LTO-8 drives read LTO-7, and LTO-10 drives read only LTO-10. Drives up to LTO-7 read two generations back."),
        ("Do I need a SAS card for an LTO drive?", "Yes for internal and external SAS drives: use a SAS HBA, not a RAID controller. Thunderbolt and USB desktop drives connect directly."),
        ("Can I use an LTO drive with a Mac?", "Yes, with a Thunderbolt desktop drive or a SAS drive on a Thunderbolt-to-SAS adapter, plus LTFS or Mac backup software that supports tape."),
        ("Is it worth buying a used LTO drive?", "For reading old tapes, yes, if the seller states head hours and offers returns. For new archives, buy new: a failing drive can damage cartridges."),
        ("How does sequential access affect LTO drive restores?", f"An LTO drive streams large restores at up to {SPECS['LTO-9']['speed']} MB/s native on LTO-9, but reaching a single file means winding the tape to it, which takes tens of seconds to a couple of minutes. Backup software uses its catalogue to load the right cartridge and seek straight to the data."),
        ("Can I mount an LTO tape like a disk?", "Yes, with LTFS. Free LTFS tools for Windows, macOS and Linux format a cartridge so the operating system mounts it like a drive and you can copy files to it. For scheduled backups with a catalogue, use tape backup software instead."),
    ]
    guide_title = f"LTO Tape Drive Prices & Guide {BP.CURRENT_SHORT}: LTO-9 {BP.short_rng(l9['driveInternal'])}"
    if len(guide_title) > 60:
        guide_title = f"LTO Tape Drive Guide {BP.CURRENT_SHORT}: LTO-9 {BP.short_rng(l9['driveInternal'])}"
    if len(guide_title) > 60:
        guide_title = f"LTO Tape Drive Prices & Guide {BP.CURRENT_SHORT}"
    return article(path, guide_title,
                   drive_meta(g),
                   "LTO Tape Drive Buying Guide",
                   f"For most buyers the right LTO tape drive in 2026 is LTO-9: new internal LTO drives cost {drive_rng(l9.get('driveInternal'))}, it uses the cheapest media per terabyte and it reads LTO-8 tapes; LTO-10 suits very large archives but reads no older generation.",
                   "Drive buying guide", sections, faqs, PUBLISHED, [("Home", "/"), ("Why tape", "/why-tape"), ("LTO tape drive", path)], modified="2026-12-19")


# ---------------------------------------------------------------- libraries

def build_library(current):
    path = "/lto-tape-library"
    native_tb = float(SPECS["LTO-9"]["native"].split()[0])
    # Worked sizing example: 300 TB kept, two copies (one in the library, one offsite), LTO-9 native.
    keep_tb, spare_slots = 300, 2
    per_copy = int(-(-keep_tb // native_tb))
    tb_per_hour = SPECS["LTO-9"]["speed"] * 3600 / 1e6
    drive_hours = keep_tb / tb_per_hour
    quantum = '<a href="https://www.quantum.com/en/products/tape-storage/">model comparison</a>'
    spectra = '<a href="https://spectralogic.com/wp-content/uploads/Datasheet-Spectra-Tape-Library.pdf">Spectra</a>'
    qualstar = '<a href="https://www.qualstar.com/products">Qualstar</a>'
    sections = [
        sec("Compare equipment", "Standalone drive vs autoloader vs tape library", table(
            ["Equipment", "Cartridge slots", "Drives", "Automation", "Typical use", "LTO-9 native capacity"], [
                ['<a href="/why-tape/lto-tape-drive">Standalone LTO tape drive</a>', "One cartridge loaded; no storage magazine", "One", "Manual cartridge changes", "Attended backups or occasional archive reads", SPECS["LTO-9"]["native"] + " per loaded cartridge"],
                ["Autoloader: IBM TS2900 example", "9", "1", "Automatic cartridge loading", "Unattended backups with a single drive", f"{9 * native_tb:g} TB"],
                ["Modular library: HPE MSL3040 example", "40 to 640", "Up to 3 per module; 48 fully expanded", "Robot loads cartridges into available drives", "Growing archives and concurrent backup jobs", f"{40 * native_tb:g} to {640 * native_tb:,g} TB"],
            ], "Tape equipment comparison") + """
<p>The models are examples from vendor specifications; other products in each class differ. Capacity is cartridge slots multiplied by LTO-9 native capacity from the <a href="/lto-tape-capacity">LTO capacity chart</a>. Cleaning cartridges, mail slots and partially filled tapes reduce usable storage.</p>"""),
        sec("Inside a library", "Tape library devices: what is inside a library", """
<ul>
<li><strong>Robot.</strong> Also called the accessor or changer. It picks cartridges from their slots and loads them into a drive.</li>
<li><strong>Cartridge slots.</strong> Fixed or in removable magazines. Data cartridges, cleaning cartridges and spares all use them.</li>
<li><strong>Tape drives.</strong> The same LTO mechanisms as a <a href="/why-tape/lto-tape-drive">standalone LTO tape drive</a>, sold as modules for that library.</li>
<li><strong>Barcode reader.</strong> Reads the label on each cartridge so the library knows which tape sits in which slot. Most LTO robots read an 8-character Code 39 label, according to the <a href="https://pbs.proxmox.com/docs/tape-backup.html">Proxmox Backup Server tape documentation</a>. See <a href="/resources/lto-cleaning-tapes-and-labels">cleaning tapes and labels</a>.</li>
<li><strong>Import/export (mail) slots.</strong> Let you add or remove cartridges without opening a magazine. Backup software treats tapes in these slots as offline, so jobs do not write to them.</li>
<li><strong>Controller and management interface.</strong> The server sees the robot as a SCSI medium changer next to each tape drive: software sends move commands to the changer and data to the drives. A web interface shows the slot inventory and drive status and sets up partitions.</li>
</ul>
<p>Because the changer and the drives are separate devices, check both on your backup software's compatibility list: the library model and the drive generation inside it.</p>"""),
        sec("When you need one", "When to move from one drive to a library", """
<p>A single drive is enough while each backup fits on one cartridge and someone changes tapes. Once a job spans several cartridges, runs overnight, or you rotate tapes offsite every week, an automated changer pays for itself in staff time and missed backups.</p>
<ul>
<li><strong>Autoloader:</strong> one drive and a magazine of about 8 to 16 slots in 1U or 2U. Good for a small office or a single server.</li>
<li><strong>Small library:</strong> one or more drives and about 24 to 50 slots per module. Most models expand by stacking modules. Good for a mid-size estate or several backup streams.</li>
<li><strong>Enterprise library:</strong> hundreds to thousands of slots and dozens of drives, partitioned between applications.</li>
</ul>
<p>Any of these is an LTO tape storage library: the cartridges stay in their slots and use no power until the robot loads one. How a library fits into a complete tape storage system is in <a href="/lto-storage">LTO storage explained</a>.</p>"""),
        sec("Models", "Tape library solutions: common autoloaders and libraries", f"""
{table(["Model", "Type", "Slots (base unit)", "Newest LTO drive", "Notes"], [
            ["HPE MSL 1/8 G3", "Autoloader", "8", "LTO-9", "1U, one half-height drive"],
            ["IBM TS2900", "Autoloader", "9", "LTO-9", "1U, one half-height drive"],
            ["Quantum SuperLoader 3", "Autoloader", "16", "LTO-9", "2U, two 8-slot magazines"],
            ["HPE MSL2024 G4", "Library", "24", "LTO-9", "2U, two half-height drives, cannot be expanded"],
            ["Quantum Scalar i3", "Library", "25", "LTO-9", "3U modules, scales up"],
            ["IBM TS4300", "Library", "40", "LTO-10 in machine type 5544", "3U modules, scales up. Lenovo also sells it, and Dell sells a version as the PowerVault ML3"],
            ["HPE MSL3040", "Library", "40", "LTO-9", "3U modules, scales up"],
            ["HPE MSL6480", "Library", "80", "LTO-9", "6U modules, scales up"],
        ], "LTO autoloaders and libraries")}
<p>Slot counts are for the base unit with its standard configuration. Library drives are sold as modules for that library.</p>
<p>Most tape library solutions come from HPE, IBM, Dell, Quantum, Spectra and Qualstar. When you compare quotes, check how many slots are licensed in the base unit, whether the drives are SAS or Fibre Channel, and whether your backup software lists the exact library and firmware.</p>
<p>Open a model guide for part numbers and end-of-sale status:</p>
<ul>
<li><a href="/lto-tape-library/hpe-msl2024">HPE MSL2024</a>: which drive kits fit the 24-slot G4, and what to check on older used units.</li>
<li><a href="/lto-tape-library/hpe-msl3040">HPE MSL3040</a>: how the 40-slot base grows to 640 slots, and which base part numbers stop earlier.</li>
<li><a href="/lto-tape-library/hpe-msl4048">HPE MSL4048</a>: end of sale. Read it before you buy a used one or spare parts.</li>
<li><a href="/lto-tape-library/hpe-msl6480">HPE MSL6480</a>: the denser 6U option with 80 slots per module, compared with the MSL3040.</li>
<li><a href="/lto-tape-library/ibm-ts2900">IBM TS2900</a>: what each 3572 model number means and which models are withdrawn.</li>
<li><a href="/lto-tape-library/ibm-ts4300">IBM TS4300</a>: machine type 3555 or 5544, and the LTO-10 drive part number.</li>
</ul>
<p>Every cartridge, drive and library part number is in the <a href="/lto-part-numbers">LTO part number lookup</a>.</p>"""),
        sec("LTO-10", "LTO-10 tape libraries: which models take LTO-10 drives", table(["Library", "Cartridge slots", "LTO-10 drives", "Source"], [
            ['<a href="/lto-tape-library/ibm-ts4300">IBM TS4300</a>, machine type 5544', "40 per module, up to 640", "Full height, Fibre Channel, one per 3U module", '<a href="https://www.ibm.com/docs/en/ts4300-tape-library?topic=overview-tape-drives">IBM</a>, <a href="https://lenovopress.lenovo.com/lp2318-ibm-ts4300-tape-library-lto10">Lenovo</a>'],
            ["IBM Diamondback", "1,548 data cartridges in one rack", "Up to 14 drives, Fibre Channel or SAS", '<a href="https://www.ibm.com/downloads/documents/us-en/107a02e95b48f65f">IBM</a>'],
            ["IBM TS4500", "Up to 23,170 LTO cartridges", "Up to 128 drives of all types", '<a href="https://www.ibm.com/docs/en/ts4500-tape-library/1.12.2?topic=overview-introduction-ts4500-tape-library">IBM</a>'],
            ["Quantum Scalar i6", "Up to 800", "Full height, Fibre Channel or SAS", '<a href="https://qsupport.quantum.com/kb/flare/content/Scalar_i6/downloads/RNs/6-68531-46_RevB_Scalar_i3_i6_i6H_350G.GS131_Release_Notes.pdf">Quantum release notes</a>, ' + quantum],
            ["Quantum Scalar i7 RAPTOR", "Up to 2,016", "Up to 20 full-height drives", '<a href="https://www.quantum.com/en/products/tape-storage/scalar-i7/">Quantum i7</a>, ' + quantum],
            ["Quantum Scalar i6000", "Up to 14,100", "Up to 192 full-height drives", '<a href="https://investors.quantum.com/news-events/press-releases/detail/222/quantum-announces-lto-10-support-for-scalar-tape">Quantum announcement</a>, ' + quantum],
            ["Spectra Stack", "Up to 560", "Up to 21 full-height drives", spectra],
            ["Spectra Cube", "Up to 1,670", "Up to 16 full-height drives", spectra],
            ["Spectra T950", "Up to 10,020 in 8 frames", "Up to 120 drives", spectra],
            ["Spectra TFinity Plus", "Up to 56,400 in 45 frames", "Up to 168 drives", spectra],
            ["Overland NEOxl 40 and NEOxl 80", "Confirm with the seller", "Full-height drives sold by MagStor since April 2026", '<a href="https://magstor.com/blogs/press-room/magstor-announces-lto-10-general-availability-for-overland-neoxl-tape-libraries">MagStor</a>'],
            ["Qualstar Q40", "40 to 640", "Up to 16 full-height drives, SAS or Fibre Channel", qualstar],
            ["Qualstar Q80", "80 to 560", "Up to 21 full-height drives, SAS or Fibre Channel", qualstar],
            ["Qualstar Q1000+", "Up to 1,115 in a 48U rack", "Up to 24 full-height drives, SAS or Fibre Channel", qualstar],
        ], "Tape libraries that support LTO-10") + """
<p>HPE's current MSL libraries stop at LTO-9. HPE removed the LTO-10 rows from the MSL3040 and MSL6480 <a href="https://www.hpe.com/psnow/doc/a00026511enw">QuickSpecs</a> in September 2026. The IBM TS2900, Quantum Scalar i3 and Qualstar Q24 also stop at LTO-9.</p>
<p>Three things to check before you order:</p>
<ul>
<li><strong>Drive bays.</strong> The LTO-10 library drives these vendors list are full height. A TS4300 module takes up to three half-height LTO-9 drives but only one LTO-10 drive.</li>
<li><strong>Library version.</strong> An older library with the same name may not qualify. IBM lists LTO-10 for TS4300 machine type 5544 and not for type 3555. The exception is a 3555 bought in 2024 or 2025, which can get a full-height LTO-10 drive <a href="https://community.ibm.com/community/user/discussion/lto-10-drives-available-for-ts4300-libraries-purchased-in-2024-and-2025">by special request to IBM</a>.</li>
<li><strong>Old tapes.</strong> LTO-10 drives read only LTO-10 cartridges. Keep an LTO-9 drive in the library if you still need LTO-8 or LTO-9 tapes. See <a href="/lto-tape">which drive reads which tape</a>.</li>
</ul>"""),
        sec("Choose hardware", "How to choose an LTO tape library", """
<ul>
<li><strong>Slot count and growth.</strong> Divide retained data by native cartridge capacity, then allow room for rotation and cleaning media. Check the slots enabled in the quoted configuration and how expansion works. The MSL3040 grows by adding modules; do not assume every library uses the same licensing scheme.</li>
<li><strong>Number of drives.</strong> Slots determine how many cartridges stay online to the robot. Drives determine how many tape jobs can run at once. Plan backup and restore windows before adding drives.</li>
<li><strong>Host interface.</strong> Match SAS or Fibre Channel drive options to the host adapters and backup architecture. Check cables and supported firmware before ordering.</li>
<li><strong>Barcode reader and mail slots.</strong> Confirm the label format and how cartridges enter and leave. Import/export slots, also called I/E or mail slots, allow cartridge exchange without removing a whole magazine. Check whether enabling them reduces data slots.</li>
<li><strong>Partitions.</strong> Check whether drives and slots can be assigned to separate applications. HPE describes logical partitions for sharing the MSL3040 between hosts or backup applications.</li>
<li><strong>Rack units.</strong> Reserve rack space for the base unit and planned expansion modules. Compare a fully expanded configuration with the space available.</li>
<li><strong>Backup software.</strong> Check the library model, installed drives, host OS and connection against the vendor's compatibility list, such as the <a href="https://www-api.ibm.com/adobe/assets/urn:aaid:aem:3f5080e4-330f-42ec-b0ca-fee4b12ebc80/original/as/IVL12347.pdf">IBM tape software compatibility matrix</a>. Confirm required library or drive licences with the software supplier. Start with the <a href="/best-tape-backup-software">tape backup software guide</a>.</li>
</ul>"""),
        sec("Capacity", "How much a library holds", f"""
<p>Multiply slots by native capacity: a 40-slot library holds 720 TB on LTO-9 or 1.2 PB on 30 TB LTO-10 cartridges, before compression. Keep a few slots for cleaning cartridges and for tapes waiting to go offsite. Libraries grow by adding modules: an HPE MSL3040 starts at 40 slots and 3 half-height drives in 3U and expands to 640 slots and 48 drives in 48U, according to its <a href="https://www.hpe.com/psnow/doc/a00026511enw">QuickSpecs</a>. Cartridge prices are in the <a href="/lto-tape-price-trend">LTO price tracker</a>.</p>"""),
        sec("Sizing", "Sizing a tape library: slots and drives", f"""
<p>Size slots and drives separately: slots for the data you keep, drives for the time you have to write it. Use native capacity, because data that is already compressed gains nothing from the drive's compression. A worked example with LTO-9:</p>
<ol>
<li><strong>Cartridges per copy.</strong> {keep_tb} TB to keep, divided by {native_tb:g} TB native per LTO-9 cartridge, is {per_copy} cartridges.</li>
<li><strong>Copies.</strong> One copy stays in the library and one goes offsite: {2 * per_copy} cartridges to buy.</li>
<li><strong>Slots.</strong> The {per_copy} cartridges that stay in the library plus {spare_slots} slots for cleaning and spare tapes means at least {per_copy + spare_slots} slots.</li>
<li><strong>Drives.</strong> One LTO-9 drive writes up to {SPECS['LTO-9']['speed']} MB/s native, about {tb_per_hour:.2f} TB an hour, so writing {keep_tb} TB takes about {drive_hours:.0f} drive-hours: {drive_hours / 24:.1f} days on one drive or {drive_hours / 4:.0f} hours on four. If a job has to finish overnight, add drives.</li>
</ol>
<p>Cartridges in a connected library can still be loaded and overwritten by the backup software, so the copy that protects you from ransomware is the one exported through the mail slots and taken away. See <a href="/blog/offsite-tape-backups-still-beat-most-good-enough-plans">why offsite tape still matters</a>. For costs, use the <a href="/lto-tape-price-trend">LTO price tracker</a> and the <a href="/comparisons/tape-vs-cloud-5-year-cost">tape vs cloud 5-year cost</a>.</p>"""),
        more_guides(path),
    ]
    faqs = [
        ("What is an LTO tape library?", "A cabinet that holds many LTO cartridges in slots, one or more drives and a robot that moves cartridges between them, so backups and restores run without anyone changing tapes. Small ones are called autoloaders."),
        ("What is the difference between an autoloader and a tape library?", "An autoloader has one drive and a single magazine of about 8 to 16 slots. A library has one or more drives, more slots, and can usually be expanded with extra modules."),
        ("How many tapes does a small LTO library hold?", "Base modules typically hold 24 to 50 cartridges, which is 432 to 900 TB on LTO-9, and most can be expanded by stacking modules."),
        ("Which tape libraries support LTO-10?", "IBM TS4300 (machine type 5544), TS4500 and Diamondback; Quantum Scalar i6, i7 RAPTOR and i6000; Spectra Stack, Cube, T950 and TFinity; Qualstar Q40, Q80 and Q1000+; and Overland NEOxl 40 and 80 with MagStor drives. HPE's current MSL libraries support LTO-8 and LTO-9 only."),
        ("Do tape libraries need barcode labels?", "Yes. The library identifies each cartridge by its barcode label, so every data and cleaning cartridge needs one in the format the library expects."),
        ("Can I mix LTO generations in one library?", "Usually yes, with drives of each generation, as long as the library and your backup software support both. Each drive still only reads its supported generations."),
        ("Does adding drives increase library capacity?", "Adding drives lets more tape jobs run at once. Cartridge slots and cartridge capacity determine how much data the library holds."),
        ("How do I calculate LTO tape library capacity?", f"Multiply usable data slots by native cartridge capacity. LTO-9 is {SPECS['LTO-9']['native']} per cartridge, so the documented 40-slot base module holds up to {40 * native_tb:g} TB before allowing for cleaning media or mail slots."),
        ("Is a rack of standalone drives a tape library?", "No. Rack mounting holds the drives in place. A library also has cartridge storage and a robot that loads tapes."),
        ("What are mail slots in a tape library?", "Import/export slots, often called mail slots, let you insert or remove cartridges without opening a magazine. Backup software treats tapes in them as offline, so it does not write to them. Some small libraries have no mail slot visible to software, and a normal slot is set aside as the export slot instead."),
        ("How many tape drives does a library need?", f"Enough to finish the writes in your backup window. One LTO-9 drive writes about {tb_per_hour:.2f} TB an hour native, so {keep_tb} TB takes about {drive_hours:.0f} drive-hours. Adding drives does not add capacity; it lets jobs run in parallel."),
        ("Do tape libraries protect against ransomware?", "Only the cartridges that leave the library. Tapes in its slots can be loaded and overwritten by compromised backup software. Exported cartridges stored on a shelf or offsite are offline, and WORM cartridges cannot be overwritten at all."),
    ]
    return article(path, "LTO Tape Libraries Compared: Models, Slots, LTO-10 Support",
                   "Compare LTO tape libraries and autoloaders by slots and drives, see which models take LTO-10, and work out how many slots and drives you need.",
                   "LTO Tape Library: Equipment and Buying Guide",
                   "An LTO tape library stores cartridges in slots and loads them into its drives with a robot. An autoloader has one drive and about 8 to 16 slots; a library has one or more drives and about 24 or more slots. IBM, Quantum, Spectra and Qualstar sell libraries that take LTO-10 drives, while HPE's current MSL libraries stop at LTO-9.",
                   "Library guide", sections, faqs, PUBLISHED, [("Home", "/"), ("LTO tape", "/lto-tape"), ("LTO tape library", path)], modified="2027-02-12")


# ---------------------------------------------------------------- LTFS

def build_ltfs(current):
    path = "/resources/ltfs"
    ibm = '<a href="https://www.ibm.com/docs/en/storage-archive-sde/2.4.8?topic=planning-system-requirements">IBM Storage Archive Single Drive Edition</a>'
    quantum = '<a href="https://www.quantum.com/en/service-support/downloads-and-firmware/ltfs/">Quantum LTFS</a>'
    ref = '<a href="https://github.com/LinearTapeFileSystem/ltfs">LTFS reference implementation</a>'
    canister = '<a href="https://hedge.co/products/canister">Canister</a>'
    yoyotta = '<a href="https://www.yoyotta.com/">YoYotta</a>'
    sections = [
        sec("What it is", "What LTFS does", """
<p>LTFS (Linear Tape File System) formats an LTO cartridge from LTO-5 onward into two partitions: one holds the file index and the other holds file data. Mount the tape and it appears as a drive or folder. Files can be exchanged between compatible LTFS systems without the original backup application's catalogue.</p>
<p>That self-describing format is why LTFS is the standard for exchanging tapes between companies, especially in film, TV and post-production.</p>
<p>The file system does not remove hardware compatibility limits. Your drive must still read the cartridge generation. See the <a href="/why-tape/lto-tape-drive">LTO tape drive guide</a>.</p>"""),
        sec("Software", "Which LTFS software to download", f"""
<p>Start with the brand of your drive, then look up your operating system. The brand decides more than the system does, because each vendor supports its own drives.</p>
{table(["Drive brand", "Windows", "macOS", "Linux"], [
            ["IBM", f"{ibm}, free", f"IBM's requirements do not list macOS. {canister} or {yoyotta}, both paid", f"{ibm}, free"],
            ["HPE", "No current download that lists HPE drives. Use a Linux or macOS machine", f"{canister} or {yoyotta}, both paid", f"{ref}, free, for LTO-5 to LTO-9"],
            ["Quantum", f"Quantum support has ended. {canister}, paid, lists Model C drives from LTO-7 to LTO-9", f"{quantum}, free", f"{quantum}, free"],
        ], "LTFS software by drive brand and operating system")}
<p><strong>HPE StoreOpen is gone.</strong> HPE <a href="https://support.hpe.com/hpesc/public/docDisplay?docId=sd00001247en_us&amp;page=GUID-D7147C7F-2016-0901-084D-0000000005B5.html&amp;docLocale=en_US">discontinued it on 31 July 2026</a> and removed the download. Tapes written with StoreOpen are LTFS tapes, so another LTFS tool that supports your drive can mount them.</p>"""),
        sec("Versions and cost", "Current versions, supported systems and cost", table(["Software", "Latest version", "Drives and systems listed", "Cost and licence"], [
            [ibm, '<a href="https://github.com/LinearTapeFileSystem/ltfs/releases">2.4.9.1</a>, November 2026', "IBM LTO-5 to LTO-10. Windows 11, Windows Server 2022 and 2025, Red Hat Enterprise Linux 8.10, 9.4, 9.6 and 9.7", "No charge. Download from IBM Fix Central with an IBM account"],
            [quantum, "2.4.6.1, June 2024", "Quantum LTO-6 Model C and later, IBM LTO-6 to LTO-9. Red Hat 7, 8 and 9, SUSE 12, macOS", "Free download"],
            [ref, '<a href="https://github.com/LinearTapeFileSystem/ltfs/releases">2.4.9.1</a>, November 2026', "IBM and HP LTO-5 to LTO-9, Quantum half-height LTO-5 to LTO-9. Linux, macOS, FreeBSD and NetBSD", "Free, open source under a BSD licence. Source code only, so you compile it"],
            [canister, '<a href="https://docs.hedge.video/canister/releases">26.3 for macOS</a>, October 2026; 26.2 for Windows, November 2026', 'macOS: IBM LTO-5 to LTO-10, HP and Quantum LTO-5 to LTO-9. Windows: IBM LTO-5 to LTO-10, Quantum Model C LTO-7 to LTO-9. <a href="https://docs.hedge.video/canister/requirements">Requirements</a>', ("From $399. " if BP.MKT.is_us else "") + "One-time licence with a year of updates, 10-day trial"],
            [yoyotta, "Version 4", "LTO-5 to LTO-10. macOS only", "12-month licences"],
        ], "LTFS software versions, drives and cost") + """
<p>IBM's system list comes from its requirements page for version 2.4.8. Check the exact drive model, interface and system release on the vendor page before you install.</p>
<p>Avoid open-source builds older than 2.4.9.0. That release <a href="https://github.com/LinearTapeFileSystem/ltfs/releases">fixed data loss on Linux</a> for writes larger than the tape block size.</p>
<p>On a Mac, check macFUSE before you upgrade macOS. YoYotta <a href="https://yoyotta.com/v3.html">warns</a> that the vendor LTFS packages may not install with recent macFUSE versions, and that older macFUSE versions do not install on macOS 26 or 27.</p>"""),
        sec("Setup", "How to set up LTFS", """
<ol>
<li><strong>Install the supported software.</strong> Connect a compatible drive. Install the vendor's required driver, LTFS package and file-system dependencies for your OS.</li>
<li><strong>Identify the drive and cartridge.</strong> On Linux, the reference implementation lists devices with <code>ltfs -o device_list</code>. Confirm the selected device before formatting.</li>
<li><strong>Format a blank or expendable cartridge.</strong> The Linux command is <code>mkltfs</code>. Formatting prepares the tape for LTFS, so copy off anything you need first.</li>
<li><strong>Mount it.</strong> Use <code>ltfs</code> with the drive device and a mount directory, or the vendor tool's mount action. An already formatted LTFS tape needs mounting, not another format.</li>
<li><strong>Copy files.</strong> Copy into the mounted directory or volume. Keep the source copy until you have read back and checked the tape copy.</li>
<li><strong>Unmount, then eject.</strong> Unmount writes the current index and closes the tape. Wait for LTFS to finish before removing the cartridge or powering off the drive.</li>
</ol>
<p>Command options depend on the installed tool. Follow the <a href="https://github.com/LinearTapeFileSystem/ltfs#how-to-use-the-ltfs-quick-start">official LTFS reference quick start</a> for Linux examples, or the vendor's GUI instructions. For a full backup with a restore test, see <a href="/resources/how-to-back-up-to-tape">how to back up a server to LTO tape</a>.</p>"""),
        sec("Limits", "LTFS limits to plan for", """
<ul>
<li><strong>Sequential access.</strong> The drive must wind to the file's location. Frequent seeks interrupt streaming.</li>
<li><strong>No in-place file edits.</strong> Changed file data is appended rather than overwriting the old blocks. Deleting a file removes its entry but does not reclaim the tape space.</li>
<li><strong>Small files.</strong> Large collections of small files can read slowly. Group related small files into archives when that fits the restore workflow. IBM asks for <a href="https://www.ibm.com/docs/en/storage-archive-sde/2.4.8?topic=planning-system-requirements">1 GB of free memory per million files</a> on the tape.</li>
<li><strong>WORM cartridges.</strong> IBM's LTFS software does not support them.</li>
<li><strong>Index updates.</strong> Unmount writes the current metadata. Interrupting the drive before unmount completes risks an incomplete or inconsistent view of the tape.</li>
<li><strong>Backup jobs.</strong> LTFS alone does not provide a backup schedule or retention policy. Use <a href="/best-tape-backup-software">tape backup software</a> if those are requirements.</li>
</ul>
<p>The <a href="https://msstconference.org/MSST-history/2010/Papers/MSST/Pease.pdf">IBM LTFS design paper</a> explains appended data, and <a href="https://www.overlandtandberg.com/products/neo-tape/lto-software/ltfs-archive/">Overland-Tandberg's LTFS guidance</a> discusses small-file workloads.</p>"""),
        sec("Compatibility", "LTFS versions and drives", """
<p>LTFS works on LTO-5 and every later generation, as long as the software lists your drive. IBM Storage Archive, Canister and YoYotta list LTO-10; Quantum LTFS and the open-source driver list stop at LTO-9. Newer LTFS versions read tapes written by older ones, but an old tool may refuse a tape formatted with a newer index version, so use the same or a newer version when exchanging tapes. The drive must still read the cartridge generation; see the <a href="/lto-tape-capacity">LTO capacity chart</a> for compatibility.</p>"""),
        more_guides(path),
    ]
    faqs = [
        ("What is LTFS?", "LTFS means Linear Tape File System. It stores a file index on the cartridge so compatible software can mount the tape and access named files."),
        ("Is LTFS software free?", "Often, yes. IBM and Quantum offer free LTFS downloads for the drives they support, and the LTFS reference implementation is open source. Canister and YoYotta are paid applications."),
        ("Which LTFS software works on Windows?", "IBM Storage Archive Single Drive Edition is free and supports IBM LTO-5 to LTO-10 drives on Windows 11 and Windows Server 2022 and 2025. Canister is a paid option for IBM drives and newer Quantum drives. HPE and Quantum no longer offer supported LTFS software for Windows."),
        ("Can I still download HPE StoreOpen?", "No. HPE discontinued StoreOpen on 31 July 2026 and it is no longer available for download. On Linux, the open-source LTFS reference implementation lists HP LTO-5 to LTO-9 drives. On a Mac, Canister and YoYotta are paid options."),
        ("Do I need to format an LTFS tape each time?", "No. Format a cartridge when preparing it for LTFS. Mount an existing compatible LTFS tape to read it. Reformatting is not a step in normal file recovery."),
        ("Can I edit files on an LTFS tape?", "Changed data is appended rather than edited in place. Deleted files disappear from the directory, but their old blocks still occupy tape space until the cartridge is reformatted."),
        ("Can LTFS read a tape made by backup software?", "Only if it was written in LTFS format. A tape in a backup application's own format needs software that understands that format."),
    ]
    return article(path, "LTFS Software: Downloads for Windows, macOS and Linux",
                   "Which LTFS software to download for IBM, HPE and Quantum drives on Windows, macOS and Linux, with current versions, cost and setup steps.",
                   "LTFS Software and Setup Guide",
                   "LTFS, the Linear Tape File System, lets an LTO tape mount like a disk so you can copy files by name. Choose LTFS software by drive brand first: IBM and Quantum offer free downloads for their drives, HPE discontinued StoreOpen in July 2026, and an open-source version runs on Linux.",
                   "LTFS guide", sections, faqs, PUBLISHED, [("Home", "/"), ("Resources", "/resources"), ("LTFS", path)], modified="2027-02-09")


# ---------------------------------------------------------------- data recovery

def build_recovery(current):
    path = "/resources/lto-tape-data-recovery"
    rows = [[x, SPECS[x]["native"], ", ".join(d for d in SPECS if x in _readable_by(d))] for x in list(SPECS)[1:]]
    sections = [
        sec("Before you start", "LTO tape data recovery triage checklist", """
<p>Write down six facts before the cartridge goes near a drive. They decide whether you need a drive, the original software or a lab.</p>
<ol>
<li><strong>Generation:</strong> printed on the cartridge and in the last two characters of the barcode label.</li>
<li><strong>Symptom:</strong> will not load, medium errors, missing files, stops halfway, or rattles.</li>
<li><strong>What wrote it:</strong> backup software (which product and version), LTFS, or tar.</li>
<li><strong>Encryption:</strong> was the drive or the software encrypting, and where is the key?</li>
<li><strong>One tape or a set:</strong> backups often span several cartridges, and a restore may need all of them.</li>
<li><strong>Physical state:</strong> cracks, water, heat, creased tape, a loose leader pin, or a drop. Any of these means no drive: go to a lab.</li>
</ol>"""),
        sec("Step 1", "Find a drive that can read the tape", f"""
<p>The generation is printed on the cartridge and in the last two characters of the barcode label (L5 for LTO-5, L6 for LTO-6 and so on). Then find a drive that reads it:</p>
{table(["Cartridge", "Native capacity", "Drives that read it"], rows, "Which drive reads which LTO tape")}
<p>LTO-2 to LTO-5 drives are now only sold used. Buy from a seller who states head hours and offers returns, and test the drive with a cartridge you do not need.</p>"""),
        sec("Step 2", "Find out what wrote the tape", """
<p>A drive returns raw blocks; the software that wrote them decides how you get files back.</p>
<ul>
<li><strong>LTFS:</strong> mount it with any LTFS tool and copy the files. See <a href="/resources/ltfs">LTFS explained</a>.</li>
<li><strong>tar or other Unix tools:</strong> read it back with the same tool on Linux.</li>
<li><strong>Backup software</strong> (Backup Exec, NetBackup, Commvault, ArcServe, Retrospect, Veeam, Spectrum Protect and others): you need that product, ideally the same or a newer version. If the catalogue is gone, most products can rebuild it by reading the tape, often called inventory and catalogue or import.</li>
</ul>
<p>The first blocks of the tape usually name the format; a recovery lab or the software vendor can tell you what wrote it.</p>"""),
        sec("Encryption", "Encrypted tapes", """
<p>Drives from LTO-4 onward can encrypt with AES-256. If a tape was encrypted by the drive or the backup software, it cannot be read without the key, and no lab can recover it without one. Look for the key in the backup software, the library's key manager or your key management server before anything else.</p>"""),
        sec("Damaged tapes", "When to stop and call a lab", """
<p>Stop retrying and send the cartridge to a data recovery lab if the tape is snapped, creased or wet, the leader pin is detached, the cartridge rattles or was dropped, or the drive reports a medium error repeatedly. Every extra attempt in a drive can stretch the tape or damage the head. Labs can splice tape, replace the cartridge shell and read past bad sections, and they charge by the cartridge and the work involved, so ask for a quote and a no-recovery, no-fee policy.</p>"""),
        sec("Physical or logical", "Physical vs logical LTO tape problems", table(["Problem", "Type", "What to do"], [
            ["Snapped or creased tape", "Physical", "Do not load it again. A lab can splice the tape and read it."],
            ["Detached leader pin", "Physical", "Do not force it into a drive or reattach the pin yourself. Send it to a lab."],
            ["Water or heat damage", "Physical", "Keep it dry and do not load it. Ask a lab for an assessment."],
            ["Mould on the tape or shell", "Physical", "Do not load it in a working drive. Send it to a lab."],
            ["Missing catalogue", "Logical", "Install the same or a newer version of the backup software and run its inventory, catalogue or import job on the tape."],
            ["Unknown format", "Logical", "The first blocks usually name the format; ask the software vendor or a lab to identify it before writing anything."],
            ["LTFS tape will not mount", "Logical", 'Try another <a href="/resources/ltfs">LTFS</a> tool; if it still fails, stop and ask a lab.'],
            ["Overwritten data", "Logical", "Stop writing to the cartridge at once. Backup software and LTFS tools cannot read overwritten data."],
        ], "Physical and logical LTO tape problems") + """
<p>Physical problems get worse with every retry in a drive. Logical problems are usually solved in software once you have a healthy drive and the right product.</p>"""),
        sec("Verify", "Check what you recovered", """
<ul>
<li><strong>Leave the original alone.</strong> Keep the write-protect switch on and keep the cartridge until the recovered data has been checked and copied twice.</li>
<li><strong>Compare counts and sizes</strong> of the restored files with the backup catalogue or any saved file list.</li>
<li><strong>Compare checksums</strong> where the backup software or archive tool stored them.</li>
<li><strong>Open a sample</strong> of files from different folders and dates, including large and old ones.</li>
</ul>"""),
        sec("Then migrate", "Copy it to current media", """
<p>Once the data is back, copy it to current media and verify it, so you are not in the same position again in five years. See <a href="/resources/lto-tape-migration">LTO tape migration</a>.</p>"""),
        more_guides(path),
    ]
    faqs = [
        ("How do I read an old LTO tape?", "Find a drive of the same generation or one or two generations newer (see the table), connect it with a SAS HBA, and read the tape with the software that wrote it, or with an LTFS tool if it was written with LTFS."),
        ("Can an LTO-8 drive read LTO-6 tapes?", "No. LTO-8 drives read only LTO-7 and LTO-8. An LTO-6 tape needs an LTO-6 or LTO-7 drive."),
        ("What if I no longer have the backup software?", "Install the same or a newer version of that product and rebuild its catalogue from the tape. A recovery lab can also read most backup formats."),
        ("Can data be recovered from an encrypted LTO tape without the key?", "No. LTO drive encryption uses AES-256, and without the key the data cannot be read."),
        ("Can a broken LTO tape be recovered?", "Often, by a lab: snapped or damaged tape can be spliced and the cartridge shell replaced. Stop using it in a drive as soon as you see physical damage."),
        ("Can an LTO-9 drive read LTO-7 tapes?", "No. LTO-9 drives read only LTO-8 and LTO-9. An LTO-7 tape needs an LTO-7 or LTO-8 drive, so check the table above before buying hardware for an old archive."),
        ("How do I check files recovered from an LTO tape?", "Compare file counts and sizes with the backup catalogue or a saved file list, compare checksums where the software stored them, and open a sample of files. Keep the original cartridge write-protected until the checks pass."),
    ]
    return article(path, "LTO Tape Data Recovery: Read Old LTO-2 to LTO-8",
                   "How to recover data from old LTO tapes: which drive reads which generation, backup software formats, encrypted tapes, and when to use a recovery lab.",
                   "LTO Tape Data Recovery",
                   "To recover data from an old LTO tape, find a drive that reads its generation (LTO-8 and LTO-9 read one generation back, LTO-10 reads only LTO-10), then read it with the software that wrote it or an LTFS tool; encrypted tapes need their key, and physically damaged tapes belong in a lab.",
                   "Recovery guide", sections, faqs, PUBLISHED, [("Home", "/"), ("Resources", "/resources"), ("LTO tape data recovery", path)], modified="2026-12-19")


def _readable_by(drive):
    """Generations a drive of this generation reads, as a list."""
    names = list(SPECS)
    i = names.index(drive)
    back = 2 if i < names.index("LTO-8") else (1 if drive != "LTO-10" else 0)
    return names[max(0, i - back):i + 1]


# ---------------------------------------------------------------- lifespan

def build_lifespan(current):
    path = "/why-tape/lto-tape-lifespan"
    sections = [
        sec("The 30-year figure", "Where the 30 years comes from", """
<p>The 30 years is a storage rating for a cartridge kept cool, dry and unused on a shelf. IBM's LTO-8 announcement defines it as <a href="https://www.ibm.com/docs/en/announcement_archive/ENUS117-098/ENUS117-098.PDF">at least 30 years with less than 5% loss in demagnetization</a>, at 16 to 25 °C and 20 to 50% relative humidity. Quantum's <a href="https://www.quantum.com/hubfs/Website%20Files/Product%20Detail/lto-media/quantum-media_care_guide.pdf">media care guide</a> says up to 30 years under similar conditions.</p>
<p>It is a rating, so it does not promise that a tape will still work in year 30 or that a drive will exist to read it. A cartridge kept in a hot car or a damp basement will not last that long.</p>"""),
        sec("Storage conditions", "How to store LTO tapes", table(["Cartridge", "Recommended storage temperature", "Relative humidity"], [
            ["LTO-5 to LTO-8", "16 to 25 °C", "20 to 50%"],
            ["LTO-9 and LTO-10 (30 TB)", "15 to 25 °C", "20 to 50%"],
            ["LTO-10 (40 TB)", "15 to 35 °C", "20 to 80%, with the upper limit only at 15 to 25 °C"],
        ], "Recommended storage conditions for LTO cartridges") + """
<p>These are Fujifilm's <a href="https://www.fujifilm.com/ie/en/business/data-management/datastorage/ltotape/specifications">cartridge specifications</a> and its <a href="https://asset.fujifilm.com/www/us/files/2026-04/f504b921d82ca915758da2ea1b660c81/FNAC-DSS_LTO-10_40_TB_Tape_Spec_Sheet-02.2026.pdf">40 TB data sheet</a>. The LTO-5 to LTO-8 figures are for long-term storage. Warmer or damper rooms are for short periods: Quantum allows LTO-9 tapes at 15 to 35 °C and 20 to 80% humidity for <a href="https://qsupport.quantum.com/kb/flare/Content/lto/PDF/6-68132-04_RevA_Quantum%20LTO9_User_Guide.pdf">less than six months</a>.</p>
<ul>
<li><strong>Acclimatise before use:</strong> IBM asks for <a href="https://www.ibm.com/docs/en/storage-deep-archive/1.2.0?topic=media-environmental-shipping-specifications-lto-tape-cartridges">24 hours</a> in the room with the drive if cartridges come from a colder or warmer place.</li>
<li><strong>Keep them in their cases,</strong> upright, away from dust, direct sunlight and strong magnetic fields.</li>
<li><strong>Keep them out of the heat.</strong> IBM warns that a tape exposed to more than 52 °C <a href="https://www.ibm.com/support/pages/system/files/inline-files/ibm_lto_drives.pdf">may be permanently damaged</a>.</li>
<li><strong>Do not drop them.</strong> A dropped cartridge can lose its leader pin or shift the reel; test it before trusting it.</li>
</ul>
<p>Cases, cabinets, racks and offsite rotation are covered in <a href="/resources/how-to-store-lto-tapes">how to store LTO tapes</a>.</p>"""),
        sec("Wear", "Loads and full-file passes", table(["Use rating", "What it counts", "IBM", "Quantum"], [
            ["Load/unload cycles", "Each time a cartridge is loaded into a drive and unloaded again", "20,000", "20,000 for LTO-8 and LTO-9"],
            ["Full-file passes", "Reading or writing the whole length of the tape", "300", "200 to 364"],
        ], "LTO cartridge use ratings") + """
<p>These are two separate wear limits, and neither is the same as the 30-year shelf rating. IBM's figures are from its <a href="https://asset.fujifilm.com/master/americas/files/2020-03/98c5c729dab34b0bb1fc6a2fa149c74b/IBM_Defining_the_Future_of_Tape.pdf">media quality specification</a> for LTO generation 3 and later. Quantum's are from its <a href="https://qsupport.quantum.com/kb/flare/Content/lto/PDF/6-68132-04_RevA_Quantum%20LTO9_User_Guide.pdf">LTO-9 user guide</a> and media care guide, which says the number of passes depends on the drive's condition, the room and handling.</p>
<p>An archive tape that is written once and read occasionally will never get near these limits. A tape rewritten in full every week reaches 300 passes in under six years, so replace tapes in heavy rotation on a schedule.</p>"""),
        sec("The real limit", "Drives run out before tapes do", f"""
<p>The tape usually outlives the drives that can read it. LTO-8 and LTO-9 drives read only one generation back, LTO-10 drives read only LTO-10, and new drives for older generations disappear within a few years. A perfectly preserved LTO-5 tape is useless without a working LTO-5, LTO-6 or LTO-7 drive.</p>
<p>So the practical lifespan of an archive is set by your migration plan: copy to current media every two or three generations, and keep at least one working drive for every generation still on your shelves. See <a href="/resources/lto-tape-migration">LTO tape migration</a>.</p>"""),
        sec("Compared", "Tape vs hard drive lifespan", """
<p>Hard drives are usually replaced after 4 to 6 years in service, and a drive left unpowered on a shelf for years is not designed for archival storage. Tape is designed to sit unpowered. See <a href="/why-tape/lto-vs-hdd">LTO vs HDD</a>.</p>"""),
        sec("Verification", "A practical archive verification schedule", table(["When", "Suggested check", "Record"], [
            ["After writing or migrating", "Read back the copy and compare checksums with the source. Try restoring files with the intended recovery software.", "Cartridge ID, format, verification result and date."],
            ["Each year", "Check storage conditions and inventory. Read a rotating sample of cartridges and compare checksums; include each generation still stored.", "Read errors, checksum results and the next sample to check."],
            ["After a drive or software change", "Restore from an existing cartridge before retiring the old setup.", "Working drive model, software version and required keys."],
            ["After errors or handling damage", "Investigate promptly and make a verified replacement copy if the tape can be read safely.", "Affected cartridge and replacement copy location."],
        ], "Suggested LTO verification schedule") + """
<p>This is a starting schedule, not a vendor requirement. Check more often for tapes in daily use. Backup software can run tape verification jobs on a schedule. Commands for a restore test are in <a href="/resources/how-to-back-up-to-tape">how to back up a server to LTO tape</a>.</p>"""),
        more_guides(path),
    ]
    faqs = [
        ("How long do LTO tapes last?", "Up to 30 years on a shelf, at 16 to 25 °C and 20 to 50% relative humidity. Drives that can read the tape usually disappear sooner, so migrate every two or three generations."),
        ("What is the shelf life of LTO-9 tape?", "30 years in archival conditions, which Quantum gives as 15 to 25 °C and 20 to 50% relative humidity. The cartridge is rated for 20,000 load and unload cycles."),
        ("Does LTO tape degrade if not used?", "Slowly, and much more slowly than a hard drive left unpowered, as long as it is stored cool, dry and stable. Read samples back periodically to check."),
        ("Should I rewind or re-tension LTO tapes?", "No routine re-tensioning is needed for LTO. Store cartridges properly and let the drive handle tension when it reads them."),
        ("Does a 30-year shelf life mean 30 years of daily backups?", "No. The 30-year figure is for storage. Use wears a cartridge separately: IBM's media specification lists 20,000 load and unload cycles and 300 full-file passes, and Quantum gives 200 to 364 passes."),
        ("How often should I check stored LTO tapes?", "Read back every tape after writing it, read a rotating sample each year, and test a restore whenever you change drives or software."),
    ]
    return article(path, "LTO Tape Lifespan: How Long Do LTO Tapes Last?",
                   "LTO tape lifespan is up to 30 years in cool, dry storage. See storage limits by generation, load and pass ratings, and why drives run out first.",
                   "How Long Do LTO Tapes Last?",
                   "LTO tapes last up to 30 years in storage at 16 to 25 °C and 20 to 50% humidity. In use, a cartridge is rated for 20,000 loads and roughly 200 to 364 full passes. The drives usually run out first, so plan to copy an archive to newer tape every two or three generations.",
                   "Lifespan guide", sections, faqs, PUBLISHED, [("Home", "/"), ("Why tape", "/why-tape"), ("LTO tape lifespan", path)], modified="2027-02-19")


# ---------------------------------------------------------------- cleaning and labels

def build_supplies(current):
    path = "/resources/lto-cleaning-tapes-and-labels"
    sections = [
        sec("Cleaning", "LTO cleaning cartridges", """
<p>One universal LTO cleaning cartridge works in drives of every generation. It is rated for up to 50 cleanings, fewer in some drives, and the drive refuses it once it is used up.</p>
<p>Clean only when the drive asks for it. LTO drives signal when cleaning is needed and libraries can clean automatically; cleaning on a fixed schedule just wears the head. If a drive asks for cleaning very often, suspect a bad cartridge or a failing head.</p>"""),
        sec("Labels", "Barcode labels", """
<p>Libraries and autoloaders identify cartridges by barcode. The standard LTO label has six characters you choose, then a two-character media code: for example 000001L9 is an LTO-9 data cartridge and 000001L8 an LTO-8 one. WORM cartridges use their own codes (LZ for LTO-9 WORM, LY for LTO-8 WORM), and cleaning cartridges start with CLN.</p>
<p>Buy labels printed for your generation, keep the numbers unique across the whole library, and never put a label over the cartridge's write-protect switch or edges.</p>"""),
        sec("Cases and transport", "Cases for storage and offsite copies", """
<p>Keep each cartridge in its jewel case on a shelf, and use padded turtle-style cases for 5, 10 or 20 cartridges when moving tapes offsite. Avoid loose cartridges in a box: drops and dust are the most common causes of handling damage. Storage conditions, cabinets and racks are in <a href="/resources/how-to-store-lto-tapes">how to store LTO tapes</a>.</p>"""),
        sec("Disposal", "Destroying old tapes", """
<p>Erasing or overwriting a tape takes as long as filling it. For tapes with sensitive data, use a tape shredder or a destruction service that issues a certificate. Degaussing needs a degausser rated for high-coercivity barium ferrite media, and it also erases the servo tracks, so the cartridge cannot be reused afterwards.</p>"""),
        more_guides(path),
    ]
    faqs = [
        ("How many times can an LTO cleaning tape be used?", "Up to 50 times, fewer in some drives. The cartridge records its uses and the drive rejects it when it is used up."),
        ("How often should I clean an LTO drive?", "Only when the drive or library asks for it. Scheduled cleaning wears the head without benefit."),
        ("What does L9 mean on an LTO label?", "It is the media code for an LTO-9 data cartridge. L8 is LTO-8, L7 is LTO-7, and WORM cartridges use different codes such as LZ for LTO-9 WORM."),
        ("How do I safely destroy LTO tapes?", "Shred them or use a destruction service with a certificate. Degaussing works only with a degausser rated for the media, and the cartridge cannot be reused afterwards."),
    ]
    return article(path, "LTO Cleaning Tapes, Barcode Labels and Cases",
                   "LTO cleaning cartridges (how many uses, when to clean), barcode label codes like L9 and LZ, cases for offsite tapes, and how to destroy old tapes.",
                   "LTO Cleaning Tapes, Labels and Handling",
                   "A universal LTO cleaning cartridge works in every generation and lasts up to 50 cleanings, but clean only when the drive asks; library barcode labels end in a media code such as L9 for LTO-9 data or LZ for LTO-9 WORM.",
                   "Supplies guide", sections, faqs, PUBLISHED, [("Home", "/"), ("Resources", "/resources"), ("Cleaning tapes and labels", path)])


# ---------------------------------------------------------------- news

def build_news(current):
    path = "/lto-tape-news"
    with open(os.path.join(ROOT, "data", "news.json"), encoding="utf-8") as f:
        news = json.load(f)
    g = current["generations"]
    l9, l10 = g["LTO-9"], g["LTO-10"]
    where = "" if BP.MKT.is_us else f" in {BP.MKT.country}"
    items = "".join(f'<article class="faq-card"><h3>{esc(n["headline"])}</h3><p>{esc(n["summary"])}</p><p class="updated-note">{esc(n["source"])}, {esc(n["date"])}. <a href="{esc(n["url"])}" rel="nofollow noopener">Source</a></p></article>' for n in news["items"])
    sections = [
        sec("Prices", f"LTO prices in {CURRENT_LABEL}", f"""
<p>LTO-9 cartridges cost {rng(l9['cartridge'], True)}{where} ({per_tb(l9['cartridge'])} per TB) and 30 TB LTO-10 cartridges {rng(l10['cartridge'], True)}, checked on {date_text()}. Media prices have been broadly flat through 2026, while hard drive prices rose sharply. Every listing is in the <a href="/lto-tape-price-trend">LTO price tracker</a>, and earlier months in the <a href="/lto-tape-price-trend/history">price history</a>. Capacity shipped each year since 2014 is on the <a href="/resources/tape-storage-market">tape storage market</a> page.</p>"""),
        f'<section class="section-card"><p class="eyebrow">News</p><h2>{esc(news["title"])}</h2></section><section class="faq-grid" aria-label="LTO tape news">{items}</section>',
        more_guides(path),
    ]
    faqs = [
        ("Are LTO tape shipments growing?", "Yes again in 2026. The LTO Program reported 160.3 EB shipped in 2025, down 9% from the 2024 record, and a 57% rise in the first quarter of 2026."),
        ("Is there a 40 TB LTO-10 tape?", "Yes. 40 TB LTO-10 cartridges from Fujifilm and IBM began shipping in 2026 and work in existing LTO-10 drives."),
        ("Are half-height LTO-10 drives available?", "Not as of December 2026. IBM and Quantum sell LTO-10 drives as full-height units inside their libraries, and HPE's current drive line covers LTO-8 and LTO-9."),
    ]
    return article(path, f"LTO Tape Storage News: {news['month']} | TapeBackup",
                   f"LTO tape storage news for {news['month']}: 40 TB LTO-10 cartridge prices, LTO-10 drives, shipments, library and archive news, and current LTO prices.",
                   f"LTO Tape Storage News, {news['month']}",
                   news["answer"], "News roundup", sections, faqs, PUBLISHED, [("Home", "/"), ("LTO tape news", path)])


def build_all(current):
    return [build_pillar(current), build_capacity(current), build_drive_guide(current), build_library(current), build_ltfs(current),
            build_recovery(current), build_lifespan(current), build_supplies(current), build_news(current)]
