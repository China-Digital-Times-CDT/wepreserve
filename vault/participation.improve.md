---
id: jvtsr2dzltzyk0lu7ptb5iw
title: Improve the Archive
desc: How to correct, translate or add pages, report a problem, and mirror the whole archive.
updated: 1798384961175
created: 1798384961175
nav_order: 4
---

Parent: [[Participation|participation]]

The whole site is plain Markdown in a [public repository](https://github.com/China-Digital-Times-CDT/wepreserve). Corrections, context, translations and new pages are all welcome, and every change is reviewed before it goes live.

> ⚠️ **Stay safe.** Read [[Protect yourself|participation#protect-yourself]] before you start. Git stores a name and email address in every commit, and they stay public. Set both to your anonymous account before you commit.

## Fix or add a page

1. Find the page in [`vault/`](https://github.com/China-Digital-Times-CDT/wepreserve/tree/main/vault). Each page is one Markdown file.
2. Edit it and [open a pull request](https://github.com/China-Digital-Times-CDT/wepreserve/pulls). Please link a source for each fact.
3. Put images in [`vault/assets/`](https://github.com/China-Digital-Times-CDT/wepreserve/tree/main/vault/assets), with the credit and licence in the caption. Remove hidden metadata first.

Please don't edit `docs/`: the site is built from `vault/`.

## Report a problem

Dead link, broken image, replay viewer that won't load, or a wrong fact? [Open a bug report](https://github.com/China-Digital-Times-CDT/wepreserve/issues/new?template=04-bug-report.md).

## Translate

Translations between Chinese and English are especially useful. Send them as a pull request, like any other edit.

## Mirror the archive

Anyone can keep a copy, so that no single takedown can erase it:

```
git clone https://github.com/China-Digital-Times-CDT/wepreserve.git
```

This copies the pages, their images and their full history. Large captures are stored elsewhere and aren't included.

## See how it changes

The [[Design Log|participation.design-log]] records how pages are restructured over time, and why.
