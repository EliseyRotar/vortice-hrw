#!/usr/bin/env python3
"""Session 19 re-audit of the session 18 blind test (run46).

Re-measures the speed bar with LED positions read from a frame where all five
speed LEDs are lit (step6 frame 0030). The original _roi_table.py slots were
shifted by one LED: its "R5" slot (y=562) sits below the bar and the top LED
(y~237) was never measured.

Decode rule fixed BEFORE looking at truth.log: an LED is ON if its value over the
plain-panel reference is > 60. Speed = number of ON LEDs in the right column.

Usage: python -I scripts/session19_reaudit_leds.py captures/session18_blind/run46
"""
import os
import sys

import numpy as np
from PIL import Image

SPEED_LEDS = [("LED1", 528, 507), ("LED2", 525, 436), ("LED3", 522, 367),
              ("LED4", 520, 301), ("LED5", 517, 237)]  # bottom -> top
MODE_LEDS = [("M_up", 483, 409), ("M_dn", 485, 474)]
RAD = 7
ON_THRESHOLD = 60.0


def measure(path):
    a = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
    ref = a[300:600, 545:575].mean()
    out = {}
    for name, x, y in SPEED_LEDS + MODE_LEDS:
        out[name] = float(a[y - RAD:y + RAD, x - RAD:x + RAD].mean() - ref)
    return out


def main(base):
    for step in sorted(d for d in os.listdir(base) if d.startswith("step")):
        fdir = os.path.join(base, step, "frames")
        frames = sorted(f for f in os.listdir(fdir) if f.endswith(".jpg"))
        decodes = []
        for f in frames:
            m = measure(os.path.join(fdir, f))
            on = [n for n, _, _ in SPEED_LEDS if m[n] > ON_THRESHOLD]
            decodes.append(len(on) if on else 0)
        lit = [d for d in decodes if d]
        first = next((i + 1 for i, d in enumerate(decodes) if d), None)
        speed = max(set(lit), key=lit.count) if lit else None
        print(f"{step}: lit frames={len(lit)} first lit frame={first} "
              f"decoded speed={speed} (values seen: {sorted(set(lit))})")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
