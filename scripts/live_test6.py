#!/usr/bin/env python3
"""Full handshake with fresh nodeId."""
import socket, time, json, sys, random

HOST = '10.77.99.1'
PORT = 5555

# Use a brand new nodeId
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
# Don't use 0x517B4D63 (device)
while NODE_ID == 0x517B4D63:
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
print(f'Using nodeId=0x{NODE_ID:08X}')

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(20)
try:
    s.connect((HOST, PORT))
except Exception as e:
    print(f'connect failed: {e}, retrying...')
    time.sleep(5)
    s.connect((HOST, PORT))
print('connected')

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
    sys.exit(1)

print(f'  RECV device NS: from={device_ns["from"]} subs={device_ns.get("subs")}')

# Reply with type 6 (NODE_SYNC_REPLY)
reply = json.dumps({
    'nodeId': NODE_ID, 'type': 6, 'dest': device_ns['from'], 'from': NODE_ID,
}, separators=(',', ':')).encode() + b'\x00'
s.sendall(reply)
print(f'  SENT type 6 reply')

# Listen for 30 seconds, send S3 at t=10
def send_msg(msg):
    payload = json.dumps(msg, separators=(',', ':')).encode() + b'\x00'
    s.sendall(payload)
    print(f'  [t={time.time():.1f}] SENT {payload!r}')

def recv_loop(end_time, label=''):
    msgs = []
    while time.time() < end_time:
        try:
            data = s.recv(8192)
            if not data:
                print(f'  [t={time.time():.1f}] connection closed{(" - "+label) if label else ""}')
                return msgs
            for f in data.split(b'\x00'):
                if f.strip():
                    msgs.append(f)
                    print(f'  [t={time.time():.1f}] RECV: {f!r}')
        except socket.timeout:
            pass
    return msgs

# t=3: send our NODE_SYNC_REQUEST
time.sleep(3)
send_msg({'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID})
msgs = recv_loop(time.time() + 10, 'after-our-ns')
if not msgs:
    print('  no msgs, ending')
    s.close()
    sys.exit(0)

# Now we should be in the mesh, send TIME_SYNC
send_msg({'type': 4, 'dest': 0x517B4D63, 'from': NODE_ID, 'msg': {'type': 0}})
msgs = recv_loop(time.time() + 5, 'after-time-sync')

# S3 broadcast
send_msg({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps({'S': 3}, separators=(',', ':'))})
msgs = recv_loop(time.time() + 10, 'after-S3-bcast')

# S3 single
send_msg({'type': 9, 'dest': 0x517B4D63, 'from': NODE_ID, 'msg': json.dumps({'S': 3}, separators=(',', ':'))})
msgs = recv_loop(time.time() + 10, 'after-S3-single')

# M0 broadcast
send_msg({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps({'M': 0}, separators=(',', ':'))})
msgs = recv_loop(time.time() + 10, 'after-M0-bcast')

# M3 (Auto)
send_msg({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps({'M': 3}, separators=(',', ':'))})
msgs = recv_loop(time.time() + 10, 'after-M3-bcast')

# S1
send_msg({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps({'S': 1}, separators=(',', ':'))})
msgs = recv_loop(time.time() + 10, 'after-S1-bcast')

# Listen for device-originated messages for 30s
print('Long listen 30s...')
msgs = recv_loop(time.time() + 30, 'final-listen')

s.close()
print('done')
