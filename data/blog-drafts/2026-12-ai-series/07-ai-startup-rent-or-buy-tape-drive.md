---
slug: ai-startup-rent-or-buy-tape-drive
title: 36 TB to Archive: Rent or Buy a Tape Drive?
description: A fictional AI studio needs two offline copies of 36 TB. Here is how transfer hours, rental windows and restore deadlines change the rent or buy choice.
status: published 2026-12-19
---

# 36 TB to Archive: Rent or Buy a Tape Drive?

Imagine a fictional five-person AI studio that has just delivered a 36 TB project. The team wants two offline LTO copies for long-term retention, and the next project of similar size may not finish for six months. Buying a tape drive is easy to justify when it runs every week. Buying a drive that sits idle for eleven months of the year is a harder budget conversation.

In that situation, I would price a drive rental first, then immediately check what it costs and how long it takes to get a drive back when something breaks.

## Why a weekend rental fails on arithmetic

Start with capacity and transfer time before comparing rental quotes. Using LTO-8 at 12 TB native per cartridge with zero assumed compression, 36 TB fills three cartridges at exact capacity, or four cartridges per set if you keep a 10% planning margin (10.8 TB usable payload per tape). Two complete copies require six to eight cartridges. At December 2026 US pricing on TapeBackup.org ($70.25 to $84.36 per new LTO-8 cartridge), media runs roughly $422 to $675 whether you rent or buy the drive.

Now look at the clock. LTO-8 has a manufacturer native speed specification of up to 360 MB/s, though real sustained rates depend on the host storage feeding the drive. At an assumed sustained average of 200 MB/s, writing two copies of 36 TB (72 TB total) takes 100 hours of continuous drive time. Reading every byte back for integrity verification at the same rate adds another 100 hours. That is 200 hours, or roughly 8.3 days of continuous operation, before counting setup, cartridge swaps, retries, application recovery checks or courier transit.

That is arithmetic under an assumed speed rather than a lab benchmark, yet it rules out a weekend rental immediately. A two-week rental might work only if the host storage can feed the drive steadily, someone is available to swap cartridges on schedule and the team has already rehearsed archive creation, integrity verification and application recovery on disposable files.

## Pricing repeat sessions and future restores

Suppliers such as BackupWorks rent external LTO-7 and LTO-8 drives in SAS or Thunderbolt 3 configurations, though its rental page does not list public rates. You will need a dated quote for your region and interface.

To see the break-even math, suppose an illustrative purchase costs $4,000 complete and a long enough rental costs $500 delivered. Both figures are strictly illustrative. In December 2026, new internal LTO-8 drives start at $4,850 on TapeBackup.org and new desktop Thunderbolt/USB4 units cost more, so a $4,000 purchase represents a lower-cost or refurbished setup. Under those sample numbers, eight rental periods match the purchase price before factoring in repairs, support or resale value. Remember to count future restore rentals alongside writing sessions, while leaving cartridge costs out of the rent-versus-buy split because you buy the same media either way. You can test your own multi-year assumptions with our [backup calculator](/backup-calculator) and our [five-year tape TCO guide](/blog/tape-backup-5-year-total-cost-of-ownership).

## When disk or owned hardware beats renting

Cost per session is rarely the deciding constraint. Restore latency is. If a client asks for a recovered training split tomorrow morning, can a rental house ship a compatible drive, cables and accessories to your office tonight? If the answer is no, renting leaves you exposed.

I would consider renting only for completed, rarely accessed projects with flexible restore deadlines measured in days or weeks. If your team needs fast restores, keep a live or nearline copy on hard drives, as weighed in our [LTO versus hard drive comparison](/why-tape/lto-vs-hdd). If projects finish every month or restore windows are tight, owning a drive or paying for a managed archive makes more sense. When you lean toward buying, review [which LTO drive to buy without regretting it later](/blog/which-lto-drive-should-you-buy-without-regretting-it-later).

**Ask for two quotes.** Request one price for your planned two-week archive window and a second price with guaranteed delivery timing for an unplanned restore six months from now.

SOURCES:
- https://www.backupworks.com/LTO-7-LTO-8-Tape-Drive-Rental.aspx
