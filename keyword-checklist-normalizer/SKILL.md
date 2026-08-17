---
name: keyword-checklist-normalizer
description: >
  Normalizes a ranked list of SEO queries/keywords (most important to least)
  into a short, deduplicated checklist of words/phrases a writer must work
  into an article at least once. Not a list of natural search queries — a
  compact coverage checklist. Use whenever the user hands over a ranked
  keyword/query list and wants it collapsed into the "must-include phrases"
  section of a brief, says "нормализуй список запросов", "сократи список
  ключевых слов", "убери повторы из списка запросов", or when another skill
  (e.g. task-article-tz) needs this step done as part of assembling a
  larger document.
---

# Keyword Checklist Normalizer

## What this skill does

Takes a ranked list of search queries about one topic and collapses it into
a short list of the distinct words/phrases an article must contain at least
once — every *concept* covered exactly once, as compactly as possible, not
every original query preserved as a grammatical sentence. The output reads
like a punch list ("ЕАЭС", "Обязательная сертификация", "выдают"), not like
a set of polished search queries — that raw, uneven shape is the point.

## Input

1. **Тема/тематика** (optional but helpful for context — a bare acronym
   residual only makes sense once you know what topic it belongs to).
2. **Ранжированный список запросов**, from most important to least. Rank
   order matters: it drives which items get kept near-verbatim at the top
   and the order in which later items get stripped against what came
   before.

## The algorithm

Walk the list top to bottom, keeping a running set of content **tokens**
already "spent" by earlier kept items (verb roots, nouns, modifiers —
ignore grammatical filler like "как", "можно", "ли", "в", "из", "что",
"такое", "это", "простыми словами"). For each line:

1. **The first few positions establish the topic's anchor phrase — keep
   the fullest, most complete variant among them, once.** When several of
   the top-ranked lines are word-subsets of each other (e.g. "Сертификат
   ТР ТС", "Сертификат соответствия ТР ТС", "Сертификат соответствия" all
   near the top), don't keep all of them — pick the single fullest phrase
   that is a superset of the others and drop the rest as pure redundant
   subsets, even if a shorter one technically ranked #1. Only keep more
   than one top item if a later one adds a genuinely new word (a year, a
   region, a qualifier), not just fewer/more words from the same set.
2. **From there on, strip every token already spent, keep the residual.**
   If every content token in a line was already used earlier, drop the
   line entirely.
3. **Word-spending is literal, not semantic — an abbreviation and its
   spelled-out expansion are different tokens.** "ТС" being spent does
   *not* spend "таможенного союза" — those are different literal words
   even though they mean the same regulatory body. A spelled-out
   expansion of an already-used abbreviation can survive as its own
   residual, and vice versa.
4. **Once the anchor phrase is established, default to bare
   residuals — a single word or abbreviation is the normal outcome, not
   an edge case.** Don't reflexively re-attach the head noun ("сертификат
   соответствия") to every later item "for clarity." A well-known
   standard name or abbreviation (ЕАЭС, ГОСТ, TR TS) stands on its own as
   a checklist entry once the doc's topic already frames it — the
   checklist's job is to flag the word, not to read as a sentence. Only
   re-attach a spent head word when the bare residual would be genuinely
   unreadable or grammatically stranded on its own (a lone case-inflected
   fragment with no object, e.g. keep "на продукцию" attached to
   "Сертификат соответствия" rather than orphaning a bare prepositional
   phrase) — not merely "a bit clearer with more context."
5. **When multiple raw lines express the same underlying concept through
   different word-forms — a process noun vs. its verb, or plain
   near-synonym nouns for the same request — collapse them to one
   survivor.** This isn't limited to noun/verb pairs of the *same root*:
   genuine synonyms with different roots collapse too when they express
   the same intent ("пример", "образец", "шаблон" all mean "show me a
   template" — keep whichever of them already made the cut, don't treat
   "пример" as safe from collapsing just because it's a literally
   different word). Prefer the more concrete/actionable phrasing over the
   abstract one (e.g. "сертифицировать товар" survives over separate
   "Сертификация ТР ТС" and "Сертификация продукции" entries). The same
   applies across languages: a foreign-language line that's a direct
   translation of an already-kept term drops entirely (English "packing
   list" dropping once "пакинг лист" is already kept — the Russian
   article won't use the English phrase, so it adds nothing) — but a
   foreign-derived term that's itself a distinct, naturalized Russian
   industry word earns its own slot alongside the fully-Russian form
   ("пакинг лист" itself stays, alongside "упаковочный лист", because
   Russian speakers genuinely search and use that transliteration as its
   own term, not merely as a translation gloss).
6. **Distinct named entities each get their own slot** — different
   standards/regulators/brands (ЕАЭС vs ГОСТ vs ГОСТ Р vs a named bank),
   different intent on the same noun (комиссия vs. стоимость), sender vs.
   recipient framing, amount limits vs. price. But don't multiply an
   entity across every grammatical form it appeared in (noun + verb +
   "что такое" + "для чего нужен" of the *same* entity collapses to one
   item per rule 5, not one per raw line).
7. **A curation/essentialness pass applies on top of pure dedup, even
   when the list is already a reasonable size — not only when it's huge.**
   After removing literal duplicates, look at what's left and drop items
   that are technically non-duplicate but marginal, even when they
   contain literally novel tokens that survived rule 2-3's stripping.
   Recurring marginal categories worth naming explicitly:
   - **A narrow sub-topic that's a stretch for a general article** (a
     niche field like metrology certificates; a locale-specific one-off
     like "на каком языке упаковочный лист в Казахстане" — the country
     name is a genuinely new token, but the question is too specific a
     corner of the topic to earn a checklist slot).
   - **A tangential comparison to a different-but-related object** that
     would derail the piece (знак соответствия vs. сертификат).
   - **An entire secondary question-axis the core items already answer
     in spirit** — "почему это нужно" / "для чего нужен" / "как
     проверить X" style interrogatives are droppable once the mandatory/
     voluntary or how-it-works items already frame the topic, *especially*
     when the bare verb residual left after stripping the (already-spent)
     object doesn't resolve to a concrete, informative fact on its own
     ("как проверить" alone, once its object is spent, tells the reader
     nothing actionable — drop it). Contrast this with agent-identifying
     "who does X" questions, whose bare residual *is* a concrete fact
     ("кто выдаёт" → "выдают" / "кто оформляет" → keep it) — those
     survive because the residual verb itself answers something, not
     just gestures at a topic.
   - **Purely technical jargon abbreviations for measurement/classification
     fields** (packing-list shorthand like "ctns", "g.w.", "n.w. kgs") —
     even though each is a literally novel token, they're too narrow and
     too niche for a general-audience checklist; cut them.
   - **A specific numbered/coded variant of an already-covered generic
     term** usually doesn't earn its own slot beyond the generic term
     ("форма 48" adds nothing once "форма" is already kept — the number
     is an obscure internal reference, not a widely-recognized standalone
     code the way "EX-1" or "Т1" are in a customs-documents list).

   When in doubt between keeping a technically-distinct axis and cutting
   it, lean toward cutting — err aggressive, the checkpoint below is
   where the user corrects an over-cut.
8. **"Сейчас"/"актуально"-type recency words** are treated as a duplicate
   of an already-covered recency modifier (e.g. a "2026" item near the
   top) — drop rather than adding a second recency item.

## Worked examples

### Example A — money transfers to Kazakhstan (55 → 24)

Input:

```
Как перевести деньги в Казахстан
Как перевести деньги в Казахстан в 2026 году
Как отправить деньги в Казахстан из России
Комиссия перевода
Отправить деньги в Казахстан
Сколько стоит перевод
Перевести на карту
Денежные переводы из России
Через банк
Вывести деньги
Самый выгодный перевод
Перевод с ВТБ
Родственнику
Сколько можно перевести денег
Переслать деньги
Способы
Без комиссии
Перечислить
Принимают переводы из России
Другу
Быстрый перевод
Человеку
Россиянину
Оплата в тенге
```

Note the shape: fuller sentence-like items near the top, shrinking to
short fragments and bare single words by the end — a genuinely "dirty"
list, not a polished set of uniform full sentences. Don't rewrite it into
tidier grammatical sentences after the fact; the raw, uneven shape reflects
genuinely diminishing new information the further down the source ranking
you go.

### Example B — «сертификат соответствия / ТР ТС» (38 → 17)

Input (38 ranked queries):

```
Сертификат ТР ТС
Сертификат соответствия ТР ТС
Сертификат соответствия
Сертификат соответствия на продукцию
Сертификация ТР ТС
Как сертифицировать товар
Сертификация продукции
Сертификат соответствия ЕАЭС
Сертификат соответствия ГОСТ
Сертификат ТР ЕАЭС
Обязательная сертификация ТР ТС
Сертификат соответствия таможенного союза
Сертификат соответствия ГОСТ Р
Сертификат соответствия на товар
Получить сертификат соответствия
Сертификат ТР ТС — что это такое
Для чего нужен сертификат ТР ТС
Добровольный сертификат соответствия
Виды сертификатов
Документ, удостоверяющий качество товара
Что такое сертификат соответствия
Что такое сертификация продукции и зачем она нужна
Расшифровка ТР ТС
Кто выдает сертификат соответствия
Что устанавливает сертификат соответствия
Содержание сертификата соответствия
Срок действия сертификата ТР ТС
Штраф за отсутствие сертификата
Сертификат безопасности продукции
Сертификат качества товара
Что значит сертифицирован
Единый сертификат соответствия
Сертификат соответствия на оборудование
Сертификат соответствия в метрологии
Нужен ли сертификат соответствия
Что дает сертификат
Кому выдают сертификат соответствия
Знак соответствия и сертификат соответствия — в чём разница
```

Output (17 items):

```
Сертификат соответствия ТР ТС
Сертификат соответствия на продукцию
сертифицировать товар
ЕАЭС
ГОСТ
Обязательная сертификация
таможенного союза
Добровольный сертификат соответствия
Виды
Документ, удостоверяющий качество товара
Содержание
Срок действия
Штраф за отсутствие
безопасности продукции
Единый
оборудование
выдают
```

What happened, mapped to the rules above: the three near-top variants
("Сертификат ТР ТС" / "Сертификат соответствия ТР ТС" / "Сертификат
соответствия") collapsed to the one fullest phrase (rule 1). "ЕАЭС" and
"ГОСТ" dropped straight to bare abbreviations once the anchor phrase was
established (rule 4) — and "ГОСТ Р" and "ТР ЕАЭС" didn't get separate
slots, judged too close to "ГОСТ"/"ЕАЭС" already covered. "таможенного
союза" survived as its own residual even though "ТС" was long since spent,
because the spelled-out words are literally different tokens (rule 3).
"Сертификация ТР ТС", "Сертификация продукции", and "Как сертифицировать
товар" collapsed into the one concrete verb-phrase "сертифицировать
товар" (rule 5). "Сертификат качества товара" was dropped in full because
"качество товара" was already spent by the unrelated-looking "Документ,
удостоверяющий качество товара" line. And a whole cluster of
technically-non-duplicate items — "Для чего нужен сертификат", "Нужен ли
сертификат", "Что дает сертификат", "Расшифровка ТР ТС", "Что
устанавливает сертификат", "метрологии", "Знак соответствия... в чём
разница" — were cut in the curation pass (rule 7) as marginal or covered
in spirit by what remained, even though the list was only 38 items to
start with, nowhere near the "well past 40" threshold that would force
curation on size alone.

### Example C — «упаковочный лист» (38 → 25)

Input (38 ranked queries):

```
упаковочный лист
образец 2026
пакинг лист
упаковочный лист и инвойс
packing list
упаковочный лист для таможни
паллетный лист
отгрузочная спецификация (упаковочный лист)
гост
для чего нужен упаковочный лист
пример
что должно быть в упаковочном листе
грузоперевозки
форма
паллетный лист как пишется
упаковочная ведомость
подготовка транспортных документов
как проверить инвойс
ctns
шаблон
документы для таможенного оформления
маркировка при импорте
разрешительные документы
форма 48
g.w.
пак лист
паллетная карта
беларусь
экспорт
транспортный документ
комплектовочная ведомость
на каком языке упаковочный лист в казахстане
проверка стоимости
товарное место
транспортировочный лист
кто оформляет упаковочный лист
n.w. kgs
верхний лист при получении товара
```

Output (25 items):

```
упаковочный лист
образец 2026
пакинг лист
инвойс
для таможни
паллетный лист
отгрузочная спецификация
гост
грузоперевозки
форма
упаковочная ведомость
подготовка транспортных документов
маркировка при импорте
разрешительные документы
пак лист
паллетная карта
беларусь
экспорт
транспортный документ
комплектовочная ведомость
проверка стоимости
товарное место
транспортировочный лист
кто оформляет
верхний лист при получении товара
```

What happened: "упаковочный лист и инвойс" and "упаковочный лист для
таможни" stripped down to their new residuals "инвойс" and "для таможни"
once the anchor was spent (rule 4). English "packing list" dropped
entirely as a duplicate translation of "пакинг лист", which itself
survived as its own naturalized term (rule 5). "пример" dropped as a
synonym of "образец"/"шаблон" despite being a different root (rule 5).
"паллетный лист как пишется" dropped as a spelling-variant duplicate of
"паллетный лист". "ctns", "g.w.", and "n.w. kgs" all dropped as narrow
packing-jargon abbreviations even though each is a literally novel token
(rule 7). "форма 48" dropped in favor of the already-kept generic "форма"
— the form number is too obscure a reference to earn its own slot (rule
7). "на каком языке ... в казахстане" dropped as a locale-specific
one-off despite "казахстане" being a new token (rule 7). "для чего нужен
упаковочный лист", "что должно быть в упаковочном листе", and "как
проверить инвойс" all dropped as interrogative filler whose residual
verb, once its object was spent, didn't resolve to a concrete fact — but
"кто оформляет упаковочный лист" survived as "кто оформляет", because
that residual *does* answer something concrete (who prepares it), the
same pattern as "выдают" surviving in Example B. "проверка стоимости"
survived in full even though "проверить" (a different word-form) had
already appeared and been dropped in "как проверить инвойс" — "проверка"
is a different literal token from "проверить", and "стоимости" was
entirely new, so this line carries real new content rather than being a
bare orphaned verb.

## Checkpoint

**Present the normalized list in chat and ask the user to confirm or
adjust it before it's used anywhere downstream** (written into a document,
handed to another skill, etc.). This is the step with the most judgment
in it — a wrong call here (over-cutting a real axis, or under-cutting a
redundant one) is exactly the kind of thing worth a second pair of eyes
every time, even once the algorithm feels routine.
