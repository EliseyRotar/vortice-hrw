#!/usr/bin/env python3
"""Properly analyze all device-originated NODE_SYNC subs."""
import re, os, json
from collections import Counter
ROOT = r"<PROJECT_DIR>\captures"

# Find all raw bytes that look like JSON in lines
all_subs = []
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        # Find each line, look for JSON in it
        for line in data.split('\n'):
            if '"from":1367035235' in line and '"type":5' in line:
                # extract the JSON (could be b'...' wrapped or plain)
                m = re.search(r"b'([^']+)'", line)
                if not m:
                    m = re.search(r'b"([^"]+)"', line)
                if not m:
                    m = re.search(r'\{[^{}]*"nodeId":\s*1367035235[^{}]*\}', line)
                if m:
                    jstr = m.group(1) if m.lastindex else m.group(0)
                    try:
                        j = json.loads(jstr)
                        if j.get('from') == 0x517B4D63 and j.get('type') == 5:
                            all_subs.append((path, j))
                    except Exception:
                        pass

print(f'Total NODE_SYNC from device: {len(all_subs)}')
with_subs = [j for p, j in all_subs if 'subs' in j]
without_subs = [j for p, j in all_subs if 'subs' not in j]
print(f'  with subs: {len(with_subs)}')
print(f'  without subs: {len(without_subs)}')

# Top-level keys
keys = Counter()
for p, j in all_subs:
    for k in j.keys():
        keys[k] += 1
print('Top-level keys:', dict(keys))

# Unique subs patterns
print('\nUnique subs contents:')
unique_subs = Counter()
for p, rec in with_subs:
    subs = rec.get('subs', [])
    key = tuple(s.get('nodeId') if isinstance(s, dict) else s for s in subs)
    unique_subs[key] += 1
for k, c in unique_subs.most_common(20):
    print(f'  {c}x: {[hex(x) for x in k]}')

# Dest patterns
print('\nDest patterns:')
dests = Counter()
for p, j in all_subs:
    d = j.get('dest')
    dests[d] += 1
for d, c in dests.most_common(10):
    if d is not None:
        print(f'  0x{d:08X}: {c}')

# Without-subs examples
print('\nExamples without subs:')
for p, rec in without_subs[:3]:
    print(f'  {rec}')

# With-subs examples
print('\nExamples with subs:')
for p, rec in with_subs[:3]:
    print(f'  {rec}')

# Is the device broadcasting (dest=0)?
broadcasts = [rec for p, rec in all_subs if rec.get('dest') == 0]
print(f'\nNS with dest=0 (broadcast): {len(broadcasts)}')
for p, rec in broadcasts[:3]:
    print(f'  {rec}')
