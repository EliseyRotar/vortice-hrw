#!/usr/bin/env python3
"""Try S/M with the full handshake, then check if any S/M arrives from device."""
import socket, time, json, sys, random

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID == 0x517B4D63:
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
print(f'Using nodeId=0x{NODE_ID:08X}')

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(20)
s.connect((HOST, PORT))
print('connected')

TIME_OFFSET = 0
def node_time():
    return int(time.monotonic() * 1_000_000) & 0xFFFFFFFF

def send_json(obj, label=''):
    payload = json.dumps(obj, separators=(',', ':')).encode() + b'\x00'
    s.sendall(payload)
    print(f'  [t={time.time():.1f}] SENT {label}')

def recv_all(end_time, label=''):
    """Read everything, count app msgs, handle handshakes."""
    app = []
    while time.time() < end_time:
        try:
            data = s.recv(8192)
            if not data:
                print(f'  [t={time.time():.1f}] connection closed ({label})')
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
                        send_json({'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 1, 't0': node_time() + TIME_OFFSET}}, 'TIME_REQ')
                    elif mt == 1:
                        send_json({'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 2, 't0': msg.get('t0', 0), 't1': node_time() + TIME_OFFSET, 't2': node_time() + TIME_OFFSET}}, 'TIME_REPLY')
                elif t == 5:
                    send_json({'nodeId': NODE_ID, 'type': 6, 'dest': j['from'], 'from': NODE_ID}, 'NS_REPLY')
                elif t in (8, 9):
                    app.append(j)
                    print(f'  [t={time.time():.1f}] *** APP MSG: {j!r}')
                else:
                    pass
        except socket.timeout:
            pass
    return app

# 1: Wait for device NS, reply, send our NS, then time sync
print('\n=== Phase 1: handshake ===')
recv_all(time.time() + 12, 'phase 1')
send_json({'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
recv_all(time.time() + 5, 'after our NS')
send_json({'type': 4, 'dest': 0x517B4D63, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
recv_all(time.time() + 10, 'time sync')

# 2: S1 first
print('\n=== Phase 2: send S1 ===')
send_json({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'S1\\r'}, 'S1\\r')
app1 = recv_all(time.time() + 8, 'after S1')
print(f'  S1 returned {len(app1)} app msgs')
for a in app1:
    print(f'    {a}')

# 3: S3
print('\n=== Phase 3: send S3 ===')
send_json({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'S3\\r'}, 'S3\\r')
app2 = recv_all(time.time() + 8, 'after S3')
print(f'  S3 returned {len(app2)} app msgs')
for a in app2:
    print(f'    {a}')

# 4: S5
print('\n=== Phase 4: send S5 ===')
send_json({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'S5\\r'}, 'S5\\r')
app3 = recv_all(time.time() + 8, 'after S5')
print(f'  S5 returned {len(app3)} app msgs')
for a in app3:
    print(f'    {a}')

# 5: M0
print('\n=== Phase 5: send M0 ===')
send_json({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'M0\\r'}, 'M0\\r')
app4 = recv_all(time.time() + 8, 'after M0')
print(f'  M0 returned {len(app4)} app msgs')
for a in app4:
    print(f'    {a}')

# 6: Long listen
print('\n=== Phase 6: long listen 60s ===')
app_long = recv_all(time.time() + 60, 'long listen')
print(f'  long listen returned {len(app_long)} app msgs')
for a in app_long:
    print(f'    {a}')

s.close()
print('done')
