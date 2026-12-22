#!/usr/bin/env python3
"""Analyze device NODE_SYNC patterns."""
import re, os, json
from collections import Counter
ROOT = r"<PROJECT_DIR>\captures"
ns_msgs = []
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        for m in re.finditer(r'\{[^{}]*"from":\s*1367035235[^{}]*\}', data):
            try:
                j = json.loads(m.group())
                if j.get('from') == 0x517B4D63 and j.get('type') == 5:
                    ns_msgs.append((path, j))
            except Exception:
                pass

print(f'Total: {len(ns_msgs)}')
with_subs = [j for p, j in ns_msgs if 'subs' in j]
without_subs = [j for p, j in ns_msgs if 'subs' not in j]
print(f'  with subs: {len(with_subs)}')
print(f'  without subs: {len(without_subs)}')

# All unique subs patterns
print('\nUnique subs contents:')
unique_subs = Counter()
for p, j in with_subs:
    subs = j.get('subs', [])
    key = tuple(s.get('nodeId') if isinstance(s, dict) else s for s in subs)
    unique_subs[key] += 1
for k, c in unique_subs.most_common(20):
    print(f'  {c}x: {[hex(x) for x in k]}')

# Check dest patterns
print('\nDest field patterns:')
dests = Counter()
for p, j in ns_msgs:
    d = j.get('dest')
    dests[d] += 1
for d, c in dests.most_common(10):
    if d is not None:
        print(f'  0x{d:08X}: {c}')

# Show one example of each
print('\nExample with subs:')
if with_subs:
    print(f'  {with_subs[0]}')
print('Example without subs:')
if without_subs:
    print(f'  {without_subs[0]}')

# Time sync from device
ts_msgs = []
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        # Find type 4 from device, allowing nested
        for m in re.finditer(r'\{[^{}]*"type":\s*4[^{}]*"from":\s*1367035235[^{}]*\}', data):
            try:
                j = json.loads(m.group())
                if j.get('from') == 0x517B4D63:
                    ts_msgs.append((path, j))
            except Exception:
                pass

print(f'\nDevice-originated time sync msgs: {len(ts_msgs)}')
# Look for "msg" subkey with sub-type
subtype_count = Counter()
for p, j in ts_msgs:
    msg = j.get('msg', {})
    if isinstance(msg, dict):
        subtype_count[msg.get('type')] += 1
for k, c in subtype_count.most_common():
    print(f'  msg.type={k}: {c}')

# Find device-originated type 4 with full nested message (use better regex)
print('\nRe-searching for type 4 with proper nested parsing...')
ts_msgs2 = []
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        # Find type 4 in raw bytes - line by line
        for line in data.split('\n'):
            if '"from":1367035235' in line and '"type":4' in line:
                # Try to extract the JSON
                m = re.search(r'b\'(\{.*?\})\'', line)
                if not m:
                    m = re.search(r'b"(\{.*?\})"', line)
                if m:
                    try:
                        j = json.loads(m.group(1))
                        ts_msgs2.append((path, j))
                    except Exception:
                        pass

print(f'Type 4 from device: {len(ts_msgs2)}')
subtype2 = Counter()
for p, j in ts_msgs2:
    msg = j.get('msg', {})
    if isinstance(msg, dict):
        subtype2[msg.get('type')] += 1
    else:
        subtype2['no_msg'] += 1
for k, c in subtype2.most_common():
    print(f'  msg.type={k}: {c}')
