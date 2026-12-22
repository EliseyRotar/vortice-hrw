import re
with open(r'<PROJECT_DIR>\captures\telemetry\raw_frames.log', 'rb') as f:
    data = f.read()
print(f'File size: {len(data)} bytes')
# Find S3 messages
matches = list(re.finditer(rb'"msg":"S3.{0,3}"', data))
print(f'Found {len(matches)} S3 messages')
for i, m in enumerate(matches[:3]):
    s, e = m.start(), m.end()
    print(f'  [{i}] bytes: {data[s:e]!r}')
    print(f'      hex: {data[s:e].hex()}')
# Find S3 with 0d (CR) nearby
matches = list(re.finditer(rb'"msg":"S3\\r"', data))
print(f'\nFound {len(matches)} "S3\\r" messages (literal backslash-r)')
for i, m in enumerate(matches[:3]):
    s, e = m.start(), m.end()
    print(f'  [{i}] bytes: {data[s:e]!r}')
    print(f'      hex: {data[s:e].hex()}')
# Try to find S3 followed by 0d (real CR)
matches = list(re.finditer(rb'"msg":"S3"\s*?\x00', data))
print(f'\nFound {len(matches)} S3 (no terminator)')
# Find M0/M3 too
for cmd in [b'S1', b'S5', b'M0', b'M3']:
    matches = list(re.finditer(b'"msg":"' + cmd + b'\\\\r"', data))
    print(f'\n{cmd} \\r: {len(matches)}')
    for i, m in enumerate(matches[:1]):
        s, e = m.start(), m.end()
        print(f'  bytes: {data[s:e]!r}, hex: {data[s:e].hex()}')
