---
name: task-article-tz
description: >
  Orchestrates seo-title-meta-generator, content-thesis-extractor,
  heading-structure-extractor, and keyword-checklist-normalizer to fill
  out a "ТЗ для статьи" brief (resources/Шаблон ТЗ для статьи.docx) for
  an informational article for Точка Банк's blog. Populates the article
  title, a fixed Общие требования checklist, Мета-теги (Title/Description/
  H1), a curated H2-by-H2 Примерная структура — each block with content
  wishes (framed as the questions it should answer) and, only where it
  genuinely helps scanability, formatting-element suggestions (table,
  list, «Важно», expert comment) — and a normalized keyword-coverage list.
  Every article is written for legal entities (юридические лица) who are
  candidates for Точка Банк's ВЭД (foreign-trade) services — that framing
  always applies, it's not something to ask about per task. Use whenever
  the user wants to prepare a brief/ТЗ for an article, says "составь ТЗ
  на статью", "сделай бриф под статью", "подготовь техническое задание
  для копирайтера", "накидай структуру статьи и мету", "нормализуй
  список запросов под ТЗ", or hands over a topic plus competitor URLs
  plus a ranked keyword list expecting a filled-out article brief back.
---

# Task: Article Brief for Точка Банк ВЭД blog (ТЗ для статьи)

## Fixed context — read before starting

Every article this skill produces a brief for is aimed at **юридические
лица** (legal entities) whose reason for reading is to become a customer
of **Точка Банк's ВЭД services** (внешнеэкономическая деятельность —
foreign trade/payments), and it will be published on **Точка Банк's
blog**. This is not a per-task question — it's always true, and it
governs every judgment call below:

- When curating facts/structure from competitor pages, keep what
  generalizes to a company's use case (SWIFT/correspondent-bank
  mechanics, required documents for legal entities — контракт, инвойс,
  ИНН, currency-control law, payment agents) and drop or reframe what
  only applies to individuals (family remittances, tourist cash pickup,
  personal card limits), even when that's the bulk of what competitor
  pages cover — most public "как перевести деньги в X" content is written
  for consumers, not businesses.
- Мета-теги and Заключение should read as addressed to a business
  decision-maker, not a private person.
- If a topic is genuinely ambiguous about B2B relevance (rare — most ВЭД
  transfer/logistics/customs topics are unambiguous), flag it and ask
  rather than guessing.

## What this skill does

Fills 4 parts of `resources/Шаблон ТЗ для статьи.docx`:

1. **[Тема статьи]** — the title, from the user's input.
2. **Общие требования** — a fixed checklist (Step 1), always the same,
   plus an optional pasted-in link list for interlinking.
3. **Мета-теги** — Title, Description, and H1 (Step 2), grounded in a
   rank-weighted read of competitor titles via `seo-title-meta-generator`.
4. **Примерная структура** — a curated sequence of H2 blocks (Step 3),
   each with content wishes and (where useful) formatting-element
   suggestions, built from competitor thesis/heading research plus your
   own judgment as a content + ВЭД subject-matter expert. Always closes
   with a fixed Заключение block.
5. **По крайней мере один раз должны встречаться следующие фразы** — a
   normalized, deduplicated version of a ranked keyword list the user
   supplies, via the `keyword-checklist-normalizer` skill (Step 4).

**«Составить текст для тега description»** already carries its own
static instruction bullet in the template ("составить краткое описание
статьи, объемом 150-200 знаков") — that's a leftover legacy instruction
line, not something this skill fills; leave it untouched. The template
has no "не раскрывать" section — scope control now happens through
curation in Step 3 instead.

## Step 0 — Gather inputs

Ask for whatever isn't already given:

1. **Тема статьи.**
2. **Список конкурентных URL**, in priority order (most representative /
   highest-ranking first). This single list feeds three things: the
   competitor-titles input to Мета-теги (Step 2), and both the thesis and
   heading research for Примерная структура (Step 3) — the order matters
   for Step 2's rank-weighting, so don't accept an unordered list without
   asking which one leads.
3. **Ранжированный список запросов/тематических слов**, от самого
   важного к второстепенным — feeds both the "основной запрос" used in
   Step 2 (its top item) and the keywords block in Step 4. The rank order
   drives the weighting and dedup order, same as before.
4. **(Optional) Список рекомендуемых ссылок на продукты банка** for
   interlinking. If given, it does double duty: append it as its own
   bullet in Step 1's checklist, and use the most relevant link as the
   Заключение block's CTA target in Step 3.

## Step 1 — Общие требования (static)

Always insert this exact list, unedited:

1. Использовать только достоверную информацию, при необходимости — со ссылкой на официальный источник (ЦБ РФ, госорганы, официальный сайт банка/сервиса)
2. Структурировать текст: подзаголовки (H2-H3), списки, таблицы там, где это уместно (тарифы, сравнения, пошаговые инструкции)
3. Приводить точные факты и цифры (ставки, лимиты, сроки, комиссии), без искажений и округлений «на глаз»
4. Не гарантировать условия, которые могут измениться (тарифы, лимиты) — указывать, что их стоит уточнять на момент обращения
5. Избегать «воды», штампов и немотивированного маркетингового языка — только конкретика
6. Текст должен быть уникальным (пройти проверку на антиплагиат)
7. Пошаговые инструкции оформлять нумерованным списком, перечисления — маркированным
8. Использовать перелинковку на страницы продуктов банка

If the user pasted a link list in Step 0, append item 9: "Рекомендуемые
ссылки для перелинковки: <url1>, <url2>, ...". If they didn't paste one,
stop at item 8 — don't invent placeholder links or ask again mid-flow.

## Step 2 — Мета-теги

1. **Определить основной запрос.** Use the top (highest-priority) item
   of the ranked keyword list from Step 0.3 — it's already the closest
   thing to real SEO-query data. If the topic phrase adds meaningful
   clarification beyond that keyword, pass it as the "второй запрос".
2. **Собрать title конкурентов.** For each URL in the Step 0.2 list, in
   that same order, fetch the page and pull the literal text of its
   `<title>` tag — nothing paraphrased or summarized, the raw title as it
   would appear in a SERP snippet. Keep the list in the same order as the
   URLs were given; that order is what drives the rank-weighting in the
   next step.
3. **Invoke `seo-title-meta-generator`** with the основной запрос (and
   второй запрос if used) plus this ordered title list. Let it run its
   own scoring script and reasoning, and take the Title and Description
   it produces — don't second-guess its word-choice analysis.
4. **Write the H1 yourself**, separately from the generator's output.
   Title is optimized to match search-query phrasing; H1 is what the
   business reader actually sees on the page, so make the B2B/ВЭД framing
   explicit in it — e.g. Title "Как перевести деньги из России в Египет"
   pairs with H1 "Как юридическому лицу отправить деньги в Египет". If
   Title already reads naturally as addressed to a business, H1 can stay
   close to it — don't force a mechanical difference for its own sake.
5. **Show Title / Description / H1 in chat and get a quick confirmation**
   before moving to Step 3 — cheap to fix now, awkward to redo after the
   structure is built around it.

## Step 3 — Примерная структура

1. Invoke `content-thesis-extractor` on the full competitor URL list —
   facts per source.
2. Invoke `heading-structure-extractor` on the same URL list — each
   competitor's literal H2-H6 outline, so you can see what angles/topics
   this type of article commonly covers and how they're commonly
   sequenced.
3. **Synthesize a curated H2-level structure as a content strategist and
   ВЭД subject-matter expert** — this is the core judgment call of the
   whole skill, not a mechanical merge of what step 1-2 produced:
   - The goal is to describe *this specific topic* well, not to cover
     everything adjacent to it. If competitor research surfaces a
     tangential sub-topic that deserves its own separate article (e.g. a
     deep dive on currency-control law while the topic is "how to pay a
     supplier in X"), leave it out or mention it only briefly — don't
     pad the structure to look thorough.
   - Every block should serve the fixed audience: a юрлицо evaluating or
     using ВЭД services. Reframe or drop competitor angles that only
     make sense for individuals (see Fixed context above).
   - Order blocks as a natural reader journey (typically: legality/
     context → available methods → cost & timing specifics → required
     documents/compliance → practical edge cases → conclusion), but
     adapt the order to what the topic actually needs — this is a
     default shape, not a rigid template.
   - Aim for enough blocks to give the topic real depth without
     fragmenting it — most single-topic articles land around 4-7 H2
     blocks before the fixed Заключение. A topic that seems to need many
     more than that is a sign it should be narrower, not that the
     structure needs to grow.
4. **For each block, write:**
   - **Heading**, prefixed `H2 ` (literal prefix, so a copywriter reads
     it as a heading-level placeholder they'll turn into a real H2) —
     e.g. `H2 Какие способы перевода из России в Египет реально работают
     для бизнеса`.
   - **Пожелания по содержимому** — 2-5 short bullets scoping what the
     block should cover, without dictating the copywriter's wording.
     Prefer phrasing them as the question a reader would have in mind
     ("Разрешены ли переводы юрлиц в Египет сейчас", "Насколько рабочий
     вариант — платеж через ЦФА") over flat statements — that's usually
     the more natural fit here, but a direct instruction is fine when a
     question would be awkward ("Дать чёткий ответ разрешено или
     запрещено"). These are wishes, not a thesis dump — don't try to
     cram every fact `content-thesis-extractor` found into one block.
   - **Элементы** — *only include this at all if a formatting element
     genuinely helps someone scan that specific block* — a comparison
     table for 3+ options, a checklist for a document list, a short
     "Важно"/"Комментарий эксперта" callout for a caveat worth
     highlighting. If nothing in the block calls for one, skip the whole
     "Элементы" sub-list — don't force one in every block just for
     symmetry. Elements are wishes about formatting/scanability, not
     literal fixed components — describe what the element should show,
     not a rigid layout spec.
5. **Always close with a fixed Заключение block** (same pattern as
   Общие требования's fixed checklist): heading `H2 Заключение`, wishes
   "Кратко подвести итог" and a CTA line naming Точка's relevant ВЭД
   service — reference the most relevant link from Step 0.4 if one was
   given (e.g. "Рассказать об услугах Точки для ВЭД и дать ссылку на
   <url>"), otherwise a generic "дать ссылку на лендинг соответствующей
   услуги Точки". No elements on this block.
6. **Present the full structure in chat and ask the user to confirm or
   adjust it** before it goes into the document — same checkpoint
   principle as the old thesis-list step: which sub-topics made the cut
   and how each block is scoped are exactly the kind of call the user may
   want to override.

## Step 4 — Ключевые фразы

Invoke the `keyword-checklist-normalizer` skill on the user's ranked
keyword list (pass the topic along for context). That skill runs its own
algorithm and its own chat checkpoint to confirm the normalized list with
the user before handing it back — don't re-derive or second-guess its
output, and don't skip ahead before that checkpoint has happened.

## Step 5 — Assemble the final document

Once Steps 1-4 are all finalized, write a single JSON file:

```json
{
  "topic": "...",
  "general_requirements": ["...", "...", "..."],
  "meta": {"title": "...", "description": "...", "h1": "..."},
  "structure": [
    {"heading": "H2 ...", "wishes": ["...", "..."], "elements": ["...", "..."]},
    {"heading": "H2 Заключение", "wishes": ["Кратко подвести итог", "..."], "elements": []}
  ],
  "keywords": ["...", "...", "..."]
}
```

`elements` may be an empty list for any block — omit content for it
rather than inventing one just to fill the field.

Then run the fill script once:

```bash
python3 <skill-path>/scripts/fill_article_tz.py \
  --template "<skill-path>/resources/Шаблон ТЗ для статьи.docx" \
  --output "<путь к выходному файлу>" \
  --data <путь к json-файлу выше>
```

It locates each target section by the heading that precedes it, fills
the Мета-теги fields as single values, and builds the Примерная
структура section from scratch as a nested bullet list (block heading →
"Пожелания по содержимому"/"Элементы" → the actual items), reusing the
document's own bullet formatting so it matches the rest of the template.
Save the output in the current working directory unless the user names a
different location; name it after the topic (e.g. `ТЗ для статьи —
перевод денег в Казахстан.docx`).

**In the chat reply**, confirm the file path and give a one-line summary
of what landed in each section — don't repeat the full meta/structure/
keyword content, the user already reviewed each at its checkpoint.
