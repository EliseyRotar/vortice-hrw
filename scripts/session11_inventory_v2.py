#!/usr/bin/env python3
"""More accurate packet inventory - nested msg type."""
import re, os, json
from collections import Counter

ROOT = r"<PROJECT_DIR>"
captures = []
for root, dirs, files in os.walk(os.path.join(ROOT, 'captures')):
    for f in files:
        if f.endswith('.log'):
            captures.append(os.path.join(root, f))

# Parse line-by-line and look for top-level "type" only at the start
all_msgs = []
for cap in captures:
    try:
        with open(cap, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                # Find a JSON object in this line
                # Look for JSON that starts with {"type":...
                m = re.search(r'\{[^{}]*\}', line)
                if m:
                    try:
                        j = json.loads(m.group())
                        # Top-level must have type as int
                        if 'type' in j and isinstance(j['type'], int):
                            all_msgs.append((cap, j))
                    except Exception:
                        pass
    except Exception:
        continue

print(f'Total messages: {len(all_msgs)}')
types = Counter()
for cap, j in all_msgs:
    t = j.get('type')
    types[t] += 1

print('\nTop-level types:')
for t, cnt in sorted(types.items()):
    print(f'  type {t}: {cnt}')

# Now: device-originated only
print('\nDevice-originated (from=0x517B4D63) only:')
device_types = Counter()
for cap, j in all_msgs:
    if j.get('from') == 0x517B4D63:
        t = j.get('type')
        device_types[t] += 1
for t, cnt in sorted(device_types.items()):
    print(f'  type {t}: {cnt}')

# Check for non-standard types
print('\nNon-standard types:')
for t in sorted(types.keys()):
    if t not in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
        print(f'  type {t}: {types[t]}')

# Find the unique nodeIds that the device has been seen with
print('\nDevice nodeIds observed in captures:')
device_nodeids = Counter()
for cap, j in all_msgs:
    if j.get('from') == 0x517B4D63:
        device_nodeids['from'] += 1
    if j.get('dest') == 0x517B4D63:
        device_nodeids['dest'] += 1
    if j.get('nodeId') == 0x517B4D63:
        device_nodeids['nodeId'] += 1
for k, v in device_nodeids.items():
    print(f'  {k}=0x517B4D63: {v}')

# Check device's app_msgs
print('\nDevice-originated type 8 payloads:')
device_payloads = Counter()
for cap, j in all_msgs:
    if j.get('from') == 0x517B4D63 and j.get('type') == 8:
        msg = j.get('msg', '')
        device_payloads[repr(msg)] += 1
for p, c in device_payloads.most_common(30):
    print(f'  {c}x {p}')

# Type 7 from anyone
print('\nType 7 CONTROL from any source:')
t7 = []
for cap, j in all_msgs:
    if j.get('type') == 7:
        t7.append((cap, j))
print(f'  total: {len(t7)}')
for cap, j in t7[:5]:
    print(f'  {cap[len(ROOT)+1:]}: {j}')

# Type 3 from anyone
print('\nType 3 TIME_DELAY from any source:')
t3 = []
for cap, j in all_msgs:
    if j.get('type') == 3:
        t3.append((cap, j))
print(f'  total: {len(t3)}')
for cap, j in t3[:5]:
    print(f'  {cap[len(ROOT)+1:]}: {j}')

# Type 10/11/12
print('\nTypes 10/11/12 (OTA):')
for tt in (10, 11, 12):
    cnt = sum(1 for cap, j in all_msgs if j.get('type') == tt)
    print(f'  type {tt}: {cnt}')

# Check for any msg starting with unexpected patterns
print('\nAny msg with "VOR_" or "VORTICE" or sensor keys?')
import re as _re
sensor_keys = ['TEMP', 'HUM', 'LUX', 'LIGHT', 'FILTER', 'STATE', 'STATUS', 'VERSION', 'UPTIME', 'WIFI', 'IP', 'MAC']
for cap, j in all_msgs:
    if j.get('from') == 0x517B4D63:
        s = str(j).upper()
        for k in sensor_keys:
            if k in s and not (k == 'S' or k == 'M'):
                # check if the key is actually present in a JSON
                if _re.search(rf'"{k}"', str(j)):
                    print(f'  FOUND: {j} in {cap[len(ROOT)+1:]}')
                    break
