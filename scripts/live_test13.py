#!/usr/bin/env python3
"""Try various nodeId patterns to see if any unlocks S/M control."""
import socket, time, json, sys, random

HOST = '10.77.99.1'
PORT = 5555

def test_node_id(node_id, label):
    print(f'\n=== {label} (nodeId=0x{node_id:08X}) ===')
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(20)
    try:
        s.connect((HOST, PORT))
    except Exception as e:
        print(f'  connect err: {e}')
        return
    print('  connected')

    TIME_OFFSET = 0
    def node_time():
        return int(time.monotonic() * 1_000_000) & 0xFFFFFFFF

    def send_json(obj, label2=''):
        payload = json.dumps(obj, separators=(',', ':')).encode() + b'\x00'
        s.sendall(payload)
        if label2:
            print(f'  SENT {label2}')

    def recv_all(end_time, label2=''):
        app = []
        while time.time() < end_time:
            try:
                data = s.recv(8192)
                if not data:
                    print(f'  [t={time.time():.1f}] closed ({label2})')
                    return app
                for f in data.split(b'\x00'):
                    if not f.strip():
                        continue
                    try:
                        j = json.loads(f)
                    except Exception:
                        continue
                    t = j.get('type')
                    if t == 4:
                        msg = j.get('msg', {})
                        mt = msg.get('type')
                        if mt == 0:
                            send_json({'type': 4, 'dest': j['from'], 'from': node_id, 'msg': {'type': 1, 't0': node_time() + TIME_OFFSET}})
                        elif mt == 1:
                            send_json({'type': 4, 'dest': j['from'], 'from': node_id, 'msg': {'type': 2, 't0': msg.get('t0', 0), 't1': node_time() + TIME_OFFSET, 't2': node_time() + TIME_OFFSET}})
                    elif t == 5:
                        send_json({'nodeId': node_id, 'type': 6, 'dest': j['from'], 'from': node_id})
                    elif t in (8, 9):
                        app.append(j)
                        print(f'  *** APP: {j!r}')
            except socket.timeout:
                pass
        return app

    # handshake
    recv_all(time.time() + 10)
    send_json({'nodeId': node_id, 'type': 5, 'dest': 0, 'from': node_id}, 'our NS')
    recv_all(time.time() + 5)
    send_json({'type': 4, 'dest': 0x517B4D63, 'from': node_id, 'msg': {'type': 0}}, 'TIME_SYNC')
    recv_all(time.time() + 8)

    # S3
    send_json({'type': 8, 'dest': 0, 'from': node_id, 'msg': 'S3\\r'}, 'S3')
    apps = recv_all(time.time() + 8, 'after S3')
    print(f'  S3 returned {len(apps)} app msgs')

    s.close()
    time.sleep(2)

# Test 1: random
test_node_id(0xAA17B4D6, 'random 0xAA17B4D6')

# Test 2: same prefix as device
test_node_id(0x517B4D64, 'next nodeId 0x517B4D64')

# Test 3: even more device-like
test_node_id(0x517B4D62, 'prev nodeId 0x517B4D62')

# Test 4: master-like 0x50xxxxxx
test_node_id(0x50123456, '0x50xxxxx')

# Test 5: nodeId 1
test_node_id(0x00000001, '0x00000001')

# Test 6: small nodeId
test_node_id(0x00001001, '0x00001001')

print('\nDONE')
