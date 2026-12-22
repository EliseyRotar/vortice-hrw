#!/usr/bin/env python3
"""Properly analyze all device-originated NODE_SYNC subs - debug version."""
import re, os, json
from collections import Counter
ROOT = r"<PROJECT_DIR>\captures"

all_subs = []
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        for line in data.split('\n'):
            if '"from":1367035235' in line and '"type":5' in line:
                m = re.search(r"b'([^']+)'", line)
                if not m:
                    m = re.search(r'b"([^"]+)"', line)
                if m:
                    try:
                        j = json.loads(m.group(1))
                        if j.get('from') == 0x517B4D63 and j.get('type') == 5:
                            all_subs.append(j)
                    except Exception:
                        pass

print(f'Total: {len(all_subs)}')
with_subs = [j for j in all_subs if 'subs' in j]
without_subs = [j for j in all_subs if 'subs' not in j]
print(f'  with subs: {len(with_subs)}')
print(f'  without subs: {len(without_subs)}')

print('\nUnique subs contents:')
unique_subs = Counter()
for j in with_subs:
    subs = j.get('subs', [])
    key = tuple(s.get('nodeId') if isinstance(s, dict) else s for s in subs)
    unique_subs[key] += 1
for k, c in unique_subs.most_common(20):
    print(f'  {c}x: {[hex(x) for x in k]}')

print('\nDest patterns:')
dests = Counter()
for j in all_subs:
    d = j.get('dest')
    dests[d] += 1
for d, c in dests.most_common(10):
    if d is not None:
        print(f'  0x{d:08X}: {c}')

print('\nExamples without subs:')
for j in without_subs[:3]:
    print(f'  {j}')

broadcasts = [j for j in all_subs if j.get('dest') == 0]
print(f'\nNS with dest=0 (broadcast): {len(broadcasts)}')
for j in broadcasts[:3]:
    print(f'  {j}')

# Is there any nodeId that is NOT the device itself?
print('\nAll nodeIds referenced as subs:')
all_sub_ids = Counter()
for j in with_subs:
    for s in j.get('subs', []):
        if isinstance(s, dict):
            all_sub_ids[s.get('nodeId')] += 1
for n, c in all_sub_ids.most_common(20):
    print(f'  0x{n:08X}: {c}')

# Are there any subs where each sub has a 'root' field?
subs_with_root = 0
for j in with_subs:
    for s in j.get('subs', []):
        if isinstance(s, dict) and 'root' in s:
            subs_with_root += 1
print(f'\nSubs with "root" field: {subs_with_root}')

# Any subs that have additional keys beyond nodeId/root?
print('\nExtra keys in subs entries:')
extra_keys = Counter()
for j in with_subs:
    for s in j.get('subs', []):
        if isinstance(s, dict):
            for k in s.keys():
                if k not in ('nodeId', 'root'):
                    extra_keys[k] += 1
for k, c in extra_keys.most_common():
    print(f'  {k}: {c}')
