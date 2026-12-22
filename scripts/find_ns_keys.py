#!/usr/bin/env python3
"""Look for unusual JSON fields in node sync from device."""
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
                if j.get('from') == 0x517B4D63 and j.get('type') in (5, 6):
                    ns_msgs.append((path, j))
            except Exception:
                pass

print(f'Device-originated node sync msgs: {len(ns_msgs)}')

# All keys
all_keys = Counter()
for p, j in ns_msgs:
    for k in j.keys():
        all_keys[k] += 1
print('Keys:')
for k, c in all_keys.most_common():
    print(f'  {k}: {c}')

# Look for 'root' field
root_msgs = [j for p, j in ns_msgs if 'root' in j]
print(f'\nMessages with "root" field: {len(root_msgs)}')
if root_msgs:
    print(f'  Example: {root_msgs[0]}')

# Look for 'subs' patterns
print('\nAll unique subs patterns (first 3 entries):')
subs_patterns = set()
for p, j in ns_msgs:
    subs = j.get('subs', [])
    if subs:
        # Take first 3 sub nodeIds
        pat = tuple(s.get('nodeId') if isinstance(s, dict) else s for s in subs[:3])
        subs_patterns.add(pat)
for pat in sorted(subs_patterns, key=lambda x: -len(x))[:10]:
    print(f'  {pat}')

# Check time sync from device
ts_msgs = []
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        # Find type 4 from device
        for m in re.finditer(r'\{[^{}]*"type":\s*4[^{}]*"from":\s*1367035235[^{}]*\}', data):
            try:
                j = json.loads(m.group())
                if j.get('from') == 0x517B4D63:
                    ts_msgs.append(j)
            except Exception:
                pass

print(f'\nDevice-originated time sync msgs: {len(ts_msgs)}')
# All keys
ts_keys = Counter()
for j in ts_msgs:
    for k in j.keys():
        ts_keys[k] += 1
    if 'msg' in j:
        for k in j['msg'].keys():
            ts_keys[f'msg.{k}'] += 1
print('Keys:')
for k, c in ts_keys.most_common():
    print(f'  {k}: {c}')

# Look for unusual keys not in painlessMesh
unusual = [k for k in ts_keys if k not in ('type', 'dest', 'from', 'msg', 'msg.type', 'msg.t0', 'msg.t1', 'msg.t2', 'ts')]
print(f'\nUnusual keys: {unusual}')
