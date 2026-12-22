#!/usr/bin/env python3
"""Adversarial search: check if any device-originated type 8 msg is JSON
(not a plain S/M string), and check for any namedMesh-style 'topic' field."""
import os, re, json
from collections import Counter

ROOT = r"<PROJECT_DIR>\captures"
device_msgs = []
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                for line in fh:
                    # Look for "type":8 with "from":1367035235 (or 0x517b4d63)
                    m = re.search(r'(\{\s*"type"\s*:\s*8\s*,\s*"dest"\s*:[^}]*?"from"\s*:\s*1367035235\s*,\s*"msg"\s*:\s*"([^"]*)"\s*\})', line)
                    if m:
                        full = m.group(1)
                        msg = m.group(2)
                        device_msgs.append((path, full, msg))
        except Exception:
            continue

print(f'Device-originated type 8 messages: {len(device_msgs)}')
unique_msgs = Counter()
for p, full, msg in device_msgs:
    unique_msgs[msg] += 1
for m, c in unique_msgs.most_common(30):
    # Try to parse msg as JSON
    try:
        j = json.loads(m)
        print(f'  {c}x  msg=JSON! {j}')
    except Exception:
        print(f'  {c}x  msg={m!r}')

# Also check: any device-originated type 8 with msg that's NOT a string
print('\n--- Non-string msg in type 8 from device ---')
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        # Look for type 8 with msg: not a quoted string
        m = re.findall(r'"type"\s*:\s*8\s*,[^{}]*?"from"\s*:\s*1367035235\s*,[^{}]*?"msg"\s*:\s*(\{[^}]*\})', data)
        for found in m:
            print(f'  {path[len(ROOT)+1:]}: msg={found!r}')

print('\n--- Check for type 8 from device with msg field as number, bool, etc. ---')
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        # Look for type 8 with msg: NUMBER or BOOL (not string, not object)
        m = re.findall(r'"type"\s*:\s*8\s*,[^{}]*?"from"\s*:\s*1367035235\s*,[^{}]*?"msg"\s*:\s*([\d\.\-]+|true|false|null)', data)
        for found in m:
            print(f'  {path[len(ROOT)+1:]}: msg={found!r}')

# Check for any "topic" field in any type 8
print('\n--- Any "topic" field in any message from any source ---')
for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        if '"topic"' in data:
            for m in re.finditer(r'(\{[^{}]*"topic"[^{}]*\})', data):
                j = m.group(1)
                try:
                    j_parsed = json.loads(j)
                    src = j_parsed.get('from', 'unknown')
                    if src == 1367035235 or src == 0x517B4D63:
                        print(f'  DEVICE TOPIC: {j_parsed}')
                    else:
                        # just show the topic
                        print(f'  {path[len(ROOT)+1:]}: from={hex(src) if isinstance(src,int) else src} topic={j_parsed.get("topic")}')
                except Exception:
                    pass

# Also: any S/M that arrives at different encoding (escape codes?)
print('\n--- Any non-trivial msg content in device-originated type 8 ---')
import html
for p, full, msg in device_msgs[:50]:
    if msg not in ('S1\\r', 'S2\\r', 'S3\\r', 'S4\\r', 'S5\\r',
                    'M0\\r', 'M1\\r', 'M2\\r', 'M3\\r',
                    'S1\r', 'S2\r', 'S3\r', 'S4\r', 'S5\r',
                    'M0\r', 'M1\r', 'M2\r', 'M3\r'):
        # Show the whole message
        print(f'  {p[len(ROOT)+1:]}: full={full!r}')
