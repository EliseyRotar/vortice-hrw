#!/usr/bin/env python3
"""Find the type 9 message from the device."""
import re, os, json
ROOT = r"<PROJECT_DIR>\captures"
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        # Find type 9 messages from 1367035235
        for m in re.finditer(r'\{[^{}]*"type":\s*9[^{}]*"from":\s*1367035235[^{}]*\}', data):
            print(f'{path}: {m.group()}')
