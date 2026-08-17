---
name: heading-structure-extractor
description: >
  Extracts the literal H2-H6 heading structure of each page in a list of
  URLs — exact heading text and nesting as it appears in the HTML, not a
  paraphrase — and writes one Markdown file with a nested outline per URL.
  Use whenever the user hands over multiple URLs (especially commercial
  pages for banking/financial products — loans, mortgages, deposits, cards,
  insurance) and wants to see or compare their content structure/architecture:
  "проанализируй структуру заголовков этих страниц", "собери H2 с этих url",
  "какая структура у конкурентов", "разбери страницы по заголовкам h2 h3",
  "content structure of these pages", "h2/h3 breakdown of these URLs", or
  any request to map out sections/headings across several pages for a
  content brief, SEO structure audit, or competitor comparison — even if
  the user doesn't say "heading" or "структура" explicitly, e.g. "что за
  разделы у конкурентов на странице про ипотеку".
---

# Heading Structure Extractor

## What this skill does

Given a list of URLs, extracts the literal `<h2>`-`<h6>` heading structure
of each page — exact text and nesting, not a summary — and writes one
Markdown file with a per-URL outline. Useful for comparing how commercial
pages (bank/finance product pages especially) organize their content: which
sections a set of competitor pages cover, in what order, and at what depth,
to inform a content brief or structure audit.

This is a literal DOM extraction, not an LLM reading of the page. Headings
are structural facts (a heading either exists in the HTML or it doesn't) —
asking a model to "list the headings" from a rendered/summarized read risks
paraphrasing, dropping, or merging them. The bundled script parses the real
HTML tags instead, so the output is exactly what's on the page.

## Step 1 — Extract headings (one script call for the whole batch)

Run the bundled script once, passing every URL as an argument:

```bash
python3 <skill-path>/scripts/extract_headings.py <url1> <url2> <url3> ...
```

It fetches all URLs in parallel with a realistic browser User-Agent, parses
the raw server-rendered HTML for `h2`-`h6` tags in document order — skipping
anything inside `nav`/`header`/`footer`/`script`/`style` so site chrome
(menus, footers) doesn't leak in as if it were page content — and prints a
JSON array to stdout, one object per URL in the given order:

```json
{"url": "...", "status": "ok", "heading_count": 5, "markdown": "## url\n- H2: ...\n  - H3: ..."}
{"url": "...", "status": "error", "reason": "...", "markdown": "## url\n⚠️ Не удалось получить содержимое — ..."}
```

The `markdown` field already has the heading levels nested correctly (a
heading nests under the nearest preceding shallower heading — so an H2
followed directly by an H4, with no H3 in between, still nests just one
level deep, not four). Use these blocks as-is for the output file; don't
re-derive the nesting by hand.

## Step 2 — Recover pages the script couldn't reach

A `status: "error"` entry means one of two different things — read the
`reason` to tell them apart:

- **A real HTTP failure** (404, 403, timeout, connection error) — nothing
  more to try, keep the reason as-is.
- **No H2-H6 found in the server HTML.** This is common on banking/finance
  sites, which often render content client-side via JavaScript (React/Vue
  SPA) or sit behind a bot-blocking interstitial — the script only sees
  what the server sends before JS runs, so an empty result here is expected
  behavior, not a bug in the script.

For the second case, check whether a browser-automation tool (e.g.
Playwright) is available to you in this session. If it is: navigate to the
URL, wait for the page to finish rendering, and read the headings from the
fully-rendered DOM/accessibility tree instead — apply the same nesting rule
as the script (nest under the nearest preceding shallower heading). If no
browser tool is available, or the browser fetch also comes back empty,
leave the URL in the failed list. Mention the limitation once in your final
chat reply (e.g. "N pages needed JS rendering and couldn't be read without
a browser tool — install the Playwright plugin to cover these too"), not
once per failed URL.

## Step 3 — Assemble the file

**Write the result to a Markdown file** — don't just paste the outline into
the chat reply. This skill runs standalone; don't merge its output with
any other skill's file. Keep URLs in the order they were given:

```markdown
# Структура заголовков: <тема батча, или дата, если тема неочевидна>

## https://site.ru/page-1
- H2: Условия кредита
  - H3: Процентная ставка
  - H3: Требования к заёмщику
- H2: Как оформить
  - H3: Онлайн-заявка

## https://site.ru/page-2
⚠️ Не удалось получить содержимое — HTTP 403
```

Save it in the current working directory unless the user names a different
location; pick a filename reflecting the batch (e.g.
`headings-ipoteka-konkurenty.md`), or ask if it's unclear.

**In the chat reply**, don't repeat the whole outline — confirm the file
path, report how many URLs succeeded vs. failed (with a one-line reason
for the failures, grouped, not per-URL), and note once if the browser
fallback was needed/unavailable.
