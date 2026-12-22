#!/usr/bin/env python3
"""
Packet differential engine.

Reads two capture files (or two log files) and produces a structured diff:
- new TCP sessions
- changed TCP payloads
- new JSON keys
- new message types
- changed node IDs
- changed topology
- new sources
- new destinations
- unknown frames
"""
import argparse, json, os, sys, re, time
from collections import Counter, defaultdict

def load_messages(path):
    """Load a log file, extract {timestamp, raw, parsed} records."""
    msgs = []
    with open(path, 'rb') as f:
        data = f.read()
    for line in data.split(b'\n'):
        line = line.strip()
        if not line:
            continue
        # Try to find a JSON-like frame in the line
        for match in re.finditer(rb'\{"[^"]*":', line):
            start = match.start()
            # Find the matching close brace (approx)
            depth = 0
            in_str = False
            esc = False
            for i in range(start, min(len(line), start + 4096)):
                c = line[i]
                if esc:
                    esc = False
                    continue
                if c == ord('\\'):
                    esc = True
                    continue
                if c == ord('"'):
                    in_str = not in_str
                    continue
                if not in_str:
                    if c == ord('{'):
                        depth += 1
                    elif c == ord('}'):
                        depth -= 1
                        if depth == 0:
                            j = line[start:i+1]
                            try:
                                obj = json.loads(j)
                                msgs.append({'raw_bytes': j, 'json': obj})
                            except Exception:
                                pass
                            break
    return msgs

def diff(before, after):
    """Diff two message lists."""
    result = {
        'before_count': len(before),
        'after_count': len(after),
        'new_types': [],
        'removed_types': [],
        'new_sources': [],
        'new_dests': [],
        'new_keys': set(),
        'new_payloads': [],
        'topology_changes': [],
    }
    before_types = Counter(m['json'].get('type') for m in before if 'json' in m)
    after_types = Counter(m['json'].get('type') for m in after if 'json' in m)
    for t in after_types:
        if t not in before_types:
            result['new_types'].append(t)
    for t in before_types:
        if t not in after_types:
            result['removed_types'].append(t)

    before_payloads = set()
    after_payloads = set()
    for m in before:
        if 'json' in m and m['json'].get('type') in (8, 9):
            before_payloads.add(m['json'].get('msg', ''))
    for m in after:
        if 'json' in m and m['json'].get('type') in (8, 9):
            after_payloads.add(m['json'].get('msg', ''))
    result['new_payloads'] = list(after_payloads - before_payloads)
    result['removed_payloads'] = list(before_payloads - after_payloads)

    before_sources = Counter()
    after_sources = Counter()
    for m in before:
        if 'json' in m:
            j = m['json']
            before_sources[(j.get('from'), j.get('type'))] += 1
    for m in after:
        if 'json' in m:
            j = m['json']
            after_sources[(j.get('from'), j.get('type'))] += 1
    for (src, t), cnt in after_sources.items():
        if (src, t) not in before_sources:
            result['new_sources'].append((hex(src) if src else None, t, cnt))
    for (src, t), cnt in before_sources.items():
        if (src, t) not in after_sources:
            result['removed_sources'].append((hex(src) if src else None, t, cnt))

    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('before')
    ap.add_argument('after')
    args = ap.parse_args()
    print(f"Loading {args.before}...")
    before = load_messages(args.before)
    print(f"  {len(before)} messages")
    print(f"Loading {args.after}...")
    after = load_messages(args.after)
    print(f"  {len(after)} messages")
    print()
    result = diff(before, after)
    print(json.dumps(result, indent=2, default=str))

if __name__ == "__main__":
    main()
