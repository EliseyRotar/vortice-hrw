#!/usr/bin/env python3
"""Try S/M in the correct format: plain string with \\r."""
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
print(f'  SENT type 6')

# Send our NODE_SYNC
our_ns = json.dumps({
    'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID,
}, separators=(',', ':')).encode() + b'\x00'
s.sendall(our_ns)
print(f'  SENT our ns')

# Now wait for any device replies and then send S3 with CORRECT format
def send_app_msg(payload_str, label=''):
    """Send type 8 broadcast with payload as a string with \\r."""
    payload = payload_str.encode('ascii') + b'\r'
    msg = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': payload.decode('ascii')}, separators=(',', ':')).encode() + b'\x00'
    s.sendall(msg)
    print(f'  [t={time.time():.1f}] SENT {label or payload!r}: {msg!r}')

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

# Listen briefly
recv_loop(time.time() + 5, 'pre-commands')

# S3 with correct format
send_app_msg('S3', 'S3 broadcast (correct fmt)')
recv_loop(time.time() + 8, 'after S3')

# M0
send_app_msg('M0', 'M0 broadcast (correct fmt)')
recv_loop(time.time() + 8, 'after M0')

# S1
send_app_msg('S1', 'S1 broadcast (correct fmt)')
recv_loop(time.time() + 8, 'after S1')

# M3
send_app_msg('M3', 'M3 broadcast (correct fmt)')
recv_loop(time.time() + 8, 'after M3')

# Try without \\r
print('\n  Testing without \\r terminator...')
payload = b'S3'
msg = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'S3'}, separators=(',', ':')).encode() + b'\x00'
s.sendall(msg)
print(f'  SENT no-CR: {msg!r}')
recv_loop(time.time() + 8, 'after S3 no-CR')

# Try as type 9 single
print('\n  Testing type 9 (single) with correct format...')
for cmd in ['S3', 'M0', 'S1', 'M3']:
    msg = json.dumps({'type': 9, 'dest': 0x517B4D63, 'from': NODE_ID, 'msg': f'{cmd}\r'}, separators=(',', ':')).encode() + b'\x00'
    s.sendall(msg)
    print(f'  SENT single {cmd}: {msg!r}')
    time.sleep(1)

recv_loop(time.time() + 10, 'after singles')

# Long listen
print('\n  Long listen 20s for any device-originated...')
recv_loop(time.time() + 20, 'long listen')

s.close()
print('done')
