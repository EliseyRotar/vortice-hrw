#!/usr/bin/env python3
"""Analyze TCP stream from raw_frames.log."""
import re
from collections import Counter

with open(r'<PROJECT_DIR>\captures\telemetry\raw_frames.log', 'r') as f:
    data = f.read()

recv_msgs = []
send_msgs = []
for line in data.split('\n'):
    m = re.match(r'(\d+:\d+:\d+\.\d+) RECV b\'(.+?)\'', line)
    if m:
        ts, content = m.groups()
        recv_msgs.append((ts, content))
    m = re.match(r'(\d+:\d+:\d+\.\d+) SEND b\'(.+?)\'', line)
    if m:
        ts, content = m.groups()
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

print(f'\nRECV frame length stats: min={min(recv_lengths)} max={max(recv_lengths)} avg={sum(recv_lengths)/len(recv_lengths):.1f}')

# Find RECV frames that are NOT standard painlessMesh types
nonstd = []
for ts, c in recv_msgs:
    m = re.search(r'"type":(\d+)', c)
    if m:
        t = int(m.group(1))
        if t not in (4, 5, 6, 8):
            nonstd.append((ts, c))
print(f'\nNon-standard types in RECV: {len(nonstd)}')
for ts, c in nonstd[:10]:
    print(f'  {ts}  {c[:120]}')

# Check for concatenated frames (multiple \x00 in one capture)
multi = []
for ts, c in recv_msgs:
    if c.count('}{') > 0:
        multi.append((ts, c))
print(f'\nConcatenated RECV frames (multiple JSON in one): {len(multi)}')
for ts, c in multi[:3]:
    print(f'  {ts}  {c[:200]}')

# Check for any frame where msg field is NOT a simple S/M string
odd = []
for ts, c in recv_msgs:
    if '"type":8' in c and '"from":1367035235' in c:
        m = re.search(r'"msg":"([^"]*)"', c)
        if m:
            msg = m.group(1)
            if msg not in ('S1\\r', 'S2\\r', 'S3\\r', 'S4\\r', 'S5\\r',
                           'M0\\r', 'M1\\r', 'M2\\r', 'M3\\r',
                           'S1\r', 'S2\r', 'S3\r', 'S4\r', 'S5\r',
                           'M0\r', 'M1\r', 'M2\r', 'M3\r'):
                odd.append((ts, msg))
print(f'\nDevice type 8 with UNUSUAL msg: {len(odd)}')
for ts, msg in odd[:5]:
    print(f'  {ts}  {msg!r}')

# Look for any long frames (could be a big payload)
print('\nLargest 10 RECV frames:')
for ts, c in sorted(recv_msgs, key=lambda x: -len(x[1]))[:10]:
    print(f'  {ts}  len={len(c)}  {c[:80]}')
