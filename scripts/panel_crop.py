#!/usr/bin/env python3
"""Crop + brighten the control-panel strip from WhatsApp photos so the LED
column / icons can be counted. Saves to captures/session18_blind/."""
from PIL import Image, ImageEnhance
import os

BASE = r"<PROJECT_DIR>"
OUT = os.path.join(BASE, "captures", "session18_blind")

JOBS = [
    ("WhatsApp Image 2026-10-02 at 20.24.16.jpeg", "panel_a1", (0.34, 0.38, 0.60, 0.68)),
    ("WhatsApp Image 2026-10-02 at 20.24.16 (1).jpeg", "panel_a2", (0.40, 0.42, 0.64, 0.68)),
    ("WhatsApp Image 2026-10-02 at 19.53.46.jpeg", "panel_b1", (0.30, 0.35, 0.75, 0.75)),
    ("WhatsApp Image 2026-10-02 at 19.53.46 (1).jpeg", "panel_b2", (0.30, 0.35, 0.75, 0.75)),
]

os.makedirs(OUT, exist_ok=True)
for name, tag, (fx0, fy0, fx1, fy1) in JOBS:
    p = os.path.join(BASE, name)
    if not os.path.exists(p):
        print("missing", name)
        continue
    im = Image.open(p).convert("RGB")
    w, h = im.size
    c = im.crop((int(w * fx0), int(h * fy0), int(w * fx1), int(h * fy1)))
    c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
    c = ImageEnhance.Brightness(c).enhance(1.6)
    out = os.path.join(OUT, tag + ".png")
    c.save(out)
    print("saved", out, c.size)
