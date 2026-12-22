#!/usr/bin/env python3
"""Test per-connection behavior - one request per socket."""
import socket, time, json, sys

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = 0x12345678
DEVICE_NODE_ID = 0x517B4D63

def test_one(label, payload, wait=3):
    print(f'\n=== {label} ===')
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(wait)
    try:
        s.connect((HOST, PORT))
        s.sendall(payload)
        print(f'  sent: {payload!r}')
        all_data = b''
        while True:
            try:
                data = s.recv(8192)
                if not data:
                    break
                all_data += data
            except socket.timeout:
                break
        print(f'  RECV total: {all_data!r}')
    except Exception as e:
        print(f'  ERROR: {e}')
    finally:
        s.close()
    time.sleep(1)

# Test NODE_SYNC
ns = json.dumps({'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, separators=(',', ':')).encode() + b'\x00'
test_one('NODE_SYNC', ns, wait=8)

# Test TIME_SYNC (just request)
ts = json.dumps({'type': 4, 'dest': 0, 'from': NODE_ID, 'msg': {'type': 0}}, separators=(',', ':')).encode() + b'\x00'
test_one('TIME_SYNC_REQ', ts, wait=8)

# Test S3 broadcast
s3 = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps({'S': 3}, separators=(',', ':'))}, separators=(',', ':')).encode() + b'\x00'
test_one('S3-bcast', s3, wait=10)

# Test S3 single to device
s3s = json.dumps({'type': 9, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': json.dumps({'S': 3}, separators=(',', ':'))}, separators=(',', ':')).encode() + b'\x00'
test_one('S3-single', s3s, wait=10)

# Test M0 broadcast
m0 = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps({'M': 0}, separators=(',', ':'))}, separators=(',', ':')).encode() + b'\x00'
test_one('M0-bcast', m0, wait=10)

# Test S3 with proper empty msg
s3_empty = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': '3'}, separators=(',', ':')).encode() + b'\x00'
test_one('S3-as-string-3', s3_empty, wait=10)

# Test raw S3 (just the string "3")
s3_raw = b'3\x00'
test_one('S3-raw-3', s3_raw, wait=10)

# Test what device sends first - raw read without sending
print('\n=== Device-initiated (no send, just listen) ===')
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(20)
s.connect((HOST, PORT))
all_data = b''
while True:
    try:
        data = s.recv(8192)
        if not data:
            break
        all_data += data
        print(f'  got: {data!r}')
    except socket.timeout:
        break
print(f'  device-initiated total: {all_data!r}')
s.close()

print('\nDONE')
