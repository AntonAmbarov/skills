---
name: page-strengths-weaknesses-extractor
description: >
  Analyzes commercial pages (banking/financial product pages especially —
  loans, transfers, deposits, cards, insurance) from a list of URLs and
  diagnoses each page's strengths and weaknesses independently, along three
  angles: marketing/persuasiveness, informational completeness, and
  content-level usability (structure and clarity, not visual layout or
  page speed). Pure diagnosis — no fix recommendations. Saves one Markdown
  file with a per-URL breakdown. Use whenever the user gives multiple URLs
  and wants to know what works and doesn't on each page: "оцени сильные и
  слабые стороны этих страниц", "разбери эти коммерческие страницы",
  "что хорошо и что плохо на этих сайтах", "проанализируй продающие
  качества страниц", "audit these landing pages", or any request to
  evaluate/critique a batch of commercial pages — even if the user doesn't
  say "strengths/weaknesses" explicitly, e.g. "как эти страницы смотрятся
  с точки зрения продаж и удобства".
---

# Page Strengths & Weaknesses Extractor

## What this skill does

Takes a list of commercial-page URLs, reads each page independently, and
diagnoses its strengths and weaknesses along three separate angles:

1. **Маркетинг и продажи** — persuasiveness: clear value proposition,
   concrete backed-up claims, trust signals, CTA clarity, objection
   handling.
2. **Информативность** — completeness and concreteness of the practical
   details a user actually needs (fees, limits, timelines, requirements),
   and whether anything reads as vague or hidden.
3. **Удобство для пользователя** — usability *as expressed in the content
   itself*: logical structure, scannability, how many steps/fields a
   process appears to take based on the text, whether help (calculators,
   FAQ) is embedded in-page. This does **not** cover actual rendering,
   page speed, or mobile layout — this skill only reads fetched HTML/text,
   it doesn't render the page, so visual/performance UX is out of scope.

Each URL is diagnosed on its own — this is not a comparison between pages,
so don't say "page A is stronger than page B." And it's diagnosis only:
list what's good and what's bad, don't propose how to fix it — that's a
different task the user can ask for separately if they want it.

## Step 1 — Fetch and diagnose per page

For each URL, first try `WebFetch` with the analysis prompt below. Fetch
pages in parallel (multiple `WebFetch` calls in the same message) — every
page is diagnosed independently, so there's no ordering dependency.

**If `WebFetch` comes back empty, with only a `<title>`, with a CAPTCHA/login
wall, or with an obvious error (503, redirect loop) — don't give up on that
URL yet.** Fall back to fetching it directly, e.g. via `Bash` with `curl -sL
-A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
<url>` (a realistic desktop user-agent header gets past a lot of naive
bot-blocking that WebFetch's default client trips), then read the raw HTML
yourself and apply the same analysis. Only mark a URL as failed once a real
fetch attempt has genuinely failed — e.g. an actual login wall, or content
that's truly client-side-rendered with no server HTML to read at all.

Use an analysis prompt along these lines, adapted to the product at hand:

```
This is a commercial page for a banking/financial product or service.
Evaluate it from three independent angles and list concrete observations
for each — things actually present or missing on THIS page, not generic
praise or criticism that could apply to any page.

1. Маркетинг и продажи: Есть ли чёткое, понятное предложение/выгода?
Подкреплены ли обещания конкретными цифрами и фактами, а не общими
фразами ("выгодно", "быстро" без цифр)? Есть ли сигналы доверия (лицензии,
регуляторные данные, число пользователей, отзывы, гарантии)? Заметен ли
явный призыв к действию, и не перегружена ли страница конкурирующими
между собой CTA? Отработаны ли вероятные возражения пользователя?

2. Информативность: Раскрыты ли ключевые практические детали — комиссии,
лимиты, сроки, требования к документам, ограничения? Даны ли точные
цифры или всё расплывчато? Есть ли ответы на частые вопросы? Есть ли
признаки недосказанности (мелкий шрифт, "уточняйте у оператора" вместо
конкретики)?

3. Удобство для пользователя (по структуре и подаче текста — вёрстка,
скорость и мобильная версия не оцениваются, это вне зоны видимости):
Логична ли последовательность блоков (суть и выгода — в начале, детали —
дальше, а не наоборот)? Легко ли ориентироваться (понятные заголовки,
короткие абзацы, а не сплошной текст)? Сколько шагов/полей требует
процесс заявки/расчёта, если это видно из текста? Есть ли встроенные
в контент помощники (калькулятор, сравнение тарифов), не требующие
перехода на другую страницу?

For each angle, list genuine strengths (mark each "✅") and genuine
weaknesses (mark each "⚠️") grounded in what's actually on this page. If
an angle has nothing notable, say so briefly instead of inventing filler
points. Do not suggest fixes or improvements — this is diagnosis only.
Write in the same language as the source page.
```

## Step 2 — Write to file, and report back

**Write the result to a Markdown file** (don't just paste it into the chat
reply). This skill runs standalone; don't merge its output with any other
skill's file. Save it in the current working directory unless the user
names a different location; pick a filename reflecting the topic (e.g.
`swot-perevody-kazahstan.md`), or ask if it's unclear. Structure the file
as one section per URL, in the order given:

```markdown
# Сильные и слабые стороны страниц: <тема>

## https://site.ru/page-1

**Маркетинг и продажи**
- ✅ ...
- ⚠️ ...

**Информативность**
- ✅ ...
- ⚠️ ...

**Удобство для пользователя**
- ✅ ...
- ⚠️ ...

## https://site.ru/page-2
⚠️ Не удалось получить содержимое — <reason>
```

**In the chat reply**, don't repeat every point — confirm the file path,
report how many URLs were fetched vs. failed, and give a one-line overall
impression per page or across the batch. Mention once, only if relevant,
that usability here reflects content structure only, not actual rendering
or page speed.
