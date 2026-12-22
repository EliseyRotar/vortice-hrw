#!/usr/bin/env python3
"""Detailed timing analysis of all device-originated S/M messages.
Look for patterns: paired S+M, sequences, timing-based events."""
import re, json
from collections import Counter, defaultdict

PATH = r"<PROJECT_DIR>\captures\telemetry\app_messages.log"
with open(PATH, 'r', encoding='utf-8', errors='ignore') as f:
    data = f.read()

# Find all app messages from device
msgs = []
for line in data.split('\n'):
    m = re.search(r'(\{.*"from"\s*:\s*1367035235.*\})', line)
    if m:
        try:
            j = json.loads(m.group(1))
            msgs.append(j)
        except Exception:
            pass

# Also load from raw_frames.log
RAW = r"<PROJECT_DIR>\captures\telemetry\raw_frames.log"
with open(RAW, 'r', encoding='utf-8', errors='ignore') as f:
    raw = f.read()

# Get timestamps for each device-originated message
ts_pattern = re.compile(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d+) RECV b\'([^\']+)\'')
events = []
for m in ts_pattern.finditer(raw):
    ts = m.group(1)
    raw_msg = m.group(2)
    # Find type 8 from device
    if '"type":8' in raw_msg and '"from":1367035235' in raw_msg:
        # Extract msg
        mm = re.search(r'"msg":"([^"]*)"', raw_msg)
        if mm:
            events.append((ts, mm.group(1)))

print(f'Total device type 8 events with timestamps: {len(events)}')
print('\nSequence of all S/M with timestamps:')
for ts, msg in events:
    print(f'  {ts}  {msg!r}')

# Look for clusters
print('\n\nCluster analysis (events within 60s of each other):')
prev_ts = None
cluster = []
for ts, msg in events:
    if prev_ts and (ts - prev_ts).total_seconds() < 60:
        cluster.append((ts, msg))
    else:
        if len(cluster) > 1:
            print(f'  Cluster of {len(cluster)} events:')
            for t, m in cluster:
                print(f'    {t}  {m!r}')
            print()
        cluster = [(ts, msg)]
    prev_ts = ts
if len(cluster) > 1:
    print(f'  Cluster of {len(cluster)} events:')
    for t, m in cluster:
        print(f'    {t}  {m!r}')

# Check for any S5 followed by something else (potential TIMED BOOST)
print('\n\nLook for S5 -> (something) patterns (TIMED BOOST expiry?):')
for i in range(len(events) - 1):
    if events[i][1] == 'S5\\r' or events[i][1] == 'S5\r':
        # Check next event
        next_msg = events[i+1][1]
        print(f'  S5 at {events[i][0]} -> next at {events[i+1][0]}: {next_msg!r}')

# Check for any "unexplained" S1 (like the original session 4/5 finding)
print('\n\nLook for S1 that may be AUTO NIGHT or TIMED BOOST:')
for i, (ts, msg) in enumerate(events):
    if msg in ('S1\\r', 'S1\r') and i > 0:
        prev = events[i-1]
        print(f'  S1 at {ts}, prev: {prev[0]}: {prev[1]!r}')

# Date distribution
print('\n\nDate distribution:')
date_count = Counter()
for ts, msg in events:
    date = ts.split(' ')[0]
    date_count[date] += 1
for d, c in sorted(date_count.items()):
    print(f'  {d}: {c} events')

# Hour distribution
print('\nHour distribution:')
hour_count = Counter()
for ts, msg in events:
    hour = ts.split(' ')[1].split(':')[0]
    hour_count[hour] += 1
for h, c in sorted(hour_count.items()):
    print(f'  {h}:00: {c} events')
