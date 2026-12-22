#!/usr/bin/env python3
"""Refined search: only TOP-LEVEL type field, no nesting."""
import os, re, json
from collections import Counter

ROOT = r"<PROJECT_DIR>\captures"
all_msgs = []
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                for line in fh:
                    # Find JSON that starts with {"type":
                    m = re.search(r'(\{\s*"type"\s*:\s*\d+[^{}]*\})', line)
                    if m:
                        try:
                            j = json.loads(m.group(1))
                            if j.get('type') in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
                                all_msgs.append((path, j))
                        except Exception:
                            pass
        except Exception:
            continue

# Now also try harder - any {"type": N where N is a number
# Use a proper JSON parser that handles nested
import json as jmod
def safe_parse(s):
    """Parse JSON-suffix, returning dict or None."""
    try:
        return jmod.loads(s)
    except Exception:
        return None

# Count TOP-LEVEL types
types = Counter()
for p, j in all_msgs:
    types[j.get('type')] += 1

print('Top-level type counts:')
for t, c in sorted(types.items()):
    print(f'  type {t}: {c}')

# Check the type 0/1/2 issue - are these real or nested?
# Look for patterns: {"type":0,"dest":...,"from":...}
# This is the actual painlesmesh TIME_SYNC sub-types leaking
type0_full = [j for p, j in all_msgs if j.get('type') == 0]
print(f'\ntype 0 examples (first 3):')
for j in type0_full[:3]:
    print(f'  {j}')

type1_full = [j for p, j in all_msgs if j.get('type') == 1]
print(f'\ntype 1 examples (first 3):')
for j in type1_full[:3]:
    print(f'  {j}')

# So type 0/1/2 are real TIME_SYNC subtypes leaking from the
# "{...msg:{type":0}} pattern. The actual top-level type is 4 (TIME_SYNC).
# This is just a regex issue.

# Now adversarial: look for type 7 anywhere
print('\n--- TYPE 7 CONTROL search ---')
type7 = [j for p, j in all_msgs if j.get('type') == 7]
print(f'Type 7 messages found: {len(type7)}')
for j in type7[:10]:
    print(f'  {j}')

# Type 10/11/12 (OTA)
print('\n--- TYPE 10/11/12 OTA search ---')
for tt in (10, 11, 12):
    msgs = [j for p, j in all_msgs if j.get('type') == tt]
    print(f'Type {tt}: {len(msgs)}')
    for j in msgs[:3]:
        print(f'  {j}')

# Type 3 TIME_DELAY
print('\n--- TYPE 3 TIME_DELAY search ---')
type3 = [j for p, j in all_msgs if j.get('type') == 3]
print(f'Type 3: {len(type3)}')
for j in type3[:5]:
    print(f'  {j}')

# Now look for the ESP_7B4D63 hypothesis: any 802.11/SSID packets
# Look in all log files for any 'VOR_' or 'ESP_' SSID mention
print('\n--- SSID mentions in captures/ ---')
for root, dirs, files in os.walk(ROOT):
    for f in files:
        if not f.endswith('.log'):
            continue
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        for kw in ['VOR_', 'ESP_', 'ESP-', 'provisioning']:
            if kw in data:
                # find context
                idx = data.find(kw)
                ctx = data[max(0,idx-50):idx+150]
                print(f'  {path[len(ROOT)+1:]}: "{kw}" -> ...{ctx}...')
                break
