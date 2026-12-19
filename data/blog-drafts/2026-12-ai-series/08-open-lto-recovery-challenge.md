---
slug: open-lto-recovery-challenge
title: Can a Tape Drive Pass the Second Operator?
description: TapeBackup.org invites desktop LTO suppliers to a documented recovery test using a second operator, a clean workstation and a synthetic AI project.
status: published 2026-12-19
---

# Can a Tape Drive Pass the Second Operator?

I would like to borrow a desktop LTO tape drive in Warsaw. The part of the test that matters most to readers will begin after the person who wrote the tape leaves the room.

Right now, no hardware loan, vendor partnership or lab run has been confirmed. This post sets out the public test protocol I am proposing to LTO manufacturers, distributors and resellers so readers and suppliers can see the exact terms before any equipment ships.

## The two operator test protocol

The test splits archive creation, integrity verification and application recovery across two people and two separate host environments.

Operator one receives a frozen, synthetic AI project made entirely of disposable files. The package includes a small sample dataset, two closely named versions of the label files, a compact model checkpoint and a reference evaluation script. An AI assistant may help draft the written archive and recovery procedure, while a human reviews every line, confirms the target device and supervises writing to clearly labeled scratch cartridges. No automated tool will ever select a live tape, format media or overwrite data.

Operator two sits down at a clean, compatible workstation with four items: the labeled cartridge, a separately stored manifest, the written recovery notes and whatever public documentation or prerequisites those notes list. Operator two gets no access to the first workstation, no access to the original AI chat and no verbal coaching from operator one.

The job is complete only when operator two recovers the intended label version, passes integrity verification against the manifest and completes application recovery by running the reference evaluation cleanly. If the workflow depends on proprietary software, an exported catalog or a license key, the written procedure has to explain how to obtain it on a fresh machine. Any missing dependency goes straight into the report.

## What the public report will record

Too many storage demos stop at peak sequential write speed. Readers buying a desktop drive need to know how recovery feels under normal constraints. Every published test record will separate initial setup time from raw writing time and measure how long it takes from requesting a named file to opening the verified copy.

I will log the exact drive model, firmware, interface, host workstation, operating system, driver, software version, archive format, synthetic file count and total size. I will also record every manual intervention, mismatch, unclear instruction and dated retail price for the tested configuration. Both a failed first attempt and a successful retry belong in the published article, because recovery friction is the whole point of the test.

If a submitted drive exposes a native tape device for GNU tar, I will test that workflow directly. If the unit relies on bundled vendor software or another supported format, I will test and document the supplier's supported path instead. Readers can compare that protocol with our [LTO tape drive buying guide](/why-tape/lto-tape-drive) and our [LTO tape data recovery guide](/resources/lto-tape-data-recovery).

## An open invitation to LTO suppliers

I am looking for a time limited loan of a desktop LTO drive, two blank scratch cartridges, all required cables and accessories and a technical contact who can confirm host compatibility ahead of delivery. I am also open to a paid educational video and article alongside the test. Any hardware loan or sponsorship will be disclosed prominently, and TapeBackup.org will retain final editorial control over findings and conclusions.

For readers deciding on hardware before lab results are published, start with our guide on [which LTO drive to buy without regretting it later](/blog/which-lto-drive-should-you-buy-without-regretting-it-later).

**[Contact TapeBackup.org](/contact)** with the exact drive model, supported host operating systems and whether a demonstration unit can be shipped within Europe. Please mention "second operator test" in your message so I can identify the proposal.

SOURCES:
- None (original TapeBackup.org test protocol and public supplier invitation).
