#!/usr/bin/env python3
"""Insert the chapters from content/new_<lang>.json into index.html, before each language's closing chapter.

Safe to run again: a language whose first new title is already in the page is skipped.
After the chapters, book decks from content/books/ are validated and inlined.
"""
import json, pathlib, sys, subprocess

root = pathlib.Path(__file__).resolve().parent.parent
page = root / "index.html"
html = page.read_text(encoding="utf-8")
last_title = {"en": "The short version", "de": "Die Kurzfassung", "ar": "الخلاصة"}
src = json.loads((root / "content/new_en.json").read_text(encoding="utf-8"))

for lang, closing in last_title.items():
    chapters = json.loads((root / f"content/new_{lang}.json").read_text(encoding="utf-8"))
    assert len(chapters) == len(src), f"{lang}: {len(chapters)} chapters, expected {len(src)}"
    for a, b in zip(chapters, src):
        assert len(a["p"]) == len(b["p"]), f"{lang}: paragraph count differs in {a['t']!r}"
    q = lambda s: json.dumps(s, ensure_ascii=False)
    if f"{{t:{q(chapters[0]['t'])}" in html:
        print(f"{lang}: already merged, skipped"); continue
    anchor = f'{{t:"{closing}"'
    assert html.count(anchor) == 1, f"{lang}: closing chapter not found exactly once"
    block = "".join(
        "{t:%s, p:[\n%s\n]},\n" % (q(c["t"]), ",\n".join(q(p) for p in c["p"])) for c in chapters
    )
    html = html.replace(anchor, block + anchor)
    words = sum(len(p.split()) for c in chapters for p in c["p"])
    print(f"{lang}: {len(chapters)} chapters, {words} words added")

page.write_text(html, encoding="utf-8")
subprocess.check_call([sys.executable, str(root / "content/books.py")])
