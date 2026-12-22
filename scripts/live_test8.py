#!/usr/bin/env python3
"""Try S/M with the CORRECT format: msg is a JSON string of S/M + \\r (literal backslash + r)."""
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

# Wait for type 6 reply
time.sleep(2)

def send_app_msg(payload_str, label=''):
    """Send type 8 broadcast with payload as a string."""
    # payload_str is a Python string like 'S3\\r' which is S, 3, backslash, r
    msg = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': payload_str}, separators=(',', ':')).encode() + b'\x00'
    s.sendall(msg)
    print(f'  [t={time.time():.1f}] SENT {label}: hex={msg.hex()}')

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

# Try S3 with the CORRECT format - msg is 'S3\r' (S, 3, backslash, r)
# In Python: 'S3\\r' is the literal S,3,\,r (4 chars)
print('\n--- Test 1: S3 with literal backslash-r ---')
send_app_msg('S3\\r', 'S3\\r')
recv_loop(time.time() + 8, 'after S3')

# S1
print('\n--- Test 2: S1 with literal backslash-r ---')
send_app_msg('S1\\r', 'S1\\r')
recv_loop(time.time() + 8, 'after S1')

# M0
print('\n--- Test 3: M0 with literal backslash-r ---')
send_app_msg('M0\\r', 'M0\\r')
recv_loop(time.time() + 8, 'after M0')

# M3
print('\n--- Test 4: M3 with literal backslash-r ---')
send_app_msg('M3\\r', 'M3\\r')
recv_loop(time.time() + 8, 'after M3')

# Just '3' (no S prefix)
print('\n--- Test 5: bare 3 (no prefix) ---')
send_app_msg('3', 'bare 3')
recv_loop(time.time() + 8, 'after bare 3')

# Just S3 without \\r
print('\n--- Test 6: S3 without \\r ---')
send_app_msg('S3', 'S3 plain')
recv_loop(time.time() + 8, 'after S3 plain')

# S0 (off?)
print('\n--- Test 7: S0 ---')
send_app_msg('S0\\r', 'S0')
recv_loop(time.time() + 8, 'after S0')

# Long listen
print('\n--- Long listen 20s ---')
recv_loop(time.time() + 20, 'long listen')

s.close()
print('done')
