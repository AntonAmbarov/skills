---
name: user-needs-analyzer
description: >
  Models the likely searcher's needs and behavior for a topic or search
  query alone — no competitor URLs, existing page content, or product docs
  required — covering audience segments, Jobs-to-be-Done, customer-journey
  stage, key questions, fears/objections, selection criteria, must-have
  content, and trust triggers. Saves the result as a structured "Анализ
  потребностей пользователя" Markdown file, meant as reference material
  for planning a landing page's block structure, a content brief, or FAQ
  questions. Use whenever the user wants a searcher/audience-needs
  breakdown for a topic before writing or structuring content: "смодели
  потребности пользователя по теме X", "сделай портрет ЦА для этого
  запроса", "какие вопросы и возражения у клиента по этой теме", "проведи
  JTBD-анализ", "что должно быть на лендинге про Y", or as a preparatory
  step inside a landing-page/article brief workflow before deciding on
  block structure or FAQ — even if the user doesn't explicitly ask for
  "user needs" by name.
---

# User Needs Analyzer

## What this skill does

Takes a topic (and optionally a specific search query) and models the
person searching for it: who they are, what they're trying to get done,
where they are in their decision journey, what's on their mind, and what
would earn their trust — all inferred from the topic itself, without
reading any competitor pages or existing content. This makes it a fast,
standalone first step before deciding how to structure a page or brief:
the searcher's actual needs, not a page's existing structure, should
drive that decision.

## Step 1 — Gather inputs

Ask for whatever isn't already given:

1. **Тема** — the topic this analysis is about. Required; used for the
   output filename and framing.
2. **Основной запрос** (optional) — a specific search query, if narrower
   or more concrete than the topic. Sharpens the modeling when given;
   fine to proceed on topic alone if not provided.
3. **Output location** — if the caller (the user directly, or an
   orchestrating skill like `task-landing-page`) names a folder to save
   into, use it; otherwise save to the current working directory.

## Step 2 — Model the searcher

Base this purely on the topic/query and general knowledge of how people
search and decide in that domain — don't fetch URLs or ask for
competitor material, that's out of scope here (a separate step in
whatever larger workflow this feeds, if any). Cover:

- **Кто ищет** — audience segments: types of users, roles, meaningful
  distinctions (e.g. B2B/B2C, физлицо/ИП/юрлицо, new vs. existing
  customer) where applicable to the topic.
- **Задача (Jobs-to-be-Done)** — what the person actually wants to
  accomplish by searching this.
- **Этап пути клиента** — where they are in the journey: just learning /
  comparing options / ready to act — this shapes tone and depth.
- **Ключевые вопросы** — concrete questions they expect the page to
  answer.
- **Страхи и возражения** — what might stop or worry them; what needs
  addressing with text/proof.
- **Критерии выбора** — what they compare options on (terms, timing,
  price, reliability, etc.).
- **Что должно быть на лендинге** — a practical checklist of content
  requirements; the section most directly useful for later structure
  decisions.
- **Триггеры доверия** — what builds trust: numbers, licenses/
  certifications, case studies, reviews, guarantees.

Skip any section that's genuinely not applicable to the topic rather
than padding it with generic filler.

## Step 3 — Write to file, and report back

Write the result to its own Markdown file — this skill runs standalone
and doesn't merge into any other document. Save it to the location from
Step 1 (current directory if none given), named `Анализ потребностей
пользователя — <тема>.md`.

```markdown
# Анализ потребностей пользователя — <тема>

## Кто ищет
Сегменты аудитории: типы пользователей, роли, отличия (например,
B2B/B2C, физлицо/ИП/юрлицо, новый клиент/действующий) — если применимо
к теме.

## Задача (Jobs-to-be-Done)
Что человек реально хочет сделать/решить, придя по этому запросу.

## Этап пути клиента
Где в customer journey он находится: только знакомится / сравнивает
варианты / готов оформить — влияет на тон и глубину подачи информации.

## Ключевые вопросы
Конкретные вопросы, на которые он ожидает найти ответ на странице.

## Страхи и возражения
Что может остановить или насторожить; что нужно снять текстом/
доказательствами.

## Критерии выбора
На основании чего сравнивает варианты (условия, сроки, цена,
надёжность и т.п.).

## Что должно быть на лендинге
Итоговый список пунктов-требований к контенту — самый практический
раздел, на него удобно опираться при выборе блоков и вопросов FAQ.

## Триггеры доверия
Что повышает доверие: цифры, лицензии/сертификаты, кейсы, отзывы,
гарантии.
```

No user checkpoint before writing — this is a direct analysis, not a
decision the user needs to weigh in on; it becomes reference material
for whatever downstream step (block structure, FAQ, content briefs) uses
it.

**In the chat reply**, confirm the file path and give a one- or two-line
summary of the most notable findings (e.g. the dominant JTBD or the
sharpest objection) — don't repeat every section.
