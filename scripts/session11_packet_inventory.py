#!/usr/bin/env python3
"""Exhaustive packet-type inventory from all captures."""
import json, re, os
from collections import Counter

ROOT = r"<PROJECT_DIR>"
captures = []
for root, dirs, files in os.walk(os.path.join(ROOT, 'captures')):
    for f in files:
        if f.endswith('.log'):
            captures.append(os.path.join(root, f))

all_msgs = []
for cap in captures:
    try:
        with open(cap, 'r', encoding='utf-8', errors='ignore') as f:
            data = f.read()
    except Exception:
        continue
    for m in re.finditer(r'\{[^{}]*"type":\s*\d+[^{}]*\}', data):
        try:
            j = json.loads(m.group())
            all_msgs.append((cap, j))
        except Exception:
            pass

print(f'Total capture files: {len(captures)}')
print(f'Total parsed messages: {len(all_msgs)}')

# Group by type
types = Counter()
sources_by_type = {}
for cap, j in all_msgs:
    t = j.get('type')
    types[t] += 1
    src = j.get('from')
    if t not in sources_by_type:
        sources_by_type[t] = Counter()
    if src is not None:
        sources_by_type[t][src] += 1

print('\nMessage types (all sources, all captures):')
for t, cnt in sorted(types.items()):
    srcs = sources_by_type.get(t, Counter())
    src_str = ', '.join(f'0x{s:08X}({c})' for s, c in srcs.most_common(5))
    print(f'  type {t}: {cnt} msgs, sources: {src_str}')

# Filter ONLY device-originated
print('\nMessages ORIGINATING FROM DEVICE 0x517B4D63:')
device_types = Counter()
device_payloads = Counter()
for cap, j in all_msgs:
    if j.get('from') == 0x517B4D63:
        t = j.get('type')
        device_types[t] += 1
        if t in (8, 9):
            msg = j.get('msg', '')
            device_payloads[repr(msg)] += 1
for t, cnt in sorted(device_types.items()):
    print(f'  type {t}: {cnt}')
print('\nDevice type 8/9 payload strings:')
for p, c in device_payloads.most_common(30):
    print(f'  {c}x {p}')

# Now look for any types other than 4, 5, 6, 8, 9
print('\nNon-standard types observed (if any):')
unusual = [t for t in types if t not in (4, 5, 6, 8, 9)]
if unusual:
    for t in unusual:
        print(f'  type {t}: {types[t]} msgs')
else:
    print('  (none - only 4, 5, 6, 8, 9 observed)')

# Files
print('\nCapture files with messages:')
file_counts = Counter(cap for cap, _ in all_msgs)
for f, c in file_counts.most_common(20):
    print(f'  {c} msgs: {f[len(ROOT)+1:]}')
