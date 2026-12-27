---
id: uil09kp0vfvyqe1esdag6hf
title: Archive It Yourself
desc: How to save a single web page or a whole website before it disappears, using free tools.
updated: 1798384961175
created: 1798384961175
nav_order: 2
---

Parent: [[Participation|participation]]

You can save a page in a minute with a browser, or a whole site with a crawler.

> ⚠️ **Stay safe.** Read [[Protect yourself|participation#protect-yourself]] before you start. Pages saved to the Internet Archive are public. A page saved while you're logged in can contain your name, account or messages, so check it before you share it.

## Save single pages

- **[Internet Archive](https://web.archive.org/save)**: paste a link and it keeps a public copy. We strongly suggest installing [its browser plugin](https://github.com/internetarchive/wayback-machine-webextension), which makes saving any page easy.
- **[Webrecorder ArchiveWeb.page](https://webrecorder.net/archivewebpage/)**: records pages as you browse them and keeps the copy on your own computer. Useful for pages the Internet Archive can't save.

## Save a whole site

This one is for developers. [browsertrix-crawler](https://github.com/webrecorder/browsertrix-crawler) runs in Docker and crawls a website from start to finish ([documentation](https://crawler.docs.browsertrix.com/)).

It can pack the result into a single file, a snapshot of the site on that date, in an open format called [WACZ](https://specs.webrecorder.net/wacz/1.1.1/).

## Next steps

- **Open what you saved:** [[Replay the archived files|howto.replay]].
- **Share it with us:** [[Submit material|participation#submit-material]]. WACZ files are usually too large for an issue, so describe it and we will arrange the transfer.
