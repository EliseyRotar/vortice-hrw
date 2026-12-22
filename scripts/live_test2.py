#!/usr/bin/env python3
"""Live sequential test - keep connection open, send multiple things."""
import socket, time, json, sys

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = 0x12345678
DEVICE_NODE_ID = 0x517B4D63

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(8)
s.connect((HOST, PORT))
print('connected')

# Try NODE_SYNC first
ns = json.dumps({'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, separators=(',', ':')).encode() + b'\x00'
s.sendall(ns)
print(f'SENT ns: {ns!r}')
time.sleep(3)
try:
    data = s.recv(8192)
    print(f'RECV after ns: {data!r}')
except socket.timeout:
    print('RECV ns: timeout')

# Then TIME_SYNC
ts = json.dumps({'type': 4, 'dest': 0, 'from': NODE_ID, 'msg': {'type': 0}}, separators=(',', ':')).encode() + b'\x00'
s.sendall(ts)
print(f'SENT ts: {ts!r}')
time.sleep(3)
try:
    data = s.recv(8192)
    print(f'RECV after ts: {data!r}')
except socket.timeout:
    print('RECV ts: timeout')

# Then NODE_SYNC again (after time sync)
s.sendall(ns)
print(f'SENT ns again: {ns!r}')
time.sleep(3)
try:
    data = s.recv(8192)
    print(f'RECV after ns2: {data!r}')
except socket.timeout:
    print('RECV ns2: timeout')

# Now S3 broadcast
s3 = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps({'S': 3}, separators=(',', ':'))}, separators=(',', ':')).encode() + b'\x00'
s.sendall(s3)
print(f'SENT s3 bcast: {s3!r}')
time.sleep(3)
try:
    data = s.recv(8192)
    print(f'RECV after s3: {data!r}')
except socket.timeout:
    print('RECV s3: timeout')

# Single S3 to device
s3s = json.dumps({'type': 9, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': json.dumps({'S': 3}, separators=(',', ':'))}, separators=(',', ':')).encode() + b'\x00'
s.sendall(s3s)
print(f'SENT s3 single: {s3s!r}')
time.sleep(3)
try:
    data = s.recv(8192)
    print(f'RECV after s3s: {data!r}')
except socket.timeout:
    print('RECV s3s: timeout')

# Try M0 broadcast
m0 = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps({'M': 0}, separators=(',', ':'))}, separators=(',', ':')).encode() + b'\x00'
s.sendall(m0)
print(f'SENT m0: {m0!r}')
time.sleep(3)
try:
    data = s.recv(8192)
    print(f'RECV after m0: {data!r}')
except socket.timeout:
    print('RECV m0: timeout')

# Long wait - any device-originated messages?
print('Long wait for device-originated messages...')
for i in range(6):
    time.sleep(5)
    try:
        data = s.recv(8192)
        if data:
            print(f'  [{i*5}s] RECV: {data!r}')
    except socket.timeout:
        pass

s.close()
print('done')
