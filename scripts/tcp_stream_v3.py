#!/usr/bin/env python3
"""Analyze TCP stream from raw_frames.log."""
import re
from collections import Counter

with open(r'<PROJECT_DIR>\captures\telemetry\raw_frames.log', 'r') as f:
    data = f.read()

recv_msgs = []
send_msgs = []
# Format: "2026-09-05 17:09:01.801 RECV b'...'"
# Or:     "2026-09-05 17:09:01.639 SEND b'...\\x00'"
for line in data.split('\n'):
    m = re.match(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d+\.\d+)\s+(RECV|SEND)\s+b[\'"](.+?)[\'"]\s*$', line)
    if m:
        ts, direction, content = m.groups()
        if direction == 'RECV':
            recv_msgs.append((ts, content))
        else:
            send_msgs.append((ts, content))

print(f'Total RECV frames: {len(recv_msgs)}')
print(f'Total SEND frames: {len(send_msgs)}')

# Count frame types from RECV
recv_types = Counter()
recv_lengths = []
for ts, c in recv_msgs:
    m = re.search(r'"type":(\d+)', c)
    if m:
        recv_types[int(m.group(1))] += 1
    recv_lengths.append(len(c))

print('\nRECV types:')
for t, c in sorted(recv_types.items()):
    print(f'  type {t}: {c}')

if recv_lengths:
    print(f'\nRECV frame length stats: min={min(recv_lengths)} max={max(recv_lengths)} avg={sum(recv_lengths)/len(recv_lengths):.1f}')

# Find RECV frames that are NOT standard painlessMesh types
nonstd = []
for ts, c in recv_msgs:
    m = re.search(r'"type":(\d+)', c)
    if m:
        t = int(m.group(1))
        if t not in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
            nonstd.append((ts, c))
print(f'\nNon-standard types (not 3-12): {len(nonstd)}')
for ts, c in nonstd[:10]:
    print(f'  {ts}  {c[:120]}')

# Check for concatenated frames
multi = []
for ts, c in recv_msgs:
    n_obj = c.count('{"type":')
    if n_obj > 1:
        multi.append((ts, c, n_obj))
print(f'\nLines with multiple JSON objects: {len(multi)}')
for ts, c, n in multi[:3]:
    print(f'  {ts}  {n} objs  {c[:200]}')

# Check for any frame where msg field is NOT a simple S/M string
odd = []
known = ('S1\\\\r', 'S2\\\\r', 'S3\\\\r', 'S4\\\\r', 'S5\\\\r',
         'M0\\\\r', 'M1\\\\r', 'M2\\\\r', 'M3\\\\r',
         'S1\\r', 'S2\\r', 'S3\\r', 'S4\\r', 'S5\\r',
         'M0\\r', 'M1\\r', 'M2\\r', 'M3\\r',
         'S1\r', 'S2\r', 'S3\r', 'S4\r', 'S5\r',
         'M0\r', 'M1\r', 'M2\r', 'M3\r')
for ts, c in recv_msgs:
    if '"type":8' in c and '"from":1367035235' in c:
        m = re.search(r'"msg":"([^"]*)"', c)
        if m:
            msg = m.group(1)
            if msg not in known:
                odd.append((ts, msg))
print(f'\nDevice type 8 with UNUSUAL msg: {len(odd)}')
for ts, msg in odd[:5]:
    print(f'  {ts}  {msg!r}')

# Look for any long frames
print('\nLargest 10 RECV frames:')
for ts, c in sorted(recv_msgs, key=lambda x: -len(x[1]))[:10]:
    print(f'  {ts}  len={len(c)}  {c[:100]}')

# Look for unusual msg in SEND (test traffic)
print('\nLargest 10 SEND frames:')
for ts, c in sorted(send_msgs, key=lambda x: -len(x[1]))[:5]:
    print(f'  {ts}  len={len(c)}  {c[:100]}')
