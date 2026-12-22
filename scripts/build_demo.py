#!/usr/bin/env python3
"""Costruisce il sito demo per GitHub Pages dalla stessa interfaccia del pannello.

L'interfaccia (index.html, app.js, i18n.js, app.css, font) è quella vera: la demo
aggiunge solo demo.js, che al posto del server fa girare un recuperatore simulato
nel browser. Uso:  python scripts/build_demo.py _site
"""
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "scripts" / "vortice_dashboard" / "static"
SKIP = {"index_v2_light.html", "three.min.js"}
DESC = ("Demo del pannello web per il recuperatore di calore Vortice HRW: velocità, modalità, "
        "automazioni e storico su un dispositivo simulato. Italiano, English, русский.")


def sub(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"build_demo: non trovo {old!r} in index.html (cambiato?)")
    return text.replace(old, new)


def build(out):
    out = pathlib.Path(out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(SRC, out, ignore=lambda d, names: [n for n in names if n in SKIP])
    page = (out / "index.html").read_text(encoding="utf-8")
    page = sub(page, 'href="/static/app.css"', 'href="app.css"')
    page = sub(page, '<script src="/static/i18n.js"></script>', '<script src="demo.js"></script>\n<script src="i18n.js"></script>')
    page = sub(page, '<script src="/static/app.js"></script>', '<script src="app.js"></script>')
    page = sub(page, "<title>Vortice HRW 30 · Recuperatore</title>",
               f'<title>Vortice HRW 30 · Demo</title>\n<meta name="description" content="{DESC}">\n'
               '<meta property="og:title" content="Vortice HRW 30 · Demo">\n'
               f'<meta property="og:description" content="{DESC}">\n<meta property="og:type" content="website">')
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    return out


if __name__ == "__main__":
    dest = build(sys.argv[1] if len(sys.argv) > 1 else ROOT / "_site")
    print("demo pronta in", dest)
