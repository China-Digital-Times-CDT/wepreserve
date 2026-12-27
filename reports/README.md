# How the archive is watched and examined

**Scouting** looks for what is new. **Examining** reads what we already
published. They run on separate days, so neither is rushed. (Until 26 Dec 2026
one Monday run did both. Its last runs took under a minute and skipped most of
the source links and live issues.)

| When (Hong Kong time) | Type | What | Where it runs |
|---|---|---|---|
| Daily 20:37 | Scout | One breaking story at a time (now Jimmy Lai's health); switched off when it settles | cloud |
| Monday 08:05 | Scout | News and every live issue: steps 5 and 5b | cloud, `trig_012tTw8jyryo5sg4YkryUYew` |
| Wednesday 10:00 | Examine | A fixed quarter of the pages, read in full: steps 2 to 4 | cloud, `trig_01SruxAY8waqN5qoZCnWrR4z` |
| First Wednesday of the month | Examine | Also structure (step 3), settled stories, `annual` tickets and anniversaries in the next five weeks | same task |
| Weekly | Scout | Single-story watches ([table](#watch-routines-report-only)) | cloud |
| Saturday 10:00 | Both | Next history chapter (#63), and two claims of the newest chapter re-checked | cloud, `trig_01XtsbBcyEWruoQn3fHnFsk5` |
| Thursday 10:00 | In depth | One open question from the published history chapters (#63), traced to primary records | cloud, `trig_0119pq9H6KJd3pPzvGh5YcbQ` |
| 1st of the month | Preserve | Screenshots of at-risk sites (#44) | our server |

**Task instructions** are in [`tasks/`](tasks/): `scout.md` (Monday), `examine.md` (Wednesday), `history.md` (Saturday), `history-deep.md` (Thursday). The scheduled tasks read them from `main`, so edit them there. The run log shows only the last message of a run, about 1,900 characters, so each task ends with a compact list of findings.

**This week's pages:** `python3 scripts/examine_batch.py`. Each page has a fixed
group, so every page is read once every four weeks. Add `--links` to test the
pages' outside links. That must run on our server, because cloud sessions cannot
reach outside sites. It separates dead links from sites that refuse automated visits.

**Delivery.** Every cloud task **reports and never edits**: no commits, pull
requests, issues or documents. The report is the run's final message, plus one
push notification. To act on it, read the run (`RemoteTrigger`, `list_runs`,
then `get_run_log`), open the sources in full, fix the pages in a local checkout
and push to `main`. A finding is repeated until the page records it. A report
must list what it did **not** check; "no change" is only for things really searched.

## The steps

1. **Read latest `main`** (read-only; never push).
2. **Deterministic checks** — run `python3 scripts/check_archive.py`:
   broken wikilinks (incl. reversed `[[Alias|target]]` order and case
   mismatches), missing frontmatter, stale "due/expected <Month YYYY>" lines
   whose date has passed, hub pages missing a Sources/香港中文報道 block,
   and orphan pages. It **also** reports **📸 screenshot-archive freshness**
   (#44) from the committed `reports/screenshot-index.json` — per curated site:
   fresh / 🟡 stale (no snapshot in >40 days — the monthly capture may have
   lapsed) / 🟠 residential-pending (e.g. hkja, needs a residential-IP run) /
   ⚫ gone (a `retired` site that went off the grid — final snapshot kept, **not
   traced further**, never flagged stale). Surface stale/pending in the digest.
3. **Structure** — is the archive's shape intact? Hubs should lead to their
   subpages and subpages back to a hub (the *monumental-hub-over-person-pages*
   discipline — comprehensive theme/event hub first, persons branching
   beneath). Flag: orphan or dead-end pages (no inbound/outbound links),
   `#jump-to` / table-of-contents anchors that no longer resolve, subpages
   that have outgrown their hub's summary, and any hub whose "Quick links" no
   longer match its real children.
4. **Coherence, quality & references** — read the core hubs and key subpages
   and judge them as writing *and* as a record:
   - **Coherence** — cross-page contradictions (a date, death toll, name
     romanisation, or count that disagrees between two pages); placeholder /
     TODO leftovers; broken markdown; awkward, overlong, or now-stale
     sections.
   - **References** — does every substantive claim carry a source? Do the
     links still resolve (dead/404, moved)? Do sources follow house rules —
     a *range* of real international journalism (HKFP, SCMP, AP, Reuters, CNN,
     Al Jazeera, Guardian, BBC, RFA) plus Traditional-Chinese HK outlets (The
     Witness/法庭線, InMedia/獨立媒體, 端傳媒, zh.wikipedia)? Two tiers to keep
     separate: **never** cite PRC/HK *state or Party* media (大公報, 文匯報,
     China Daily, Global Times, Xinhua, TVB, guancha) — not as a source for
     anything. **Use sparingly** the big commercial HK outlets whose
     independence is contested (HK01, 星島/Sing Tao, sina): fine for a plain
     local fact that corroborates a better source, but not the sole or lead
     source for a contested or political claim. Are images freely-licensed,
     self-hosted under `vault/assets`, and attributed (never hotlinked
     news-agency photos)?
5. **Content scouting — lineage first, then relevance.** For each core topic
   search roughly the last 7–10 days for developments (rulings, sentencings,
   arrests, closures, new films/reports/collections, significant analysis).
   **Before flagging an item as missing, grep the vault to confirm it isn't
   already covered.** Then sort every genuine candidate into two buckets:
   - **🧬 Lineage (priority).** The development *continues a thread the
     archive already tells* — a person, case, outlet, event or site that
     already has a page or a section (e.g. a new sentencing for someone on
     `faces-of-the-crackdown`, a fresh ruling in `hong-kong-47`, a fire-case
     development, a press-freedom closure). These almost always belong in the
     archive; name the exact target page/section to extend.
   - **🔗 Relevance (judgement).** Genuinely new but adjacent — a story that
     fits the archive's mission but has no existing thread yet. Flag it with a
     recommendation: fold into an existing hub, open a new page/section, or
     add to the watchlist and wait for it to develop.
   Every candidate carries **source(s)** per the step-4 sourcing rules.
   - **5b. Live-issues review.** The archive's continuously-watched topics
     are tracked as GitHub issues carrying the **`live`** label (see
     [Live issues](#live-issues) for the full convention). Fetch the open
     live issues
     (`https://api.github.com/repos/China-Digital-Times-CDT/wepreserve/issues?state=open&labels=live&per_page=100`,
     unauthenticated read is fine for this public repo). For **each** live
     issue — it names its vault page and its watch routine — grep the vault
     for what already exists and research the last ~1–2 weeks for
     developments, then classify it as exactly one of: **🆕 new** (a sourced
     development since last review — name the exact page/section to extend and
     the source), **🔭 now retrospectable** (the thread has settled — a
     deepening research pass is due; name the gaps, and for an `active-watch`
     item note its cloud routine can now be disabled), **⏸ no change**
     (nothing material this week), or **✅ mature** (the page is comprehensive
     and only needs the regular examination — the issue can be closed). Then,
     *separately*, scan the remaining open issues that do **not** carry `live`
     but propose a new hub/page or a long-running collection: if one has now
     accumulated enough material to earn a page (a second case, a landed
     ruling, a cluster of titles), flag it **▶ promote** — recommend adding
     the `live` label and building, naming the material that justifies it;
     otherwise leave it waiting. Purely mechanical issues (a CI bug, a one-off
     fix) are out of scope. The point is to let topics mature on their own
     cadence and act only when one has earned the work.
     The open **`annual`** issues are read on the first Wednesday of the
     month instead. See [Annual tickets](#annual-tickets).
6. **Report** as described under Delivery, most serious first, with a coverage
   table: every issue (Monday) or every page (Wednesday), checked or not.

## Page status stickers

Every `sites.*` page carries a **status sticker** — a coloured pill at the top
showing the *subject's* real-world state (**not** our archiving progress, which
stays as the terse `(State: …)` line inside `## Archives`). It is driven by a
`status:` frontmatter field — so it stays machine-readable (the watchlist #51
can read it) — and styled centrally by `scripts/status_pills.py`, which writes
one fixed inline style per status, so the design can't drift into the way the
old `(State:)` strings did. (`header.html` holds the same rules, but they only
apply until the page's scripts load; see the step below.)

Controlled vocabulary (`status:` value → pill):

- `live` 🟢 **Live** — operating, not under acute threat (e.g. overseas NGOs).
- `atrisk` 🔴 **At risk** — operating under visible pressure (raids, audits, arrests, funding cut-off).
- `gone` ⚪ **Gone** — disbanded, shut, or defunct.
- `blocked` 🟠 **Blocked** — site blocked/offline but the org still exists.

Snippet (first line of the body, after the frontmatter) — change the modifier
class, the label, and the `status:` field together:

```
<span class="shko-status shko-status--gone">Gone</span> <span class="shko-status__note">disbanded 29 Jun 2025</span>
```

Then run `python3 scripts/status_pills.py --write`: it adds the pill's look
**inline** (keeping the classes). This is required: the site's Next.js template
rebuilds `<head>` when the page loads and drops the `<style>` from
`header.html`, so a pill styled only by class shows as plain text.
`--check` exits 1 if any pill lacks its inline style.

The note is a short plain-text detail (when/why). Colour never carries meaning
alone — the word does — so it degrades gracefully if the CSS ever fails to load.

## Live issues

A **live issue** is a GitHub issue that tracks a topic the archive is
*actively watching and growing* — not a task that closes when a unit of work
is done, but a standing thread the Monday scout (step 5b) reviews. This is how
pages improve on a cadence: each live issue asks, every Monday, *what's new?*
and *is this now settled enough to deepen?*

**The convention:**

- Label the issue **`live`**. It stays **open by design**; it closes only when
  the page is mature (then only the weekly audit tends it).
- Add exactly one **status** sub-label:
  - **`active-watch`** 🔴 — fast-moving; a cloud routine is watching the
    story (HK47 final appeal, M+/culture, the Pillar ruling). The issue
    records the routine id so it can be disabled when the story resolves.
    See [Watch routines](#watch-routines-report-only).
  - **`growing`** 🟡 — being built out from research/submissions (the banned-
    books registry, the Cantonese collection). Matures as material accrues.
  - **`retrospectable`** 🔭 — the event has settled; the next move is a
    *deepening research pass* to make the page comprehensive (Joshua Wong,
    after sentencing became final). Its watch routine, if any, is disabled.
- The body links the issue's **vault page**, its **watch routine** (if any),
  and its **captured evidence** (R2 keys), plus *what each cycle checks* and
  *when it closes*.
- **Umbrella / independent.** A collection with several threads is an umbrella
  live issue with a task-list of sub-watches (e.g. *Fire 2025* → anniversary,
  criminal case, full report); a standalone topic is an independent live issue.

**The lifecycle:** a plain proposal issue → (enough material accrues) → the
weekly review flags **▶ promote**, it gains `live` + `growing` and a page is
built → **`active-watch`** while a routine or the news cycle feeds it →
**`retrospectable`** once it settles, for a deepening pass → **closed** when
the page is mature. The registry at any moment is
`gh issue list --label live`.

### Watch routines (report-only)

Since 22 Dec 2026 every watch routine **reports and never edits**, like the
weekly check. Cloud sessions have no write access to this repo (pushes fail
with a 403), so the HK47 watch lost the same edit on 16, 19 and 22 December.
They also cannot open most news sites, so a finding is a **lead** that rests on
search summaries.

| Story | Issue | Routine |
|---|---|---|
| Hong Kong 47 final appeal | #52 | `trig_01S8FbTeVwYAVUA3G1yapADr` |
| Culture Under Control (M+) | #45 | `trig_01ADYdTNwkEKtHEoKHbwQhxL` |
| Pillar of Shame ruling | #47 | `trig_01FASCqLfqe4YbA3BAMuPxzZ` |
| Jimmy Lai's health (daily, temporary; since 22 Dec 2026) | #58 | `trig_01REemaTANEKXohDmrqfJzza` |

The **history study** (`trig_01XtsbBcyEWruoQn3fHnFsk5`, Saturdays 10:00 Hong Kong
time, since 26 Dec 2026) works the same way. Each week it researches the next
unwritten chapter in #63 from open materials, re-checks two claims on the newest
chapter, and reports a brief. The page is written locally after opening the
sources in full.

The **in-depth history study** (`trig_0119pq9H6KJd3pPzvGh5YcbQ`, Thursdays 10:00 Hong Kong
time) goes back over published chapters. Each run takes the first unticked item
under "Questions for in-depth study" in #63 and follows it to the primary records
and to historians who disagree. Tick the question once the page is updated, or once
we have recorded that the evidence does not settle it.

Since 23 Dec 2026 all four prompts require WebSearch mode `extended` (the
`standard` mode misses recent reports: the Culture watch missed M+'s 14 Nov
explanation for five weeks) and a self-check. If the results lack a report
from a known date, the run must say `SEARCH FAILED, not checked`, never
"no change".

A finding arrives as a push notification starting "… watch: NEW", and is
repeated every run until the page on `main` records it. If the notification has
gone, read the run itself: `RemoteTrigger` → `list_runs`, then `get_run_log`.
Then open the full articles locally (`scripts/fetch_extract.py`), update the
page, push, and log the outcome on the live issue.

### Annual tickets

**`annual`** (a label used alongside `live` or on its own) marks a
**calendar ticket**: a recurrence on a long cycle, such as the HKJA
press-freedom index each December (#54) or the Wang Fuk Court fire anniversary
each 26 November. The issue stays open between cycles, names its **window**
(month, and day where fixed), and says what to capture when it opens, with a
**log of editions** at the bottom. The first Wednesday examination of the month
raises it when the window opens within five weeks. After each capture, append a log bullet and keep the issue open.

## Preserved records (document fingerprints)

A **primary document** (a government annex, court filing, expulsion order,
sanctions designation, or a social post that could vanish) is preserved as a
file plus a fingerprint, **not re-hosted**:

1. **Store the file privately** in the R2 master bucket:
   `shko/legal/<topic>/YYYY-MM-DD_<issuer>_<short-desc>.pdf` (social posts:
   `shko/social-media/<person>/…`). Keep it private by default. A public
   mirror is a deliberate, separate decision.
2. **Fingerprint it.** Run `sha256sum` locally, upload, then check the
   remote copy with `rclone cat r2:shko/<key> | sha256sum`. Append the
   line to that folder's `SHA256SUMS.txt` (one per folder).
3. **Mark it on the page, and list the code elsewhere.** Never print a
   SHA-256 on a page: it gets in the way of reading. Put this straight after
   the source link, then run `python3 scripts/status_pills.py --write`:

   ```html
   <a class="shko-preserved" href="https://github.com/China-Digital-Times-CDT/wepreserve/blob/main/reports/preserved-records.md#SECTION" title="We keep a dated copy. Click for its fingerprint, which shows whether a file has changed.">📄 [preserved]</a>
   ```

   Add the date, source link and **full** SHA-256 to
   [preserved-records.md](preserved-records.md), under the section the mark
   links to. **[preserved]** is for open or official documents;
   **[archived]** (below) is for copyrighted ones we can't share yet.
4. **No mugshots or wanted notices.** Preserve text annexes and filings.
   Never republish police notice imagery. Where an official item has no PDF
   (an inline press release), capture the page as a WACZ or screenshot and
   fingerprint that instead.
5. Record the R2 key and the hash in the topic's live issue as well, so the
   evidence trail survives outside the vault.

### Copyrighted sources: the [archived] mark

For a speech, article or web page whose copyright belongs to someone else:

1. Save the text, HTML and screenshot privately in R2, with `SHA256SUMS.txt`.
2. On the page, give the original link and short quotations only, and add
   **[archived]** linking to **#60**. An Internet Archive link is labelled
   "Internet Archive copy", so the two are never confused. Do not
   explain the mark on the page: its hover text and #60 do that. Write it as
   below, then run `python3 scripts/status_pills.py --write`, which gives it
   its green highlight:

   ```html
   <a class="shko-archived" href="https://github.com/China-Digital-Times-CDT/wepreserve/issues/60" title="We hold a full copy. It is not public until the copyright owner agrees.">🔑 [archived]</a>
   ```
3. Register it. The list of copies is **generated, never typed**:
   [reports/archived/](archived/README.md), one file per month.

   ```sh
   # one page, captured with the real browser (adds a tiny public thumbnail)
   xvfb-run -a .capture-venv/bin/python scripts/capture_stealth.py '<url>' --name NAME --wait 60
   python3 scripts/build_archive_register.py --add NAME --issue

   # everything cited but not yet saved
   .capture-venv/bin/python scripts/capture_refs.py --text --r2 --new --force --out <temp dir>
   python3 scripts/build_archive_register.py --sync --write --issue
   ```

   `check_archive.py` prints how many citations still have no saved copy.
   Before `--add`, crop or blur news-agency photos, mugshots and private
   people in the top part of the screenshot: that part becomes the thumbnail.
4. Publish the full copy only when the owner has agreed. Record the consent
   in #60 and in `reports/archived/permissions.json` first. "Public to read" is not permission to republish.

## Core topics

background · book-censorship · faces-of-the-crackdown (+ person pages) ·
films · glory-to-hong-kong · hong-kong-47 · hong-kong-fire-2025 (+ subpages)
· press-freedom · statues · tiananmen-vigil · the Alliance / 8964 · the
preserved-sites index.

## Known pending events to watch

Keep these from going stale — update the relevant page when they land:

- **Pillar of Shame** confiscation ruling (separate routine already watches `statues.md`).
- **Wang Fuk Court fire** — the Independent Committee's **redacted** report was published **29 Oct 2026** (recorded on `hong-kong-fire-2025.report`); now watch for any **further release / de-redaction** of the full report after the criminal prosecutions, the yearly **26 Nov anniversary** (calendar ticket #57; the 2026 routine is disabled, its window recorded on `hong-kong-fire-2025.anniversary`), the **criminal case** (next hearing 14 Jan 2027, issue #46), the **China Status director's case** (West Kowloon, 21 Jan 2027), and the government's reform/accountability follow-through.
- **Wong On-yin (王岸然)**: verdict **13 Jan 2027** (`hong-kong-fire-2025.activism`).
- **Jason Kong** (fire petition organiser) fraud trial.
- **Pinyin typing in primary schools**: final curriculum, planned for 2028/29 (`cantonese`, issue #33).
- **Jimmy Lai confiscation judgment**: hearing 30 Nov–1 Dec 2026, judgment reserved, due by about **1 Jun 2027** (issue #58; recorded on `faces-of-the-crackdown.jimmy-lai`).
- ***Dark Flame* (污雲密埔)**: PTS+ streaming (Taiwan only) ends **17 Mar 2027**. After that, change "streams free … until" on `films` to past tense, and note any new screening or release route. The programme page is preserved (`r2:shko/films/dark-flame/`).
- **Margaret Ng / Bar Association** — High Court judgment on the Bar ExCo's judicial review (HCAL1407/2026) seeking to overturn the tribunal that cleared her; heard 9 Nov 2026, reserved (within 6 months). See issue #39.
- **EU** — whether the Council acts on the Parliament's sanctions call (the Parliament's resolution is already recorded on `sites.hka`).
- *(Resolved — recorded, kept here briefly so the scout doesn't re-flag them): Joshua Wong second-charge sentencing = 10 years, 5 Nov 2026, on `faces-of-the-crackdown.joshua-wong`. Ronson Chan CFA leave refused 6 Nov 2026, on `sites.hkja`. Jimmy Lai NSL case = 20 years, sentenced 9 Feb 2026, no appeal (team confirmed 5 Mar 2026), on `faces-of-the-crackdown.jimmy-lai`.)*

## Improving it over time

Ideas: a persistent watchlist so the scout only surfaces new items, and
`examine_batch.py --links` on a weekly schedule on our server.
