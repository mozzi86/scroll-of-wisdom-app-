#!/usr/bin/env python3
"""Validate book decks in content/books/ and merge them into index.html.

The web page stays a single self-contained file: decks are inlined as BOOKS.
Safe to run again. Use --check to validate without writing.

  python3 content/books.py
  python3 content/books.py --check
  python3 content/books.py --add path/to/new-deck.json
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK_DIR = ROOT / "content" / "books"
PAGE = ROOT / "index.html"
START = "/* BOOKS_DATA */"
END = "/* END_BOOKS_DATA */"
LEVEL_START = "/* LEVELS_DATA */"
LEVEL_END = "/* END_LEVELS_DATA */"
TOPICS = {"philosophy", "thinking", "strategy", "economics", "science", "classics"}
SOURCES = {"gutenberg", "standardebooks", "pgde", "wikisource", "openstax", "original"}
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def words(text: str) -> int:
    return len(text.split())


def load_deck(path: pathlib.Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path.name}: invalid JSON ({exc})") from exc
    if not isinstance(data, dict):
        raise SystemExit(f"{path.name}: deck must be a JSON object")
    return data


def validate_deck(deck: dict, origin: str) -> list[str]:
    errors: list[str] = []
    book_id = deck.get("id")
    if not isinstance(book_id, str) or not ID_RE.match(book_id):
        errors.append(f"{origin}: id must be lowercase kebab-case")
    if not isinstance(deck.get("author"), str) or not deck["author"].strip():
        errors.append(f"{origin}: author is required")
    if deck.get("topic") not in TOPICS:
        errors.append(f"{origin}: topic must be one of {sorted(TOPICS)}")
    title = deck.get("title")
    if not isinstance(title, dict) or not title.get("en") or not title.get("de") or not title.get("ar"):
        errors.append(f"{origin}: title.en, title.de and title.ar are required")
    source = deck.get("source")
    if not isinstance(source, dict) or source.get("id") not in SOURCES or not source.get("name"):
        errors.append(f"{origin}: source.id must be one of {sorted(SOURCES)} and source.name is required")
    cards = deck.get("cards")
    if not isinstance(cards, list) or not (4 <= len(cards) <= 8):
        errors.append(f"{origin}: cards must be a list of 4 to 8 items")
        return errors
    seen: set[str] = set()
    for i, card in enumerate(cards, 1):
        where = f"{origin} card {i}"
        if not isinstance(card, dict):
            errors.append(f"{where}: must be an object")
            continue
        cid = card.get("id")
        if not isinstance(cid, str) or not ID_RE.match(cid):
            errors.append(f"{where}: id must be lowercase kebab-case")
        elif cid in seen:
            errors.append(f"{where}: duplicate card id {cid}")
        else:
            seen.add(cid)
        title_block = card.get("title")
        if not isinstance(title_block, dict):
            errors.append(f"{where}: title.en, title.de and title.ar are required")
        else:
            for lang in ("en", "de", "ar"):
                text = title_block.get(lang)
                if not isinstance(text, str) or not text.strip():
                    errors.append(f"{where}: title.{lang} is required")
        points = card.get("points")
        takeaway = card.get("takeaway")
        if not isinstance(points, dict) or not isinstance(takeaway, dict):
            errors.append(f"{where}: points and takeaway are required")
            continue
        for lang in ("en", "de", "ar"):
            lines = points.get(lang)
            punch = takeaway.get(lang)
            if not isinstance(lines, list) or not (2 <= len(lines) <= 4) or not all(isinstance(x, str) and x.strip() for x in lines):
                errors.append(f"{where}: points.{lang} must be 2 to 4 short lines")
                continue
            if not isinstance(punch, str) or not punch.strip():
                errors.append(f"{where}: takeaway.{lang} is required")
                continue
            total = words(title_block.get(lang, "")) + sum(words(x) for x in lines) + words(punch)
            lo, hi = (28, 80) if lang == "ar" else (40, 90)
            if total < lo or total > hi:
                errors.append(f"{where}: {lang} card has {total} words (need a short readable card)")
    return errors


def collect_decks() -> list[dict]:
    if not BOOK_DIR.is_dir():
        raise SystemExit(f"missing directory: {BOOK_DIR}")
    paths = sorted(BOOK_DIR.glob("*.json"))
    if not paths:
        raise SystemExit(f"no book decks in {BOOK_DIR}")
    decks = []
    errors: list[str] = []
    ids: set[str] = set()
    for path in paths:
        deck = load_deck(path)
        errors.extend(validate_deck(deck, path.name))
        book_id = deck.get("id")
        if isinstance(book_id, str):
            if book_id in ids:
                errors.append(f"{path.name}: duplicate book id {book_id}")
            ids.add(book_id)
            if path.stem != book_id:
                errors.append(f"{path.name}: file name must match id {book_id}")
        decks.append(deck)
    if errors:
        raise SystemExit("validation failed:\n  " + "\n  ".join(errors))
    return decks


def books_js(decks: list[dict]) -> str:
    payload = json.dumps(decks, ensure_ascii=False, separators=(",", ":"))
    return f"{START}\nconst BOOKS = {payload};\n{END}"


def levels_js() -> str:
    path = ROOT / "content" / "levels.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    levels = data.get("levels")
    if not isinstance(levels, list) or not levels:
        raise SystemExit("content/levels.json: levels missing")
    ids = {d["id"]: {c["id"] for c in d["cards"]} for d in collect_decks()}
    for level in levels:
        chapters = level.get("chapters")
        if not isinstance(chapters, list) or len(chapters) != 10:
            raise SystemExit(f"{level.get('id')}: each level needs exactly 10 chapters")
        for chapter in chapters:
            for ref in chapter.get("cards") or []:
                book_id, card_id = ref.split(":", 1)
                if card_id not in ids.get(book_id, set()):
                    raise SystemExit(f"{chapter.get('id')}: unknown card {ref}")
    payload = json.dumps(levels, ensure_ascii=False, separators=(",", ":"))
    return f"{LEVEL_START}\nconst LEVELS = {payload};\n{LEVEL_END}"


def merge(decks: list[dict]) -> None:
    html = PAGE.read_text(encoding="utf-8")
    block = books_js(decks) + "\n" + levels_js()
    if START in html and END in html:
        html = re.sub(
            re.escape(START) + r".*?" + re.escape(END),
            books_js(decks),
            html,
            count=1,
            flags=re.S,
        )
        level_block = levels_js()
        if LEVEL_START in html and LEVEL_END in html:
            html = re.sub(re.escape(LEVEL_START) + r".*?" + re.escape(LEVEL_END), level_block, html, count=1, flags=re.S)
        else:
            html = html.replace(END, END + "\n" + level_block, 1)
    else:
        needle = "const UI = {"
        if needle not in html:
            raise SystemExit("index.html: could not find insertion point for BOOKS")
        html = html.replace(needle, block + "\n\n" + needle, 1)
    PAGE.write_text(html, encoding="utf-8")


def add_deck(src: pathlib.Path) -> None:
    deck = load_deck(src)
    errors = validate_deck(deck, src.name)
    if errors:
        raise SystemExit("validation failed:\n  " + "\n  ".join(errors))
    dest = BOOK_DIR / f"{deck['id']}.json"
    dest.write_text(json.dumps(deck, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"added {dest.relative_to(ROOT)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and merge Scroll of Wisdom book decks")
    parser.add_argument("--check", action="store_true", help="validate decks without writing index.html")
    parser.add_argument("--add", metavar="FILE", help="copy a new deck into content/books/ after validation")
    args = parser.parse_args()
    if args.add:
        add_deck(pathlib.Path(args.add))
    decks = collect_decks()
    cards = sum(len(d["cards"]) for d in decks)
    print(f"{len(decks)} books, {cards} cards, validation ok")
    if args.check:
        return
    merge(decks)
    print(f"merged into {PAGE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
