#!/usr/bin/env python3
"""
Fill the "ТЗ для статьи" template — title, Общие требования, Мета-теги
(Title/Description/H1), Примерная структура (nested H2 blocks with
content wishes and optional formatting elements), and the keyword-phrases
list.

Usage:
    python3 fill_article_tz.py --template <path> --output <path> --data <data.json>

data.json schema:
{
  "topic": "...",
  "general_requirements": ["...", "...", ...],
  "meta": {"title": "...", "description": "...", "h1": "..."},
  "structure": [
    {"heading": "H2 ...", "wishes": ["...", ...], "elements": ["...", ...]},
    ...
  ],
  "keywords": ["...", "...", ...]
}

"elements" may be an empty list — that block's "Элементы" sub-list is
simply omitted, matching the rule that formatting elements only appear
where they genuinely help.

Flat sections (Общие требования, keywords) are filled by reusing the
template's own single empty bullet placeholder and cloning it once per
item, same as before. The structure section has no static placeholder —
it's built paragraph-by-paragraph from scratch after the "Примерная
структура:" heading, reusing the bullet formatting (numId) already
present elsewhere in the template so it matches the document's own list
style.
"""
import sys
import json
import copy
import shutil
import argparse
import docx
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn


def iter_block_items(doc):
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc)


def has_numpr(paragraph: Paragraph) -> bool:
    pPr = paragraph._p.find(qn("w:pPr"))
    if pPr is None:
        return False
    return pPr.find(qn("w:numPr")) is not None


def paragraph_numid(paragraph: Paragraph):
    pPr = paragraph._p.find(qn("w:pPr"))
    if pPr is None:
        return None
    numPr = pPr.find(qn("w:numPr"))
    if numPr is None:
        return None
    numId = numPr.find(qn("w:numId"))
    return numId.get(qn("w:val")) if numId is not None else None


def find_paragraph(doc, exact_text: str) -> Paragraph:
    for item in iter_block_items(doc):
        if isinstance(item, Paragraph) and item.text.strip() == exact_text:
            return item
    raise ValueError(f"No paragraph found with exact text {exact_text!r}")


def list_paragraph_after_heading(doc, heading_substring: str) -> Paragraph:
    found_heading = False
    for item in iter_block_items(doc):
        if not isinstance(item, Paragraph):
            continue
        if not found_heading:
            if heading_substring in item.text:
                found_heading = True
            continue
        if has_numpr(item):
            return item
    raise ValueError(f"No list paragraph found after a heading containing {heading_substring!r}")


def set_paragraph_text(paragraph: Paragraph, text: str):
    """Replace all runs in a paragraph with a single run carrying `text`,
    reusing the first existing run's rPr (font/formatting) if there was one."""
    p = paragraph._p
    runs = p.findall(qn("w:r"))
    rPr = None
    if runs:
        first_rpr = runs[0].find(qn("w:rPr"))
        if first_rpr is not None:
            rPr = copy.deepcopy(first_rpr)
    for r in runs:
        p.remove(r)
    new_r = p.makeelement(qn("w:r"), {})
    if rPr is not None:
        new_r.append(rPr)
    t = p.makeelement(qn("w:t"), {})
    t.set(qn("xml:space"), "preserve")
    t.text = text
    new_r.append(t)
    p.append(new_r)


def set_paragraph_ilvl(paragraph: Paragraph, ilvl: int):
    pPr = paragraph._p.find(qn("w:pPr"))
    numPr = pPr.find(qn("w:numPr"))
    ilvl_el = numPr.find(qn("w:ilvl"))
    ilvl_el.set(qn("w:val"), str(ilvl))


def fill_bullet_list(doc, heading_substring: str, items: list):
    """Fill a bulleted list section that ships with exactly one empty
    placeholder item. The placeholder becomes item 1; a deep-copied clone
    of it (same pPr/numPr, so identical bullet formatting) is inserted for
    each additional item."""
    if not items:
        return
    template_para = list_paragraph_after_heading(doc, heading_substring)
    set_paragraph_text(template_para, items[0])

    prev_p = template_para._p
    for item in items[1:]:
        new_p = copy.deepcopy(prev_p)
        new_para = Paragraph(new_p, template_para._parent)
        set_paragraph_text(new_para, item)
        prev_p.addnext(new_p)
        prev_p = new_p


def set_title(doc, topic: str):
    for item in iter_block_items(doc):
        if isinstance(item, Paragraph) and item.text.strip() == "[Тема статьи]":
            set_paragraph_text(item, topic)
            return
    raise ValueError("Title placeholder '[Тема статьи]' not found")


def fill_meta(doc, meta: dict):
    """Meta-tag fields are single-value: a bold label paragraph ('Title',
    'Description', 'H1') immediately followed by one empty value paragraph."""
    label_to_key = {"Title": "title", "Description": "description", "H1": "h1"}
    for label, key in label_to_key.items():
        value = meta.get(key)
        if not value:
            continue
        label_para = find_paragraph(doc, label)
        value_para = Paragraph(label_para._p.getnext(), label_para._parent)
        set_paragraph_text(value_para, value)


def fill_structure(doc, structure: list):
    """Build the nested "Примерная структура" list from scratch, anchored
    right after the 'Примерная структура:' heading. Reuses the bullet
    formatting (pPr/numPr) already used elsewhere in the template for a
    single-level bullet, applied at three nesting levels (ilvl 0/1/2):
    H2 block heading -> 'Пожелания по содержимому' / 'Элементы' label ->
    the actual wish/element bullets.
    """
    if not structure:
        return
    anchor = find_paragraph(doc, "Примерная структура:")

    # A paragraph elsewhere in the template that already carries a plain
    # single-level bullet (numPr/pPr), used purely as a formatting donor —
    # its own content is never touched.
    donor = list_paragraph_after_heading(doc, "Составить текст для тега description")

    def make_bullet(text: str, ilvl: int) -> Paragraph:
        new_p = copy.deepcopy(donor._p)
        new_para = Paragraph(new_p, donor._parent)
        set_paragraph_text(new_para, text)
        set_paragraph_ilvl(new_para, ilvl)
        return new_para

    prev_p = anchor._p
    for block in structure:
        heading_para = make_bullet(block["heading"], 0)
        prev_p.addnext(heading_para._p)
        prev_p = heading_para._p

        wishes = block.get("wishes") or []
        if wishes:
            label_para = make_bullet("Пожелания по содержимому", 1)
            prev_p.addnext(label_para._p)
            prev_p = label_para._p
            for wish in wishes:
                item_para = make_bullet(wish, 2)
                prev_p.addnext(item_para._p)
                prev_p = item_para._p

        elements = block.get("elements") or []
        if elements:
            label_para = make_bullet("Элементы", 1)
            prev_p.addnext(label_para._p)
            prev_p = label_para._p
            for element in elements:
                item_para = make_bullet(element, 2)
                prev_p.addnext(item_para._p)
                prev_p = item_para._p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--data", required=True)
    args = ap.parse_args()

    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    shutil.copy(args.template, args.output)
    doc = docx.Document(args.output)

    set_title(doc, data["topic"])
    fill_bullet_list(doc, "Общие требования", data["general_requirements"])
    fill_meta(doc, data.get("meta", {}))
    fill_structure(doc, data.get("structure", []))
    fill_bullet_list(doc, "должны встречаться следующие фразы", data["keywords"])

    doc.save(args.output)
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
