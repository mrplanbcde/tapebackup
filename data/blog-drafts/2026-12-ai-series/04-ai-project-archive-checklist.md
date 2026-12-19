---
slug: ai-project-archive-checklist
title: What to Save From a $10,000 AI Training Run
description: A practical archive checklist for AI teams that need to run an old model, resume training or explain how a past evaluation score was produced.
status: published 2026-12-19
---

# What to Save From a $10,000 AI Training Run

Suppose a small team spends $10,000 on compute to train a model. Six months later, a customer asks why the earlier release handled a particular category of documents better than the current version. You can still load the older weights. Can you still run the exact evaluation that produced the release score?

The $10,000 figure is a hypothetical planning budget, not a specific project. The real takeaway is the gap between saving weights and preserving a defensible record of how a model was trained and measured.

## Match the archive to the recovery request

Before copying terabytes onto LTO cartridges, I split archiving decisions by the three recovery questions teams actually face months later.

| Recovery request | Artifacts I would preserve |
| --- | --- |
| Run the old model | Model weights, architecture definition, tokenizer, preprocessing configuration, pinned dependency list and a small reference input with its expected output |
| Resume the training run | A consistent checkpoint with model state, optimizer state, epoch or step progress, scheduler and random state where applicable, plus the exact training dataset version |
| Explain the evaluation score | Exact evaluation split, ground truth labels, scoring code, prompt templates, inference parameters, run logs and the signed release report |

The PyTorch tutorial on saving and loading models makes the difference between inference and resumption clear. A general checkpoint meant for inference or resuming training must save more than the model `state_dict`; it also needs the optimizer `state_dict`, epoch, loss and related state. Saving only final weights may serve inference well while making a restarted run impossible.

## Build a lightweight release inventory

Raw files on a cartridge are hard to interpret a year later without context. I would package each archived milestone with a plain text inventory that ties the artifacts together under one project and release identifier. Record which repository revision prepared the dataset, which file defines the validation split and which headline metrics came from that run. Use the same identifier in your offline catalog and release notes so an operator can locate the right cartridge without guessing.

As with any backup, keep archive creation, integrity verification and application recovery separate. Writing the milestone package to tape creates the archive. Verifying file paths and checksums against a separately stored manifest confirms intact bytes. Application recovery means loading the restored model in a clean environment and running the reference input to see whether the output matches expectations. Be realistic about reproducibility limits too: even with intact artifacts, changes in GPU hardware, drivers or numeric libraries can subtly shift outputs over time.

## What to keep off tape

Not every file produced during training deserves a five-year shelf life. If your training loop writes a checkpoint every 20 minutes, archiving every intermediate snapshot to tape will burn through cartridges and operator hours quickly. Keep recent rolling checkpoints on fast disk so you can recover from a mid-run crash, and reserve offline tape for expensive milestones and released models. You can model how selective retention changes media counts with our [backup calculator](/backup-calculator), or weigh disk retention against tape in our [LTO versus hard drive guide](/why-tape/lto-vs-hdd).

Before locking source datasets onto offline media, review licensing terms, retention limits and deletion obligations. Removing a single person's record from an immutable tape archive is painful if legal retention rules were ignored upfront. Keep API keys, tokens and credentials out of the archive package, and manage encryption recovery keys separately from the cartridges. For common operational questions about cartridge life and handling, check our [tape Q&A](/tape-q-and-a).

**Choose one release this week.** Ask a colleague who did not run the training job to locate the exact evaluation split, labels and scoring code that produced its published metric.

SOURCES:
- https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html
