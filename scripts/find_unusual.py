#!/usr/bin/env python3
"""Find any unusual device-originated payloads (not just S/M)."""
import re, os, json
from collections import Counter
ROOT = r"<PROJECT_DIR>\captures"
all_app = []
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        for m in re.finditer(r'\{[^{}]*"type":\s*8[^{}]*"from":\s*1367035235[^{}]*\}', data):
            try:
                j = json.loads(m.group())
                if j.get('from') == 0x517B4D63:
                    all_app.append((path, j))
            except Exception:
                pass

print(f'Total device-originated type 8: {len(all_app)}')
# Get all unique messages
unique_payloads = set()
for p, j in all_app:
    msg = j.get('msg', '')
    unique_payloads.add(repr(msg))
print(f'Unique payload forms: {len(unique_payloads)}')
for u in sorted(unique_payloads):
    print(f'  {u}')

# Specifically look for non-S/M
print('\nNon-S/M payloads from device:')
non_sm = []
for p, j in all_app:
    msg = j.get('msg', '')
    if not (isinstance(msg, str) and len(msg) >= 2 and msg[0] in 'SM' and msg[1].isdigit()):
        non_sm.append((p, j))
for p, j in non_sm[:20]:
    print(f'  {p[len(ROOT)+1:]}: {j}')

# Get JSON keys of the messages
print('\nAll JSON keys found in device-originated type 8:')
all_keys = Counter()
for p, j in all_app:
    for k in j.keys():
        all_keys[k] += 1
for k, c in all_keys.most_common():
    print(f'  {k}: {c}')
