#!/usr/bin/env python3
"""Assemble matrices-in-games/index.html from src/head.html, src/parts/*.html (in name order) and src/tail.html.

Each part is one slide: its <section class="slide"> and, right after it, the <script> that draws it.
"""
import pathlib

src = pathlib.Path(__file__).resolve().parent
parts = sorted((src / "parts").glob("*.html"))
out = (src / "head.html").read_text()
for p in parts:
    out += f"\n<!-- ===================================================== {p.name} -->\n" + p.read_text().strip() + "\n"
out += (src / "tail.html").read_text()
(src.parent / "index.html").write_text(out)
print(f"index.html: {len(parts)} parts")
