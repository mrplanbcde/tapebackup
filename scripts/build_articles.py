"""Hand-written article pages that answer searches no existing page covered.

Each entry supplies its own body HTML; the shared shell adds head, nav and footer.
Numbers come from data/prices-2026-09.json and data/price-history.json (via
build_prices) or from a cited source, so a price refresh updates them too.
"""

import csv
import json
import os

import build_prices as BP
from markets import PRICE_MONTH
from build_prices import CURRENT_LABEL, cheapest_per_tb, date_text, load, money, money0, per_tb, per_tb0, rng, short_rng
from site_shell import ROOT, SITE, breadcrumb_ld, disclosure, esc, faq_html, faq_ld, hubspot_cta, page, write

TODAY_ISO = "2026-09-20"


def sec(eyebrow, heading, body, anchor=None):
    a = f' id="{anchor}"' if anchor else ""
    return f'<section class="section-card"{a}><p class="eyebrow">{esc(eyebrow)}</p><h2>{esc(heading)}</h2>{body}</section>'


def table(headers, rows, label):
    th = "".join(f"<th>{esc(h)}</th>" for h in headers)
    tb = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="table-wrap"><table class="price-table" aria-label="{esc(label)}"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>'


def article(path, title, desc, h1, answer, eyebrow, sections, faqs, published, crumbs, modified=None, lead=""):
    body = f"""<section class="hero"><div class="container"><div class="hero-copy" style="max-width:900px">
<p class="eyebrow">{esc(eyebrow)}</p><h1 style="max-width:none">{esc(h1)}</h1>
<p><strong>{esc(answer)}</strong></p>{disclosure(path)}{lead}</div></div></section>
<main class="page"><div class="container"><div class="section-stack">
{''.join(sections)}
{hubspot_cta("Get the LTO pricebook", "Request current LTO media and drive pricing before you budget a migration or a refresh.")}
{faq_html(faqs, esc(h1) + " FAQ")}
</div></div></main>"""
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc,
         "datePublished": published, "dateModified": modified or TODAY_ISO,
         "author": {"@type": "Organization", "name": "TapeBackup.org"},
         "publisher": {"@type": "Organization", "name": "TapeBackup.org", "url": SITE},
         "mainEntityOfPage": SITE + path},
        breadcrumb_ld(crumbs),
        faq_ld(faqs),
    ]
    write(path, page(path, title, desc, body, ld, hubspot=True, og_type="article"))
    return path


# ---------------------------------------------------------------- tape migration

def build_migration(current):
    g = current["generations"]
    path = "/resources/lto-tape-migration"
    l9, l10 = g["LTO-9"], g["LTO-10"]
    ex = []
    for src, tapes_src, tb, read_mbs in (("LTO-5 (1.5 TB)", 334, 500, 140), ("LTO-6 (2.5 TB)", 200, 500, 160), ("LTO-7 (6 TB)", 84, 500, 300)):
        n9 = -(-tb // 18)
        cost = f"{money0(n9 * l9['cartridge']['low'])} to {money0(n9 * l9['cartridge']['high'])}"
        hours = tb * 1e6 / (read_mbs * 3600) + tb * 1e6 / (400 * 3600)  # read at source speed, write at LTO-9 speed
        ex.append([src, f"{tapes_src} cartridges", f"{n9} LTO-9 cartridges", cost, f"{hours / 24:.0f} days on one drive pair"])

    link = lambda url, text: f'<a href="{url}" rel="noopener">{text}</a>'
    n9, n10 = -(-500 // 18), -(-500 // 30)
    media = lambda gen, n: f"{money0(round(n * gen['cartridge']['low'], -2))} to {money0(round(n * gen['cartridge']['high'], -2))}" if gen["cartridge"].get("low") else "No current price"
    sections = [
        sec("Migration software", "Tape data migration tools compared", f"""
<p>Start with the software that wrote the tapes. A backup or archive tool copies the tapes in its own catalogue, while LTFS tapes can be copied as files. The table is in alphabetical order.</p>
{table(["Tool", "What it copies", "Licence", "Official page"], [
    ["Archiware P5 Archive DLM", "P5 archives between LTO tape, disk and cloud", "Commercial", link("https://www.archiware.com/products/p5-archive-dlm/", "Product page")],
    ["Bacula Community", "Bacula jobs from one tape pool to another", "Open source (AGPLv3)", link("https://www.bacula.org/15.0.x-manuals/en/main/Migration_Copy.html", "Migration and Copy")],
    ["Bareos", "Bareos jobs from one tape pool to another", "Open source (AGPLv3)", link("https://docs.bareos.org/TasksAndConcepts/MigrationAndCopy.html", "Migration and Copy")],
    ["Catalogic DPX", "DPX tapes to a different media type, with the Migrate function", "Commercial", link("https://docs.catalogicsoftware.com/dpx/4.9/reference-guide/chapter-26-manage-tapes/the-migrate-function/", "Migrate function")],
    ["Commvault", "Commvault tapes within one library, or between two libraries on the same MediaAgent", "Commercial", link("https://documentation.commvault.com/11.46/commcell-console/move_contents_of_media_from_one_tape_to_another.html", "Tape to Tape Copy") + ", " + link("https://documentation.commvault.com/11.46/commcell-console/media_refresh.html", "Media Refresh")],
    ["IBM Storage Protect", "Tape volumes to another storage pool, with the MOVE DATA command", "Commercial", link("https://www.ibm.com/docs/en/storage-protect/8.1.25?topic=commands-move-data-move-files-storage-pool-volume", "MOVE DATA")],
    ["LTFS reference implementation", "Files between two mounted LTFS tapes, with normal copy commands", "Open source (BSD)", link("https://github.com/LinearTapeFileSystem/ltfs", "GitHub")],
    ["NetBackup", "NetBackup images to another storage unit, with the bpduplicate command", "Commercial", link("https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14661169-172138819", "bpduplicate")],
    ["QStar Technology Migration Tool", "QStar Archive Manager tapes to newer media, with several jobs in parallel", "Commercial", link("https://www.qstar.com/downloads/qstar-technology-migration-tool-datasheet.pdf", "Datasheet")],
    ["Veeam Backup &amp; Replication", "Veeam tapes from an older generation to a newer one, with the Copy Tapes wizard", "Commercial", link("https://helpcenter.veeam.com/docs/vbr/userguide/copying_tapes.html", "Copying Tapes")],
    ["YoYotta", "LTFS tapes on a Mac, from LTO-5 to LTO-10, with checksum verification", "Commercial, 12-month licence", link("https://yoyotta.com/yoyotta/ltfs.html", "Product page")],
], "LTO tape data migration tools")}
<p>Check these limits before you start:</p>
<ul>
<li><strong>Commvault</strong> marks the source tape as scratch after a Tape to Tape Copy. Verify the new tape before the old one can be overwritten.</li>
<li><strong>Veeam</strong> needs the tapes in its catalogue and cannot copy encrypted tapes. Both tapes are loaded at once, so it needs two free drives in one library or one in each of two libraries.</li>
<li><strong>Bacula and Bareos</strong> keep the original with a Copy job. A Migration job removes the original from the catalogue. Use one media type per pool.</li>
</ul>
<p>Compare <a href="/best-tape-backup-software">tape backup software</a> for catalog-based backups, or read the <a href="/resources/ltfs">LTFS software guide</a> for file-based tapes.</p>""", anchor="tools"),
        sec("Tool selection", "Which tool fits which archive", table(
            ["Archive you have", "Start with", "Confirm before copying"], [
                ["Backup catalogs", "The originating backup application's tape copy or media migration job", "Catalog access, encryption keys and a restore from the new media"],
                ["LTFS tapes", "Compatible LTFS software plus a scheduled file copy workflow", "A file manifest and read-back checksum comparison"],
                ["HSM / archive systems", "The archive manager's migration tooling, such as QStar TMT", "Updated file references and a verified destination copy"],
                ["Unknown tapes", "Identify the format and locate the original software; consider a migration service", "Readable source media before committing to a target workflow"],
            ], "Tape migration tool selection")),
        sec("LTO-10 migration", "Moving old tapes to LTO-10 takes two kinds of drive", f"""
<p>LTO-10 drives read and write LTO-10 cartridges only ({link("https://www.lto.org/lto-generation-compatibility/", "LTO Program compatibility table")}). To migrate to LTO-10, keep a drive that reads the old tapes and add an LTO-10 drive to write the new ones. An LTO-9 drive can read LTO-8 tapes, so moving from LTO-8 to LTO-9 needs only LTO-9 drives.</p>
{table(["For a 500 TB archive", "Move to LTO-9", "Move to LTO-10"], [
    ["New cartridges", f"{n9} of 18 TB", f"{n10} of 30 TB, or 13 of 40 TB"],
    ["Media cost", media(l9, n9), f"{media(l10, n10)} with 30 TB cartridges"],
    ["Older tapes the drive reads", "LTO-8", "None"],
    ["First use of a new cartridge", f"Media optimization, 20 minutes on average and up to 2 hours each ({link('https://www.lto.org/faqs-about-lto/', 'LTO Program')})", f"No optimization needed ({link('https://www.lto.org/lto-10/', 'LTO Program')})"],
], "LTO-9 and LTO-10 as migration targets")}
<p>Media prices are for {CURRENT_LABEL}. LTO-10 saves cartridges and library slots, and LTO-9 costs less per terabyte. Compare the drives in the <a href="/why-tape/lto-tape-drive">LTO drive guide</a>.</p>""", anchor="lto-10"),
        sec("When to migrate", "Signs it is time to move an archive to newer media", """
<ul>
<li><strong>Your drive generation is going out of the market.</strong> Few sellers still list new LTO-6 drives, and several LTO-7 models now show call for availability. When a drive dies and cannot be replaced, the tapes it wrote become a recovery project.</li>
<li><strong>The compatibility window has closed.</strong> LTO-8 and LTO-9 drives read only one generation back (LTO-9 reads LTO-8), drives up to LTO-7 read two back, and LTO-10 drives read only LTO-10. An LTO-5 tape needs an LTO-5, LTO-6 or LTO-7 drive; nothing newer will mount it.</li>
<li><strong>Cartridge count is the real cost.</strong> 500 TB on LTO-5 is 334 cartridges to store, label, handle and eventually read back. The same archive is 28 LTO-9 cartridges.</li>
<li><strong>You cannot prove the archive is readable.</strong> If nothing has been restored from those tapes in years, a migration is also the verification pass you have been postponing.</li>
</ul>"""),
        sec("Cost and time", "What migrating 500 TB actually costs", f"""
<p>Media cost is the easy part to budget: divide the archive by the native capacity of the target generation and multiply by the cartridge price. As of {date_text()}, LTO-9 media costs {rng(l9['cartridge'], True)} per 18 TB cartridge ({per_tb(l9['cartridge'])} per TB), and a new internal LTO-9 drive runs {rng(l9['driveInternal'], False)}.</p>
{table(["Source archive", "Cartridges today", "On LTO-9", "New media cost", "Read plus write time"], ex, "LTO migration cost examples")}
<p>The time column adds reading at the source generation's rated speed (LTO-5 up to 140 MB/s, LTO-6 160 MB/s, LTO-7 300 MB/s) to writing at LTO-9's 400 MB/s, running flat out with no stoppages. The old drive is usually the bottleneck, which is why the LTO-5 row takes about two thirds longer than the LTO-7 row for the same 500 TB. Run the read and the write on separate drives in parallel and you approach the slower of the two figures rather than their sum.</p>
<p>Budget for the things that are not media: a SAS HBA per drive, a server with enough disk to stage data if you are not copying tape to tape, backup software or LTFS tooling, and staff time to load cartridges unless you have a library.</p>"""),
        sec("How to do it", "A migration plan that does not lose data", """
<ol>
<li><strong>Inventory first.</strong> List every cartridge, its generation, its label and what your catalogue says is on it. Cartridges whose contents nobody can identify are the ones that turn a migration into an archaeology project.</li>
<li><strong>Decide the target generation.</strong> LTO-9 is the cheapest per terabyte and its drives still read LTO-8. LTO-10 needs fewer cartridges but reads nothing older. See the <a href="#lto-10">LTO-9 and LTO-10 comparison</a>.</li>
<li><strong>Keep the old drive until the end.</strong> Do not decommission the only drive that can read your source media until the new copy is verified, and keep one working drive for the old generation afterwards if any tapes stay behind.</li>
<li><strong>Copy, then verify by reading back.</strong> Checksums written at copy time only prove what the buffer held. Read the new cartridges back and compare hashes against the source before you retire anything.</li>
<li><strong>Migrate the catalogue too.</strong> A perfect copy with no index is an unsearchable pile. Whether you use backup software or LTFS, make sure the new tapes are recorded where restores will actually look.</li>
<li><strong>Keep two copies during the move.</strong> The window where an archive exists only on cartridges that are being rewritten is the riskiest moment in its life.</li>
</ol>"""),
        sec("Tape to tape or via disk", "Two ways to move the data", """
<p><strong>Tape to tape</strong> needs two drives on one host and copies without a staging area. It is the simplest path when both generations are in the same library or on the same SAS bus, and it keeps the data under one tool's control the whole way.</p>
<p><strong>Through disk</strong> stages the source on a disk pool first, then writes the new cartridges. It is slower and needs the space, but it lets you deduplicate, re-catalogue, or repack many part-full old cartridges into full new ones, and it decouples a slow old drive from a fast new one.</p>
<p>Repacking matters more than it looks: an archive written years ago in small jobs often leaves cartridges half full, so the real cartridge count can be well above the raw capacity maths.</p>"""),
        sec("Outsourcing", "When to hand a migration to a service", """
<p>A service makes sense when nobody still has a working drive for the source generation, when the archive is large enough that months of drive time would block other work, or when a data centre move or shutdown puts a date on it. Ask any provider three things: how they verify each cartridge after writing, whether the chain of custody is documented for media leaving your site, and what happens to unreadable cartridges. The answers to those separate a migration service from a shipping company.</p>
<p>See the current <a href="/lto-tape-price-trend">LTO price tracker</a> for media and drive prices, and the <a href="/backup-calculator">backup calculator</a> to size the target generation.</p>"""),
    ]
    faqs = [
        ("Which tools can migrate data between tape generations?", "Start with the software that wrote the tapes. Bacula, Bareos, Catalogic DPX, Commvault, IBM Storage Protect, NetBackup and Veeam can copy their own backups to newer tapes. Archiware P5 and QStar do the same for their archives. LTFS tapes can be copied as files. Bacula, Bareos and the LTFS reference implementation are open source."),
        ("Can an LTO-10 drive read LTO-9 or LTO-8 tapes?", "No. LTO-10 drives read and write LTO-10 cartridges only. To migrate to LTO-10, read the old tapes in an older drive and write the new ones in an LTO-10 drive."),
        ("Can tape data migration be fully automated?", "Copy jobs and verification can be automated where the chosen tool supports them. Plan cartridge loading separately. A library can handle cartridge changes, while standalone drives require manual changes. Keep an exception queue for unreadable tapes and approve retirement only after the new copy passes its checks."),
        ("Can an LTO-9 drive read LTO-6 tapes?", "No. LTO-9 drives read and write LTO-9 and LTO-8 media only. LTO-6 cartridges need an LTO-6 or LTO-7 drive, because LTO-8 drives read LTO-7 but not LTO-6, so keep a drive of the right generation until the migration is finished."),
        ("How long does it take to migrate 100 TB of tape?", "About six days of continuous copying on a single LTO-9 drive at 400 MB/s, counting the read and the write. Older source drives are slower: reading 100 TB from LTO-5 media takes roughly eight days on its own."),
        ("How much does it cost to migrate 500 TB to LTO-9?", f"Media alone is 28 cartridges, or {rng(l9['cartridge'], True)} each, which is about {money0(round(28 * l9['cartridge']['low'], -2))} to {money0(round(28 * l9['cartridge']['high'], -2))} in {CURRENT_LABEL}{'' if BP.MKT.is_us else ' in ' + BP.MKT.country}. Add a drive from {rng(l9['driveInternal'], False)} if you do not already have one, plus an HBA, software and staff time."),
        ("Should I migrate to LTO-9 or LTO-10?", f"LTO-9 for most migrations: it costs {per_tb(l9['cartridge'])} per TB against {per_tb(l10['cartridge'])} for LTO-10, and its drives still read your LTO-8 tapes. Choose LTO-10 when cartridge count or library slots matter more than media cost."),
        ("How do I verify a tape migration?", "Read every new cartridge back and compare checksums with the source, not just the checksums recorded at write time. Restore a sample of real files, confirm the new tapes are in the catalogue your restores use, and keep the source media until all of that passes."),
    ]
    return article(path, "LTO Tape Data Migration: Tools, LTO-10 and Costs",
                   "Tape data migration tools compared: what each one copies, licence and official docs. Plus LTO-10 migration, cost and time for a 500 TB archive.",
                   "LTO Tape Migration: Tools, Steps and LTO-10",
                   "To migrate LTO tapes, use the software that wrote them: Bacula, Bareos, Catalogic DPX, Commvault, NetBackup and Veeam can copy their own tapes to a newer generation, and LTFS tapes can be copied as files. LTO-9 drives still read LTO-8. LTO-10 drives read only LTO-10, so a move to LTO-10 also needs an older drive.",
                   "Migration guide", sections, faqs, "2026-09-20",
                   [("Home", "/"), ("Resources", "/resources"), ("LTO tape migration", path)], modified="2027-02-05")


# ---------------------------------------------------------------- tape market

SHIPPED_CSV = "lto-capacity-shipped-2014-2025.csv"


def shipped_rows():
    """One table row per year from the CSV that the page also offers as a download."""
    with open(os.path.join(ROOT, "assets", "data", SHIPPED_CSV), encoding="utf-8") as f:
        data = list(csv.DictReader(f))
    rows = []
    for d in data:
        exact, eb = d["basis"] == "published", float(d["capacity_eb_compressed"])
        change = float(d["change_percent"]) if d["change_percent"] else None
        about = "" if d["change_basis"] == "published" else "about "
        move = "" if change is None else f"{'Up' if change > 0 else 'Down'} {about}{abs(change):g}%"
        if d["year"] == "2024":
            move += ", the record"
        label = d["source"].replace("LTO Program, ", "")
        rows.append([d["year"], f"{eb:.1f}".replace(".0", "") + " EB" if exact else f"About {eb:.0f} EB", move or "First year in this table",
                     f'<a href="{esc(d["source_url"])}" rel="noopener">{esc(label[0].upper() + label[1:])}</a>'])
    last = data[-1]["source_url"]
    rows.append(["Q1 2026", "No total published", "Up 57% year over year", f'<a href="{esc(last)}" rel="noopener">September 2026 release</a>'])
    return rows


def build_market(current):
    path = "/resources/tape-storage-market"
    g = current["generations"]
    notes = {n["text"][:40]: n for n in current["marketNotes"]}
    src = lambda frag, label: next((f'<a href="{esc(n["url"])}" rel="nofollow noopener" target="_blank">{esc(label)}</a>' for k, n in notes.items() if frag in n["text"]), esc(label))
    ship = src("160.3 EB", "LTO Program")
    reg = src("only Sony and Fujifilm", "The Register")
    bf = src("2025 dip may reflect", "Blocks & Files")
    dd = src("largely stable at $4-$6/TB", "DatacenterDisk")
    link = lambda url, text: f'<a href="{url}" rel="noopener">{text}</a>'
    shipped = shipped_rows()

    price_rows = [[gen, f"{g[gen]['nativeTB']:g} TB", esc(rng(g[gen]["cartridge"], True)), esc(per_tb(g[gen]["cartridge"]))] for gen in ["LTO-6", "LTO-7", "LTO-8", "LTO-9", "LTO-10"]]
    cheap = cheapest_per_tb(g)
    us = BP.MKT.is_us
    where = "" if us else f" in {BP.MKT.country}"

    sections = [
        sec("Shipments", "LTO tape capacity shipped by year, 2014 to 2025", f"""
<p>The LTO Program reports compressed capacity shipped each year. LTO is most of the tape market: {reg} puts it at about 85% of all tape sales.</p>
{table(["Year", "LTO capacity shipped", "Change", "Source"], shipped, "LTO capacity shipped by year")}
<p>Totals are compressed capacity. The LTO Program assumes 2.5:1 compression from LTO-6 onward, so 160.3 EB shipped in 2025 is about 64 EB native. Totals from 2018 leave out LTO-7 Type M media.</p>
<p>The 2016 total is calculated from the 12.9% growth reported for 2017. The 2018 total is read from the chart in the 2025 report, because we found no published figure. You can <a href="/assets/data/{SHIPPED_CSV}" download>download the table as a CSV file</a>.</p>"""),
        sec("What changed", "Why the yearly totals moved", f"""
<p>Capacity shipped more than doubled in ten years, from 76.2 EB in 2015 to 160.3 EB in 2025. The number of cartridges went the other way, because each generation holds more: the LTO Program chart falls from about 25 million cartridges in 2011 to about 7 million in 2022 ({link("https://www.lto.org/wp-content/uploads/2023/04/LTO-Ultirum-2022-Media-Shipment-Report-Slides.pdf", "2022 media shipment report")}).</p>
<ul>
<li><strong>2018, down.</strong> The LTO Program put it down to a pause in manufacturing ({link("https://www.lto.org/wp-content/uploads/2020/07/2019-Tape-Shipment-Report-Release_FINAL-1.pdf", "2019 report release")}). {bf} ties it to a patent dispute between Fujifilm and Sony that limited LTO-8 supply.</li>
<li><strong>2020, down.</strong> Buyers held back during the pandemic, after a record year in 2019.</li>
<li><strong>2021, up.</strong> The LTO Program called it the largest increase since 2006. LTO-9 went on sale that year.</li>
<li><strong>Q1 2026, up.</strong> The LTO Program credits continued LTO-9 shipments and the start of LTO-10 ({ship}).</li>
</ul>
<p>Two readings of the 2025 dip circulate. One ties it to trade uncertainty making buyers cautious ({reg}); the other suggests buyers were waiting for LTO-10 before committing to a new generation ({bf}). The Q1 2026 rebound supports the second.</p>"""),
        sec("Cite this data", "How to cite these figures", f"""
<p>For a single year, cite the LTO Program and link the release in the table. For the whole series, use: TapeBackup.org, LTO tape capacity shipped by year, 2014 to 2025, {SITE}{path}. Always say that the totals are compressed capacity, and mark 2016 and 2018 as approximate.</p>
<p>We do not quote a market size in dollars. The LTO Program reports capacity and not revenue, and the dollar figures in circulation come from market report sellers whose numbers we cannot check.</p>"""),
        sec("Supply", "Only two companies make the tape", f"""
<p>Every LTO cartridge on the market contains tape made by Fujifilm or Sony ({reg}); HPE, IBM, Quantum and Dell put their names on media made by those two. That concentration is a risk when a plant or a material is disrupted, and it is also why tape pricing has not followed the hard drive market: {dd} reports tape holding at roughly $4 to $6 per TB{'' if us else ' at US prices'} through 2026 while hard drive prices rose sharply, because the tape supply chain sits outside the NAND shortage and hyperscale drive demand.</p>
<p>The 40 TB LTO-10 cartridge depends on an aramid base film, and its early price premium was blamed partly on tight supply of that film.</p>"""),
        sec("Prices", f"What LTO media costs now ({CURRENT_LABEL})", f"""
{table(["Generation", "Native capacity", "Cartridge price", "Per native TB"], price_rows, "LTO media prices")}
<p>{cheap} is the cheapest media per terabyte on sale{where}. Legacy generations cost more per terabyte, not less: LTO-6 now runs {per_tb(g['LTO-6']['cartridge'])} per TB against {per_tb(g['LTO-9']['cartridge'])} for LTO-9. Full listings, drive prices and every earlier snapshot are on the <a href="/lto-tape-price-trend">price tracker</a> and in the <a href="/lto-tape-price-trend/history">price history</a>.</p>"""),
        sec("Generations", "Where the format is going", """
<p>LTO-10 shipped in 2025 at 30 TB native, and a 40 TB cartridge for the same drives arrived in 2026. Two things make LTO-10 a bigger step than usual for buyers: the drives are full height only so far, and they do not read earlier generations at all, which breaks the backward-read rule every earlier generation followed. The published roadmap continues past LTO-10, but roadmap capacities have historically been targets rather than dates.</p>
<p>For anyone planning an archive today, that makes LTO-9 the conservative choice and LTO-10 the density choice. See <a href="/resources/lto-tape-migration">LTO tape migration</a> for what the compatibility change means for old tapes.</p>"""),
        sec("Demand", "The cold storage tape market: who buys tape", f"""
<p>Tape is sold for cold data: files that must be kept but are rarely read. An IDC white paper from July 2019, sponsored by the LTO Consortium, put 60% of corporate data in the cold group, 30% in warm and 10% in hot ({link("https://www.lto.org/wp-content/uploads/2020/09/TPC-Shipment-Report-2020-Final.pdf", "LTO Program slides")}). Costs against cloud cold storage are in <a href="/comparisons/tape-vs-cloud-5-year-cost">tape vs cloud over 5 years</a>.</p>
<p>The demand that shows up in shipment figures comes from a few places: hyperscale and cloud providers keeping cold data off spinning disk, AI teams retaining training corpora and checkpoints they cannot afford to keep on flash, media and entertainment archives, and regulated industries with retention mandates. What these have in common is data that must exist for years and is read rarely, which is the one workload where tape's economics and its offline nature both count.</p>"""),
    ]
    faqs = [
        ("Is the tape storage market growing or shrinking?", "Growing over time, with dips. LTO capacity shipped rose from 76.2 EB in 2015 to 160.3 EB in 2025. It fell about 9% in 2025 after a record 176.5 EB in 2024, and first-quarter 2026 shipments were up 57% year over year. The number of cartridges has fallen because each one holds more."),
        ("How big is the tape storage market?", "By capacity, 160.3 EB of LTO tape shipped in 2025, compressed, or about 64 EB native. The LTO Program does not publish revenue. Dollar figures come from market report sellers, and we leave them out because we cannot check them."),
        ("Who manufactures LTO tape?", "Only Fujifilm and Sony make the tape itself. HPE, IBM, Quantum and Dell sell cartridges containing media from those two manufacturers."),
        ("Why is tape cheaper than hard drives in 2026?", ("Tape media held at roughly $4 to $6 per TB while hard drive prices rose sharply" if us else f"In the US, tape media held at roughly $4 to $6 per TB while hard drive prices rose sharply, and LTO-9 media costs {per_tb0(g['LTO-9']['cartridge'])} per TB{where}") + ", because tape production is not competing for the same supply chain as drives and flash. The trade-off is that tape needs a drive up front and gives sequential rather than random access."),
        ("How big is an LTO-10 tape?", "30 TB native for the standard cartridge and 40 TB for the higher-capacity version introduced in 2026. Both work in the same LTO-10 drives, which do not read earlier generations."),
    ]
    return article(path, "Tape Storage Market: LTO Shipments by Year, Prices",
                   "Tape storage market data: LTO capacity shipped each year from 2014 to 2025 with sources, who makes the tape, media prices per TB and cold storage demand.",
                   "Tape Storage Market: LTO Capacity Shipped by Year",
                   "The LTO Program reported 160.3 exabytes of LTO tape capacity shipped in 2025. That is about 9% below the 2024 record of 176.5 exabytes and more than double the 76.2 exabytes shipped in 2015. In the first quarter of 2026, shipments rose 57% year over year.",
                   "Market data", sections, faqs, "2026-09-20",
                   [("Home", "/"), ("Resources", "/resources"), ("Tape storage market", path)], modified="2027-02-02")




# ---------------------------------------------------------------- 5-year TCO

SIZES = [50, 100, 500, 1000]
LTO9_TB = 18
GIB_PER_TB = 1e12 / 2 ** 30   # AWS, Azure and Google bill "GB" as 2^30 bytes; a decimal TB of tape is 931.3 of them
BINARY_TB = {"wasabi": 1e12 / 2 ** 40}  # Wasabi counts 1,024 GB per TB
PROVIDERS = (
    ("aws_glacier_deep_archive", "AWS S3 Glacier Deep Archive", "https://aws.amazon.com/s3/pricing/"),
    ("aws_glacier_flexible_retrieval", "AWS S3 Glacier Flexible Retrieval", "https://aws.amazon.com/s3/pricing/"),
    ("azure_blob_archive", "Azure Blob Storage Archive", "https://azure.microsoft.com/en-us/pricing/details/storage/blobs/"),
    ("gcs_archive", "Google Cloud Storage Archive", "https://cloud.google.com/storage/pricing"),
    ("backblaze_b2", "Backblaze B2", "https://www.backblaze.com/cloud-storage/pricing"),
    ("wasabi", "Wasabi", "https://wasabi.com/pricing"),
)


def tape_cost(tb, g, copies):
    """One-off cost of an LTO-9 archive: cartridges plus drives (two drives from 500 TB)."""
    cart, drive = g["LTO-9"]["cartridge"], g["LTO-9"]["driveInternal"]
    n = -(-tb // LTO9_TB) * copies
    drives = 2 if tb >= 500 else 1
    return {"cartridges": n,
            "lo": n * cart["low"] + drives * drive["low"],
            "hi": n * cart["high"] + drives * drive["high"],
            "media_lo": n * cart["low"], "media_hi": n * cart["high"],
            "drives": drives}


def egress_usd(provider, gib):
    """Internet transfer for one download of `gib` billed GB in a single month: free allowance first, then the volume tiers."""
    tiers = provider.get("egressTiersPerGB") or {}
    if "first10TB" not in tiers:
        return gib * provider["egressPerGB"]
    left, total = max(0, gib - (provider.get("freeEgressGBPerMonth") or 0)), 0
    for size, key in ((10240, "first10TB"), (40960, "next40TB"), (102400, "next100TB"), (float("inf"), "greaterThan150TB")):
        part = min(left, size)
        total += part * tiers[key]
        left -= part
    return total


def restore_usd(provider, tb):
    """One full restore of `tb` decimal terabytes from an archive tier: bulk retrieval plus internet transfer."""
    gib = tb * GIB_PER_TB
    return gib * provider["retrievalPerGB"]["bulk"] + egress_usd(provider, gib)


def cloud_data():
    """Cloud list prices for this market's region (US or Frankfurt), in USD as published."""
    if not BP.MKT.is_us and os.path.exists(os.path.join(ROOT, "data", "eu", f"cloud-prices-eu-{PRICE_MONTH}.json")):
        return load(f"eu/cloud-prices-eu-{PRICE_MONTH}.json"), "EU (Frankfurt)"
    return load(f"cloud-prices-{PRICE_MONTH}.json"), "US East"


def build_tco(current):
    g = current["generations"]
    cloud, region = cloud_data()
    p = cloud["providers"]
    deep = p["aws_glacier_deep_archive"]
    path = "/comparisons/tape-vs-cloud-5-year-cost"
    M = BP.MKT
    conv = M.from_usd                                      # USD list price -> this market's currency
    per_gb = deep["storagePerGBMonth"]
    egress_low = (deep.get("egressTiersPerGB") or {}).get("greaterThan150TB", deep["egressPerGB"])
    year = lambda tb, rate: conv(tb * GIB_PER_TB * rate * 12)   # one year of storage, in market currency

    def usd(v, d=5):
        if not d:
            return f"${v:,.0f}"
        txt = f"{v:.{max(d, 4)}f}".rstrip("0")
        whole, _, frac = txt.partition(".")
        return f"${whole}.{frac.ljust(2, '0')}"

    rows = []
    for tb in SIZES:
        one, two = tape_cost(tb, g, 1), tape_cost(tb, g, 2)
        five = year(tb, per_gb) * 5
        lo, hi = one["lo"] / year(tb, per_gb), one["hi"] / year(tb, per_gb)
        rows.append([f"<strong>{tb:,} TB</strong>",
                     f"{money0(one['lo'])} to {money0(one['hi'])}<br><span class='updated-note'>{one['cartridges']} cartridges, {one['drives']} drive{'s' if one['drives'] > 1 else ''}</span>",
                     f"{money0(two['lo'])} to {money0(two['hi'])}",
                     money0(five),
                     money0(conv(restore_usd(deep, tb))),
                     f"{lo:.1f} to {hi:.1f} years"])

    prov = []
    for key, label, url in PROVIDERS:
        x = p.get(key)
        if not x:
            continue
        gb = x.get("storagePerGBMonth") or ((x.get("storagePerTBMonth") or 0) / 1000)
        if not gb:
            continue
        if key in BINARY_TB or x.get("storagePerTBMonth"):
            five = conv((x.get("storagePerTBMonth") or gb * 1000) * BINARY_TB.get(key, 1) * 100 * 12 * 5)
        else:
            five = conv(gb * GIB_PER_TB * 100 * 12 * 5)
        ret = x.get("retrievalPerGB") or x.get("dataRetrievalPerGB")
        if isinstance(ret, dict):
            if ret.get("bulk") is not None:
                ret_txt = f"{usd(ret['bulk'], 4)} bulk, {usd(ret['standard'], 4)} standard"
            else:
                ret_txt = f"{usd(ret['standard'], 4)} standard, {usd(ret['high'], 4)} high priority"
        elif isinstance(ret, (int, float)) and ret:
            ret_txt = usd(ret, 4)
        else:
            ret_txt = "none"
        eg = x.get("egressPerGB")
        eg_txt = "free within policy" if eg == 0 else (usd(eg, 3) if eg is not None else "not found")
        mind = x.get("minStorageDays")
        prov.append([f'<a href="{url}" rel="nofollow noopener" target="_blank">{esc(label)}</a>',
                     usd(gb, 5), money0(five), ret_txt, eg_txt, f"{mind} days" if mind else "none"])

    t100, t500, t1000 = tape_cost(100, g, 1), tape_cost(500, g, 1), tape_cost(1000, g, 1)
    c100, c500 = year(100, per_gb) * 5, year(500, per_gb) * 5
    be100 = (t100["lo"] / year(100, per_gb), t100["hi"] / year(100, per_gb))
    be500 = (t500["lo"] / year(500, per_gb), t500["hi"] / year(500, per_gb))

    def verdict(t, c):
        if c < t["lo"]:
            return "cloud"
        if c > t["hi"]:
            return "tape"
        return "level"
    v100, v500 = verdict(t100, c100), verdict(t500, c500)
    fx = BP._FX or {}
    region_label = "US East (N. Virginia)" if M.is_us else "EU (Frankfurt)"
    if M.is_us:
        basis = f"Cloud is AWS S3 Glacier Deep Archive at {usd(per_gb)} per GB-month in {region_label}, one copy, kept for the full five years."
        conv_note = ""
        region_note = ""
    else:
        basis = (f"Cloud is AWS S3 Glacier Deep Archive at {usd(per_gb)} per GB-month in {region_label}, one copy, kept for the full five years."
                 f" Cloud list prices are published in US dollars and converted at the ECB reference rate of {fx.get('date', '')}, when one euro bought {fx.get('eur_per', {}).get('USD', 0):.4f} US dollars" + (f" and {fx.get('eur_per', {}).get('PLN', 0):.4f} złoty." if M.currency == "PLN" else "."))
        conv_note = f" Tape prices are from sellers in {M.country} and include VAT; cloud list prices exclude VAT."
        cheap_rate = 0.00099
        region_note = (f"<p>Frankfurt is one of the dearer AWS regions. Deep Archive in Ireland or Stockholm costs {usd(cheap_rate)} per GB-month, the same as in the US, which would make five years of 100 TB about {money0(year(100, cheap_rate) * 5)} instead of {money0(c100)}."
                       " Whether you can use those regions depends on where your data is allowed to live.</p>")
    azure = p.get("azure_blob_archive", {})
    az_std = (azure.get("dataRetrievalPerGB") or {}).get("standard")
    az_line = ""
    if az_std and azure.get("storagePerGBMonth"):
        same = abs(azure["storagePerGBMonth"] - per_gb) < 1e-9
        az_line = (f"<p>Azure Archive {'charges the same' if same else 'carries a'} {usd(azure['storagePerGBMonth'])} per GB-month {'as Deep Archive' if same else 'headline'} but has no bulk tier: retrieving 1 TB is "
                   f"{money(conv(GIB_PER_TB * az_std))} at standard priority against {money(conv(GIB_PER_TB * deep['retrievalPerGB']['bulk']))} on AWS, before egress.</p>")

    small = {
        "cloud": f"<p><strong>At 100 TB, cloud archive is cheaper over five years.</strong> A 100 TB archive costs about {money0(c100)} in Glacier Deep Archive for five years, while one tape copy costs {money0(t100['lo'])} to {money0(t100['hi'])}, most of it the drive. The tape only pays for itself after {be100[0]:.1f} to {be100[1]:.1f} years at that size.</p>",
        "level": f"<p><strong>At 100 TB the two are close.</strong> A 100 TB archive costs about {money0(c100)} in Glacier Deep Archive for five years, while one tape copy costs {money0(t100['lo'])} to {money0(t100['hi'])}, most of it the drive, so the cheaper option depends on which drive you buy. The tape pays for itself after {be100[0]:.1f} to {be100[1]:.1f} years.</p>",
        "tape": f"<p><strong>Even at 100 TB, tape is cheaper over five years.</strong> A 100 TB archive costs about {money0(c100)} in Glacier Deep Archive for five years, against {money0(t100['lo'])} to {money0(t100['hi'])} for one tape copy including the drive. The tape pays for itself after {be100[0]:.1f} to {be100[1]:.1f} years.</p>",
    }[v100]
    big = {
        "cloud": f"<p><strong>At 500 TB cloud is still cheaper,</strong> at {money0(c500)} for five years against {money0(t500['lo'])} to {money0(t500['hi'])} for one tape copy, which breaks even in {be500[0]:.1f} to {be500[1]:.1f} years.",
        "level": f"<p><strong>Around 500 TB the two meet.</strong> One tape copy of 500 TB costs {money0(t500['lo'])} to {money0(t500['hi'])} against {money0(c500)} for five years of Glacier, so tape is clearly cheaper at the low end of drive pricing and about level if you pay top of market. It breaks even in {be500[0]:.1f} to {be500[1]:.1f} years.",
        "tape": f"<p><strong>At 500 TB tape is clearly cheaper.</strong> One tape copy costs {money0(t500['lo'])} to {money0(t500['hi'])} against {money0(c500)} for five years of Glacier, and breaks even in {be500[0]:.1f} to {be500[1]:.1f} years.",
    }[v500] + f" At 1 PB the drive is a rounding error: media alone is {money0(t1000['media_lo'])} to {money0(t1000['media_hi'])}, a one-off cost against {money0(year(1000, per_gb) * 5)} of storage fees.</p>"
    faq_tape_cloud = (f"It depends on size and retention. At 100 TB over five years, AWS S3 Glacier Deep Archive costs about {money0(c100)} against {money0(t100['lo'])} to {money0(t100['hi'])} for one LTO-9 tape copy including a drive, "
                      + {"cloud": "so cloud is cheaper.", "level": "so the two are close.", "tape": "so tape is already cheaper."}[v100]
                      + f" At 500 TB tape costs {money0(t500['lo'])} to {money0(t500['hi'])} against {money0(c500)} for cloud, "
                      + {"cloud": "so cloud still wins, but by 1 PB tape is well ahead.", "level": "so tape is level or cheaper, and by 1 PB it is less than half the cost.", "tape": "and by 1 PB tape is a fraction of the cost."}[v500])
    headline = {"cloud": "Cloud wins small, tape wins big", "level": "Close at 100 TB, tape wins big", "tape": "Tape wins from 100 TB up"}[v100]
    lead_verdict = {"cloud": "For a small archive, cloud cold storage is cheaper; tape becomes cheaper as the archive grows and keeps an offline copy. ",
                    "level": "Tape and cloud cost about the same at 100 TB; above that, tape is cheaper and keeps an offline copy. ",
                    "tape": "Tape is cheaper than cloud cold storage from 100 TB up, and it keeps an offline copy. "}[v100]
    answer = lead_verdict + (f"Over five years, 100 TB costs about {money0(c100)} in AWS S3 Glacier Deep Archive against {money0(t100['lo'])} to {money0(t100['hi'])} for one LTO-9 tape copy including the drive, "
              f"and at 500 TB tape costs {money0(t500['lo'])} to {money0(t500['hi'])} against {money0(c500)} for cloud.")

    sections = [
        sec("The numbers", f"Five-year cost of keeping an archive, {CURRENT_LABEL} list prices", f"""
<p>Tape here is LTO-9 at {rng(g['LTO-9']['cartridge'], True)} per 18 TB cartridge plus a new internal drive at {rng(g['LTO-9']['driveInternal'], False)} (two drives from 500 TB up, so a copy can be read back while another is written). {basis} The restore column is what it costs to pull the whole archive out of Glacier once, at bulk retrieval plus internet egress.{conv_note}</p>
{table(["Archive", "Tape, one copy", "Tape, two copies", "Glacier Deep Archive, 5 years", "One full restore from Glacier", "Break-even, one tape copy"], rows, "Five-year tape versus cloud archive cost")}
<p>These are list prices for media, drives and storage. They exclude racks, staff, software, cloud request charges and the disk you stage data on at either end.</p>"""),
        sec("Reading the table", headline, f"""
{small}
{big}
{region_note}
<p>The reason is simple. A tape drive is a fixed cost that does not care how much data you have; cartridges then cost about {per_tb(g['LTO-9']['cartridge'])} per TB once. Cloud archive has no entry cost and bills every month forever.</p>"""),
        sec("Restores", "The number that changes the answer", f"""
<p>Reading an archive back from tape costs drive time. Reading it back from cloud archive costs money: pulling 100 TB out of Glacier Deep Archive is about {money0(conv(restore_usd(deep, 100)))} at bulk retrieval ({usd(deep['retrievalPerGB']['bulk'], 4)} per GB) plus internet egress ({usd(deep['egressPerGB'], 2)} per GB for the first 10 TB, falling in steps to {usd(egress_low, 2)} above 150 TB), and standard retrieval is {usd(deep['retrievalPerGB']['standard'], 4)} per GB instead of {usd(deep['retrievalPerGB']['bulk'], 4)}.</p>
<p>Two details decide whether that number ever lands on your invoice:</p>
<ul>
<li><strong>Retrieval tier.</strong> Bulk retrieval from Deep Archive takes up to 48 hours. If you need it faster you pay the standard rate, which is {deep['retrievalPerGB']['standard'] / deep['retrievalPerGB']['bulk']:.0f} times more per GB.</li>
<li><strong>Where the data goes.</strong> Egress is free to other services inside the same provider and charged when it leaves for the internet, so a restore into your own data centre costs full egress.</li>
</ul>
{az_line}"""),
        sec("Provider prices", f"Cloud archive list prices, {cloud['asOf']}", f"""
{table(["Service", "$/GB-month", "100 TB for 5 years", "Retrieval per GB", "Egress per GB", "Minimum storage"], prov, "Cloud archive list prices")}
<p>{region_label} list prices before committed-use discounts, taken from each provider's own pricing data on {cloud['asOf']}{'' if M.is_us else ', in US dollars as published; the five-year column is converted'}. Notes that matter when you model this yourself:</p>
<ul>
<li>AWS, Azure and Google all bill storage in binary gigabytes (2<sup>30</sup> bytes, also called GiB). A decimal terabyte of tape data is about 931 billed gigabytes, and every cloud figure on this page accounts for that.</li>
<li>Wasabi and Backblaze include egress only within a policy: Wasabi while monthly egress stays at or below what you store, Backblaze up to three times your average stored data.</li>
<li>Minimum storage duration bites on deletion. Delete from Deep Archive after a month and you still pay for the rest of its {deep['minStorageDays']}-day minimum; Google Archive has a full-year minimum.</li>
<li>AWS adds {deep['perObjectOverheadKB']} KB of metadata to every archived object, so millions of small files cost far more than their raw size. Pack them into larger archives before upload.</li>
</ul>"""),
        sec("What the table leaves out", "Costs on both sides", """
<p><strong>Tape:</strong> a SAS HBA per drive, somewhere climate-controlled to keep cartridges, courier or vault fees for the offsite copy, backup software or LTFS tooling, a drive refresh every several years, and staff time to load, verify and label media. Budget one migration during a long retention period, because LTO-8 and LTO-9 drives read only one generation back and LTO-10 drives read none (see <a href="/resources/lto-tape-migration">LTO tape migration</a>). The equipment and commands are listed in <a href="/resources/how-to-back-up-to-tape">how to back up a server to LTO tape</a>.</p>
<p><strong>Cloud:</strong> upload requests, minimum storage duration, early-deletion fees, retrieval tiers, egress, and the chance that list prices change during a ten-year retention. The full restore cost belongs in the budget even if you never plan to use it, because that is what a disaster looks like.</p>
<p><strong>Both:</strong> the staging disk at each end, and the second copy you should keep either way. Most teams end up with disk for recent restores, tape for offline retention and a cloud copy for site loss, which is the <a href="/comparisons">3-2-1 split</a> rather than a single winner.</p>"""),
    ]
    faqs = [
        ("Is tape cheaper than cloud storage?", faq_tape_cloud),
        ("What does it cost to restore 100 TB from Glacier Deep Archive?", f"About {money0(conv(restore_usd(deep, 100)))} at {CURRENT_LABEL} list prices: {usd(deep['retrievalPerGB']['bulk'], 4)} per GB for bulk retrieval plus internet egress, which starts at {usd(deep['egressPerGB'], 2)} per GB and falls with volume. Standard retrieval costs {usd(deep['retrievalPerGB']['standard'], 4)} per GB instead."),
        ("Is subscription cloud storage cheaper than tape over time?", f"Only for small archives. Cloud bills every month for as long as you keep the data, while most of the tape cost is the drive and cartridges up front. Against Glacier Deep Archive, a tape setup pays for itself in {be100[0]:.1f} to {be100[1]:.1f} years at 100 TB and {be500[0]:.1f} to {be500[1]:.1f} years at 500 TB, before counting the cost of a full restore from the cloud."),
        ("How long before a tape drive pays for itself?", f"At 100 TB, {be100[0]:.1f} to {be100[1]:.1f} years against Glacier Deep Archive. At 500 TB, {be500[0]:.1f} to {be500[1]:.1f} years. The drive is a fixed cost, so the more you store the faster it is repaid."),
        ("How many LTO-9 tapes is 1 PB?", f"{-(-1000 // LTO9_TB)} cartridges for one copy at 18 TB native each, about {money0(t1000['media_lo'])} to {money0(t1000['media_hi'])} of media. Compression does not help for already-compressed archive data."),
        ("Which cloud archive tier is cheapest?", f"AWS S3 Glacier Deep Archive has the lowest headline rate here at {usd(per_gb)} per GB-month, and AWS is also far cheaper to read back because it offers a bulk retrieval tier. Wasabi and Backblaze cost more per month and include egress within policy limits."),
    ]
    return article(path, "Tape vs Cloud: 5-Year Archive Cost Compared",
                   f"What a 50 TB to 1 PB archive costs over five years on LTO-9 tape versus AWS Glacier Deep Archive, Azure, Google and others, with {cloud['asOf']} list prices.",
                   "Tape vs Cloud: The Five-Year Cost of an Archive",
                   answer,
                   "Cost comparison", sections, faqs, "2026-09-20",
                   [("Home", "/"), ("Comparisons", "/comparisons"), ("Tape vs cloud 5-year cost", path)])


# ---------------------------------------------------------------- how to back up to tape

def build_howto(current):
    path = "/resources/how-to-back-up-to-tape"
    l9 = current["generations"]["LTO-9"]
    src = lambda url, text: f'<a href="{url}" rel="noopener">{text}</a>'
    lead = """
<ol style="margin:1.2rem 0 0;padding-left:1.4rem">
<li><strong>Connect the drive.</strong> Fit a SAS host adapter in the server and cable the LTO drive to it. See <a href="#equipment">what you need</a>.</li>
<li><strong>Choose the software.</strong> Use backup software for scheduled jobs, LTFS for file archives, or tar for one Linux server. <a href="#method">Compare the methods</a>.</li>
<li><strong>Load a cartridge.</strong> Use a cartridge the drive can write, put a label on it, then check that the server sees it. On Linux: <code>mt -f /dev/nst0 status</code>.</li>
<li><strong>Write the backup.</strong> On Linux: <code>tar -cvf /dev/nst0 /srv/data</code>. There are separate steps for <a href="#ltfs">LTFS</a>, <a href="#windows">Windows</a> and <a href="#proxmox">Proxmox Backup Server</a>.</li>
<li><strong>Test a restore.</strong> Bring one folder back from the tape to an empty directory and <a href="#restore-test">compare it with the original</a>.</li>
<li><strong>Eject and store it offline.</strong> On Linux: <code>mt -f /dev/nst0 offline</code>. Write the date and contents on your tape list and keep one set at another site.</li>
</ol>"""
    sections = [
        sec("Equipment", "What you need", table(["Part", "Why", "Notes"], [
            ["LTO tape drive", "Writes and reads the cartridges.", 'Internal, external desktop or in a library. See the <a href="/why-tape/lto-tape-drive">drive buying guide</a>.'],
            ["SAS host bus adapter (HBA)", "Most standalone drives connect over SAS.", "Use a plain SAS HBA, not a RAID controller. " + src("https://public.dhe.ibm.com/systems/support/system_x_pdf/44r5297.pdf", "IBM's tape troubleshooting guide") + " recommends a dedicated HBA and notes that some backup applications do not support a drive on a RAID controller."],
            ["Data cartridges", "One set per copy you keep, plus spares.", f'An 18 TB LTO-9 cartridge costs {rng(l9["cartridge"], True)} on {date_text()}. See <a href="/lto-tape-price-trend/lto9-price">LTO-9 prices</a>.'],
            ["Cleaning cartridge", "The drive asks for cleaning when it needs it.", '<a href="/resources/lto-cleaning-tapes-and-labels">Cleaning tapes and labels</a>'],
            ["Software", "Something has to write the data and remember where it went.", "Backup software, LTFS, or tar on Linux. The choice is below."],
        ], "Equipment for a server tape backup"), anchor="equipment"),
        sec("Method", "Pick a method", table(["Method", "Best for", "Catalogue"], [
            ["Backup software", "Scheduled backups of servers and virtual machines, retention and rotation.", "Kept by the software. Back up the catalogue too."],
            ["LTFS", "File archives you want to open later on any machine with LTFS.", "On the tape itself; it mounts like a disk."],
            ["tar on Linux", "Simple scripted copies from one Linux server.", "None. Label cartridges and keep your own list."],
        ], "Tape backup methods") + '<p>Compare <a href="/best-tape-backup-software">tape backup software</a>, including free options for small setups.</p>', anchor="method"),
        sec("Linux with tar", "Linux: write a backup with tar and mt", f"""
<p>Linux names the first tape drive <code>/dev/st0</code>, which rewinds when it is closed, and <code>/dev/nst0</code>, which does not ({src("https://man7.org/linux/man-pages/man4/st.4.html", "st man page")}). Use <code>/dev/nst0</code> so one command does not undo the position the last one set.</p>
<pre><code>mt -f /dev/nst0 status          # check the drive sees a cartridge
mt -f /dev/nst0 setblk 0        # variable block mode
tar -cvf /dev/nst0 /srv/data    # write the backup
mt -f /dev/nst0 rewind
tar -tvf /dev/nst0              # list it back to check it reads
mt -f /dev/nst0 offline         # rewind and eject</code></pre>
<p>Commands are from the {src("https://manpages.debian.org/bookworm/mt-st/mt.1.en.html", "mt man page")} and the {src("https://www.gnu.org/software/tar/manual/html_node/list.html", "GNU tar manual")}. To add a second archive to the same tape, move to the end of the data first with <code>mt -f /dev/nst0 eod</code>.</p>"""),
        sec("Linux with LTFS", "Linux: mount the tape with LTFS", anchor="ltfs", body=f"""
<p>LTFS formats a cartridge so it mounts as a folder. Find the drive, format a new tape once, then mount it:</p>
<pre><code>ltfs -o device_list                      # find the drive, e.g. /dev/sg6
mkltfs -d /dev/sg6                       # format a new cartridge (once)
mkdir -p /mnt/ltfs
ltfs /mnt/ltfs -o devname=/dev/sg6       # mount
cp -r /srv/projects /mnt/ltfs/
umount /mnt/ltfs                         # unmount before ejecting</code></pre>
<p>Syntax from the {src("https://github.com/LinearTapeFileSystem/ltfs", "LTFS reference implementation")} and {src("https://delivery04-mul.dhe.ibm.com/sar/CMA/STA/0dvd1/0/README.10521.txt", "IBM's LTFS readme")}. The LTFS readme warns not to touch the st devices while a tape is mounted, so stop other tape software first. It also notes that <code>umount</code> returns before the tape is closed, so wait for the ltfs process to end before you eject. More in <a href="/resources/ltfs">LTFS explained</a>.</p>"""),
        sec("Windows", "Windows Server: use third-party software", anchor="windows", body=f"""
<p>Windows Server Backup does not write to tape ({src("https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc731602(v=ws.10)", "Microsoft")}). It saves to a disk volume or a network share ({src("https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wbadmin-start-backup", "wbadmin reference")}), so you need backup software that supports your drive. Options for a single server:</p>
""" + table(["Software", "Tape support", "Price"], [
            [src("https://helpcenter.veeam.com/docs/vdp/features/native-tape-support.html", "Veeam Community Edition"), "File to Tape jobs only in the free edition", "Free, up to 10 workloads"],
            [src("https://www.uranium-backup.com/tape-backup/", "Uranium Backup Pro"), "Single tape drives; libraries and autoloaders not supported", "From 150 EUR, perpetual"],
            [src("https://www.iperiusbackup.com/tape-backup-software.aspx", "Iperius Backup"), "LTO tape in the Advanced and FULL editions", "From 199 EUR, perpetual"],
            [src("https://docs.bareos.org/IntroductionAndTutorial/WhatIsBareos.html", "Bareos"), "Drives and autochangers; Windows clients, storage daemon on the tape host", "Open source (AGPLv3)"],
        ], "Windows tape backup software") + f"""
<p>In Veeam, the New File to Tape Job wizard asks for the files, a media pool for full backups, a media pool for incremental backups and a schedule ({src("https://helpcenter.veeam.com/docs/vbr/userguide/creating_file_to_tape_jobs.html", "Veeam user guide")}).</p>
<p>LTFS also runs on Windows, but not with every vendor's tools. IBM lists Windows 11, Windows Server 2022 and Windows Server 2025 for {src("https://www.ibm.com/docs/en/storage-archive-sde/2.4.8?topic=planning-system-requirements", "Storage Archive Single Drive Edition 2.4.8")}. Quantum has ended Windows support; its last Windows release was 2.4.5.</p>"""),
        sec("Proxmox", "Proxmox Backup Server: built-in tape backup", anchor="proxmox", body=f"""
<p>Proxmox Backup Server writes its datastores to LTO-5 and newer drives and libraries ({src("https://pbs.proxmox.com/docs/tape-backup.html", "Proxmox tape backup docs")}). The steps from the documentation:</p>
<pre><code>proxmox-tape drive scan
proxmox-tape drive create mydrive --path /dev/tape/by-id/&lt;your-drive&gt;
proxmox-tape pool create daily
proxmox-tape label --changer-id tape01 --pool daily --drive mydrive
proxmox-tape backup-job create job1 --store store1 --pool daily --drive mydrive --schedule daily
proxmox-tape backup-job run job1</code></pre>
<p>New LTO-9 cartridges need a one-time media optimization on first use, <a href="https://www.lto.org/faqs-about-lto/">20 minutes on average and up to 2 hours</a>. Libraries add a <code>proxmox-tape changer create</code> step.</p>"""),
        sec("NAS", "TrueNAS and other NAS systems", f"""
<p>iXsystems does not document native tape support in TrueNAS. Community guides exist, such as {src("https://forums.truenas.com/t/using-lto-tapes-to-backup-your-truenas/1604", "using LTO tapes to back up TrueNAS")}, but they are not supported by iXsystems. The simpler design is to attach the drive to a separate Linux or Windows server and have it back up the NAS shares over the network.</p>"""),
        sec("Restore test", "Test a restore before you trust the tape", anchor="restore-test", body=f"""
<p>LTO drives read each block back while writing and rewrite any block that fails ({src("https://www.lto.org/2022/08/what-makes-lto-technology-so-darn-reliable/", "LTO Program")}). That checks the tape, not your whole setup. A restore test also checks the software, the block size and any encryption key.</p>
<p>For a tar backup, compare the whole tape with the disk, then restore one folder to an empty directory:</p>
<pre><code>mt -f /dev/nst0 rewind
tar -dvf /dev/nst0 -C /                  # report files that differ from the disk
mt -f /dev/nst0 rewind
mkdir -p /srv/restore-test
tar -xvf /dev/nst0 -C /srv/restore-test srv/data/projects
diff -r /srv/data/projects /srv/restore-test/srv/data/projects</code></pre>
<p>tar removes the leading slash when it writes, so the folder is named <code>srv/data/projects</code> on the tape. Files that changed after the backup will show up as different. The options are in the {src("https://manpages.debian.org/bookworm/tar/tar.1.en.html", "tar man page")}.</p>
<ul>
<li><strong>LTFS:</strong> unmount the tape and mount it again, so the files are read from the cartridge, then compare the folder on the tape with the original.</li>
<li><strong>Proxmox Backup Server:</strong> find the media set with <code>proxmox-tape media content</code>, then restore one snapshot to a test datastore with <code>proxmox-tape restore &lt;media-set-uuid&gt; &lt;datastore&gt; &lt;snapshot&gt;</code>.</li>
<li><strong>Backup software:</strong> restore a folder or a virtual machine to a different location, never over the original.</li>
</ul>
<p>Repeat the test on a schedule with a cartridge that has been in storage, and after every change of drive or software.</p>"""),
        sec("After the backup", "Eject and store the tape", f"""
<p>Eject the cartridge and keep it offline. A cartridge on a shelf is out of reach of ransomware on the network. Store tapes upright in their cases away from heat and magnets, and keep one set offsite. See <a href="/resources/how-to-store-lto-tapes">how to store LTO tapes</a>.</p>"""),
    ]
    faqs = [
        ("Can Windows back up to tape without extra software?", "No. Windows Server Backup does not support tape drives, so you need third-party backup software or an LTFS tool that supports your drive and Windows version."),
        ("Do I need a RAID controller for an LTO tape drive?", "No. Use a plain SAS host bus adapter. IBM recommends a dedicated HBA and notes that some backup applications do not support a tape drive on a RAID controller."),
        ("What is the difference between /dev/st0 and /dev/nst0?", "Both are the first tape drive on Linux. /dev/st0 rewinds the tape when the device is closed, and /dev/nst0 does not, which is what you want when writing more than one archive or positioning the tape."),
        ("Is there free software for tape backup?", "Yes. Bareos and Bacula Community are open source, Proxmox Backup Server has tape backup built in, and Veeam Community Edition is free for up to 10 workloads but only runs File to Tape jobs. LTFS tools let you copy files to tape without backup software."),
        ("How do I test a tape backup?", "Restore one folder or virtual machine from the tape to an empty location and compare it with the original. With tar you can also compare the whole tape with the disk using the -d option. Repeat the test on a schedule and after every change of drive or software."),
        ("Does TrueNAS support tape drives?", "iXsystems does not document native tape support. Attach the drive to a separate server and back up the NAS over the network, or follow a community guide that iXsystems does not support."),
    ]
    return article(path, "How to Back Up a Server to LTO Tape: Step by Step",
                   "How to back up a server to LTO tape in six steps, with commands for Linux tar, LTFS and Proxmox Backup Server, Windows software and a restore test.",
                   "How to Back Up a Server to LTO Tape",
                   "To back up a server to LTO tape, connect an LTO drive through a SAS host adapter (not a RAID controller), write the backup with backup software, LTFS or tar, restore a folder to prove the tape works, then eject the cartridge and store it offline.",
                   "How-to guide", sections, faqs, "2026-12-05",
                   [("Home", "/"), ("Resources", "/resources"), ("How to back up to tape", path)], modified="2027-01-12", lead=lead)


def build_all(current):
    return [build_migration(current), build_market(current), build_tco(current), build_howto(current)]
