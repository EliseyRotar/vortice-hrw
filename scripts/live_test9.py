#!/usr/bin/env python3
"""Try S/M with SINGLE (type 9) addressing to device only, and from = 0."""
import socket, time, json, sys, random

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID == 0x517B4D63:
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
print(f'Using nodeId=0x{NODE_ID:08X}')

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(15)
s.connect((HOST, PORT))
print('connected')

# Wait for device NODE_SYNC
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
    sys.exit(1)
print(f'  RECV device NS: from={device_ns["from"]}')

# Reply with type 6
reply = json.dumps({
    'nodeId': NODE_ID, 'type': 6, 'dest': device_ns['from'], 'from': NODE_ID,
}, separators=(',', ':')).encode() + b'\x00'
s.sendall(reply)
print(f'  SENT type 6 reply')

# Send our NODE_SYNC
our_ns = json.dumps({
    'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID,
}, separators=(',', ':')).encode() + b'\x00'
s.sendall(our_ns)
print(f'  SENT our ns')

time.sleep(2)

def send_msg(payload, label=''):
    s.sendall(payload)
    print(f'  [t={time.time():.1f}] SENT {label}: hex={payload.hex()}')

def recv_loop(end, label=''):
    msgs = []
    while time.time() < end:
        try:
            data = s.recv(8192)
            if not data:
                print(f'  [t={time.time():.1f}] connection closed (during {label})')
                return msgs
            for f in data.split(b'\x00'):
                if f.strip():
                    msgs.append(f)
                    print(f'  [t={time.time():.1f}] RECV: {f!r}')
        except socket.timeout:
            pass
    return msgs

# Test variations:
# 1) S3 single to device (type 9) with our nodeId
print('\n--- Test A: type 9 single to device, msg S3\\r ---')
p = json.dumps({'type': 9, 'dest': 0x517B4D63, 'from': NODE_ID, 'msg': 'S3\\r'}, separators=(',', ':')).encode() + b'\x00'
send_msg(p, 'S3 single to device')
recv_loop(time.time() + 10, 'after single')

# 2) S3 single with from=0
print('\n--- Test B: type 9 single with from=0 ---')
p = json.dumps({'type': 9, 'dest': 0x517B4D63, 'from': 0, 'msg': 'S3\\r'}, separators=(',', ':')).encode() + b'\x00'
send_msg(p, 'S3 single from=0')
recv_loop(time.time() + 10, 'after single-0')

# 3) S3 broadcast with from=0
print('\n--- Test C: type 8 broadcast with from=0 ---')
p = json.dumps({'type': 8, 'dest': 0, 'from': 0, 'msg': 'S3\\r'}, separators=(',', ':')).encode() + b'\x00'
send_msg(p, 'S3 bcast from=0')
recv_loop(time.time() + 10, 'after bcast-0')

# 4) S3 with extra newline
print('\n--- Test D: S3\\n (newline instead of \\r) ---')
p = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'S3\n'}, separators=(',', ':')).encode() + b'\x00'
send_msg(p, 'S3 newline')
recv_loop(time.time() + 10, 'after newline')

# 5) Just 'S3' as msg
print('\n--- Test E: msg = "S3" (no terminator) ---')
p = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'S3'}, separators=(',', ':')).encode() + b'\x00'
send_msg(p, 'S3 bare')
recv_loop(time.time() + 10, 'after bare')

# 6) Just digit
print('\n--- Test F: msg = "3" (just digit) ---')
p = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': '3'}, separators=(',', ':')).encode() + b'\x00'
send_msg(p, '3 bare')
recv_loop(time.time() + 10, 'after 3 bare')

# 7) Try 'TIMER 30' (boost timer) - the manual mentions 'Timed Boost' for 30 min
print('\n--- Test G: msg = "TIMER 30" ---')
p = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'TIMER 30'}, separators=(',', ':')).encode() + b'\x00'
send_msg(p, 'TIMER 30')
recv_loop(time.time() + 10, 'after TIMER')

# Long listen
print('\n--- Long listen 30s ---')
recv_loop(time.time() + 30, 'long listen')

s.close()
print('done')
