#!/usr/bin/env python3
"""Test: don't send our NODE_SYNC, just reply and listen."""
import socket, time, json, sys, random

HOST = '10.77.99.1'
PORT = 5555

def test(node_id, label, extra_after_reply=None, listen_secs=30):
    print(f'\n=== {label} (nodeId=0x{node_id:08X}) ===')
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(8)
    try:
        s.connect((HOST, PORT))
    except Exception as e:
        print(f'  connect error: {e}')
        return

    # Wait for device's NODE_SYNC
    device_ns = None
    deadline = time.time() + 15
    while time.time() < deadline:
        try:
            data = s.recv(8192)
            if not data:
                break
            for f in data.split(b'\x00'):
                if not f.strip():
                    continue
                try:
                    j = json.loads(f)
                    if j.get('type') == 5:
                        device_ns = j
                        break
                except Exception:
                    pass
            if device_ns:
                break
        except socket.timeout:
            pass

    if not device_ns:
        print('  never got device NS')
        s.close()
        return

    print(f'  RECV device NS: subs={device_ns.get("subs")}')

    # Reply to device with type 6
    reply = json.dumps({
        'nodeId': node_id, 'type': 6, 'dest': device_ns['from'], 'from': node_id,
    }, separators=(',', ':')).encode() + b'\x00'
    s.sendall(reply)
    print(f'  SENT reply (type 6)')

    if extra_after_reply:
        time.sleep(1)
        for msg in extra_after_reply:
            payload = json.dumps(msg, separators=(',', ':')).encode() + b'\x00'
            s.sendall(payload)
            print(f'  SENT {payload!r}')

    # Now listen for a while
    print(f'  listening {listen_secs}s...')
    end = time.time() + listen_secs
    all_msgs = []
    while time.time() < end:
        try:
            data = s.recv(8192)
            if not data:
                print(f'  [t={time.time()}] connection closed by device')
                break
            for f in data.split(b'\x00'):
                if f.strip():
                    all_msgs.append(f)
                    print(f'  RECV: {f!r}')
        except socket.timeout:
            pass

    s.close()
    print(f'  total: {len(all_msgs)} messages')

# Test 1: Just reply and listen (no extras)
test(0x12345678, 'reply-and-listen', None, 25)

# Test 2: Reply + S3 broadcast (skip our NS)
test(0x12345678, 'reply+S3-bcast', [
    {'type': 8, 'dest': 0, 'from': 0x12345678, 'msg': json.dumps({'S': 3}, separators=(',', ':'))}
], 15)

# Test 3: Reply + S3 single
test(0x12345678, 'reply+S3-single', [
    {'type': 9, 'dest': 0x517B4D63, 'from': 0x12345678, 'msg': json.dumps({'S': 3}, separators=(',', ':'))}
], 15)

# Test 4: Reply + Time sync
test(0x12345678, 'reply+time-sync', [
    {'type': 4, 'dest': 0x517B4D63, 'from': 0x12345678, 'msg': {'type': 0}}
], 15)

# Test 5: Try with different nodeId
test(0xDEADBEEF, 'reply-only-DEADBEEF', None, 20)

print('\nDONE')
