---
name: content-thesis-extractor
description: >
  Extracts a list of meaningful theses — concrete facts, entities, numbers,
  claims, with filler/marketing fluff stripped out — from each page in a
  list of URLs, independently per page, and saves them to a Markdown file
  as one bulleted list per URL. Use whenever the user gives multiple URLs
  and wants to know what each page actually says: content audits, reading
  several competitor or reference pages in bulk without opening each one,
  pulling the key points out of one or more articles, or building a
  per-source fact list. Trigger on requests like "проанализируй эти ссылки
  и выпиши тезисы по каждой", "что говорит каждая из этих страниц", "сделай
  выжимку фактов с этих сайтов", "extract the key points from each of
  these pages", or any task that hands over a list of links expecting a
  structured per-page digest back — even if the user doesn't use the word
  "тезис" or "thesis" explicitly.
---

# Content Thesis Extractor

## What this skill does

Takes a list of URLs, reads each page independently, and produces one
Markdown file with a per-URL bulleted list of theses — the concrete,
checkable content that page carries (facts, numbers, entities, procedural
steps, claims) — with filler, boilerplate, and marketing fluff stripped
out. Each URL gets its own list built only from what that page says; pages
are not compared, merged, or deduplicated against each other. This makes
the output a straightforward per-source fact sheet, useful when the user
wants to read the substance of several pages at once without opening each
one, e.g. auditing what a batch of competitor pages actually claims.

## Step 1 — Fetch and extract per page

For each URL, first try `WebFetch` with a prompt that pulls out thesis
candidates from that one page. Fetch pages in parallel (multiple
`WebFetch` calls in the same message) — every page is processed
independently, so there's no ordering dependency between them.

**If `WebFetch` comes back empty, with only a `<title>`, with a CAPTCHA/login
wall, or with an obvious error (503, redirect loop) — don't give up on that
URL yet.** Fall back to fetching it directly, e.g. via `Bash` with `curl -sL
-A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
<url>` (a realistic desktop user-agent header gets past a lot of naive
bot-blocking that WebFetch's default client trips). Read the raw HTML
yourself and pull the article text out of it, ignoring nav/footer/script
tags. Only mark a URL as failed once a real fetch attempt (not just the
first WebFetch call) has genuinely failed — e.g. the content is behind an
actual login wall, or truly client-side-rendered with no server HTML to
read at all.

Use an extraction prompt along these lines, adapted to the topic at hand:

```
Read this page and list every standalone statement that carries concrete,
checkable content: facts, numbers, dates, names, procedures/steps, prices,
conditions, definitions, cause-effect claims. Include anything with real
informational weight, not just numeric facts — a step in a process or a
plain-language definition counts too.

Exclude: navigation/menu text, ads, calls-to-action ("оставьте заявку",
"узнайте больше"), generic marketing praise with no checkable content
("мы лучшие", "быстро и удобно" with nothing backing it), boilerplate
disclaimers, and duplicated statements within the same page.

Write each statement as SHORT as possible while keeping it checkable and
standalone — a compact phrase or clause, not a full flowing sentence. Cut
filler words, hedges, and restated context. Aim for well under 15 words
where the content allows it. Keep numbers, names, and specifics exactly as
stated — don't round or paraphrase them away; brevity comes from cutting
words around the fact, never from cutting the fact itself. Write in the
same language as the source page.
```

## Step 2 — Write to file, and report back

**Write the result to a Markdown file** (don't just paste the lists into
the chat reply). This skill runs standalone; don't merge its output with
any other skill's file. Save it in the current working directory unless
the user names a different location; pick a filename that reflects the
topic (e.g. `theses-perevody-kazahstan.md`), or ask if it's unclear.
Structure the file as one section per URL, in the order the URLs were
given:

```markdown
# Тезисы по страницам: <тема>

## https://site.ru/page-1
- Тезис 1
- Тезис 2
- Тезис 3

## https://site.ru/page-2
⚠️ Не удалось получить содержимое — <reason>
```

Each bullet stands on its own — don't number or group them further unless
the user asks for it.

**In the chat reply**, don't repeat every thesis — confirm the file path,
report how many URLs were fetched vs. failed (with a brief reason for
failures), and give a one-line preview of what stood out per page or
across the batch.
