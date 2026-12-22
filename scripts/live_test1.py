#!/usr/bin/env python3
"""Live tests against the device at 10.77.99.1:5555."""
import socket, time, json, sys

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = 0x12345678
DEVICE_NODE_ID = 0x517B4D63

def connect_and_test(label, send_bytes=None, recv_timeout=4.0, wait_after_send=0.5):
    print(f'\n=== {label} ===')
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(3)
    try:
        s.connect((HOST, PORT))
        print(f'  connected')
        if send_bytes is not None:
            time.sleep(wait_after_send)
            s.sendall(send_bytes)
            print(f'  sent: {send_bytes!r}')
            try:
                data = s.recv(8192)
                print(f'  RECV: {data!r}')
            except socket.timeout:
                print(f'  no response (timeout {recv_timeout}s)')
        else:
            try:
                data = s.recv(8192)
                print(f'  RECV (no send): {data!r}')
            except socket.timeout:
                print(f'  no response (timeout, no send)')
        time.sleep(0.3)
    except Exception as e:
        print(f'  ERROR: {e}')
    finally:
        try:
            s.close()
        except OSError:
            pass
    time.sleep(1)

print('TEST 1: Connect only, no send')
connect_and_test('connect-only', None)

print('\nTEST 2: Send just \\x00 (null terminate)')
connect_and_test('null-only', b'\x00')

print('\nTEST 3: Send empty {} ')
connect_and_test('empty-brace', b'{}\x00')

print('\nTEST 4: Send valid time sync type 4 (msg type 0 = TIME_SYNC_REQUEST)')
ts_payload = json.dumps({'type': 4, 'dest': 0, 'from': NODE_ID, 'msg': {'type': 0}}, separators=(',', ':')).encode() + b'\x00'
connect_and_test('time-sync', ts_payload)

print('\nTEST 5: Send NODE_SYNC type 5 (current default)')
ns_payload = json.dumps({'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, separators=(',', ':')).encode() + b'\x00'
connect_and_test('node-sync-default', ns_payload)

print('\nTEST 6: Send S3 broadcast (type 8)')
s3_bcast = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps({'S': 3}, separators=(',', ':'))}, separators=(',', ':')).encode() + b'\x00'
connect_and_test('S3-broadcast', s3_bcast, recv_timeout=8)

print('\nTEST 7: Send S3 single (type 9) to device')
s3_single = json.dumps({'type': 9, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': json.dumps({'S': 3}, separators=(',', ':'))}, separators=(',', ':')).encode() + b'\x00'
connect_and_test('S3-single', s3_single, recv_timeout=8)

print('\nDONE')
