#!/usr/bin/env python3
"""Adversarial search: look for ANY message type > 4 in all captures,
especially types >= 13 (above painlessMesh default) and >= 20 (plugin)."""
import os, re, json
from collections import Counter

ROOT = r"<PROJECT_DIR>\captures"
all_msgs_by_type = {}
all_keys_per_type = {}
all_msg_examples = {}

for root, dirs, files in os.walk(ROOT):
    for f in files:
        path = os.path.join(root, f)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
                data = fh.read()
        except Exception:
            continue
        for m in re.finditer(r'\{[^{}]*"type":\s*(\d+)[^{}]*\}', data):
            try:
                t = int(m.group(1))
                j = json.loads(m.group())
                # Also catch nested
                all_msgs_by_type.setdefault(t, []).append((path, j))
                if t not in all_keys_per_type:
                    all_keys_per_type[t] = Counter()
                for k in j.keys():
                    all_keys_per_type[t][k] += 1
            except Exception:
                pass

# Now also try to find any integer in JSON that could be a type field
# That's the type field at top level. Let me find any non-standard type.
print('Message types observed (top-level "type"):')
for t in sorted(all_msgs_by_type.keys()):
    n = len(all_msgs_by_type[t])
    print(f'  type {t}: {n}')

# Now look for unusual types > 12
print('\nNon-standard types (>= 13):')
unusual = [t for t in all_msgs_by_type if t >= 13]
if unusual:
    for t in unusual:
        n = len(all_msgs_by_type[t])
        print(f'  type {t}: {n}')
        for p, j in all_msgs_by_type[t][:3]:
            print(f'    {p[len(ROOT)+1:]}: {j}')
else:
    print('  NONE FOUND')

# Also check for msg.type nested values for unusual sub-types
print('\nLooking for any unusual "msg.type" sub-types in time-sync messages:')
ts_subtypes = Counter()
for t in all_msgs_by_type.get(4, []):
    p, j = t
    msg = j.get('msg', {})
    if isinstance(msg, dict):
        st = msg.get('type')
        ts_subtypes[st] += 1
for s, c in ts_subtypes.most_common():
    print(f'  msg.type={s}: {c}')

# Look for any "msg" field that is a dict (could be a state object)
print('\nAll top-level keys in all type 8 messages:')
all_keys = Counter()
for p, j in all_msgs_by_type.get(8, []):
    for k in j.keys():
        all_keys[k] += 1
    if 'msg' in j and isinstance(j['msg'], dict):
        for k in j['msg'].keys():
            all_keys[f'msg.{k}'] += 1
for k, c in all_keys.most_common(40):
    print(f'  {k}: {c}')

# Look for msg field that is NOT a string
print('\nNon-string msg field types in type 8:')
nonstr = Counter()
for p, j in all_msgs_by_type.get(8, []):
    msg = j.get('msg')
    t = type(msg).__name__
    nonstr[t] += 1
for t, c in nonstr.most_common():
    print(f'  msg type={t}: {c}')

# Look for type 9 SINGLE in any capture
print('\nType 9 (SINGLE) by source:')
type9_sources = Counter()
for p, j in all_msgs_by_type.get(9, []):
    type9_sources[j.get('from')] += 1
for s, c in type9_sources.most_common():
    print(f'  from={hex(s) if s else None}: {c}')

# Now look at the wlan_trace.pcapng - extract anything with TCP/5555
print('\nSearching wlan_trace.pcapng for any 802.11/TCP/5555 traffic...')
import struct
wlan_path = r"<PROJECT_DIR>\captures\wlan_trace.pcapng"
# Actually pcapng parsing is complex - let me look at the existing extracted log
wlan_log = r"<PROJECT_DIR>\captures\wlan_trace.pcapng"
# Just check for any non-JSON bytes
print('  (pcapng parsing is complex; checking other .log files in captures/ instead)')
