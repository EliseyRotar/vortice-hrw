#!/usr/bin/env python3
"""Full handshake test: read device's NODE_SYNC, reply, then send our sync, then S/M."""
import socket, time, json, sys

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = 0x12345678
DEVICE_NODE_ID = 0x517B4D63

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
s.connect((HOST, PORT))
print('connected, waiting for device NODE_SYNC...')

# Wait for device's NODE_SYNC_REQUEST
device_ns = None
deadline = time.time() + 15
while time.time() < deadline:
    try:
        data = s.recv(8192)
        if not data:
            print('connection closed by device before send')
            sys.exit(1)
        # parse first frame
        for f in data.split(b'\x00'):
            if not f.strip():
                continue
            try:
                j = json.loads(f)
                if j.get('type') == 5:
                    device_ns = j
                    print(f'  RECV device NODE_SYNC: {j!r}')
                    break
            except Exception:
                pass
        if device_ns:
            break
    except socket.timeout:
        print('  recv timeout, retrying...')

if not device_ns:
    print('  never got NODE_SYNC from device')
    sys.exit(1)

# Reply to device with NODE_SYNC_REPLY (type 6)
reply = json.dumps({
    'nodeId': NODE_ID,
    'type': 6,
    'dest': device_ns['from'],
    'from': NODE_ID,
}, separators=(',', ':')).encode() + b'\x00'
s.sendall(reply)
print(f'SENT reply: {reply!r}')

# Now send OUR NODE_SYNC_REQUEST
our_ns = json.dumps({
    'nodeId': NODE_ID,
    'type': 5,
    'dest': 0,
    'from': NODE_ID,
}, separators=(',', ':')).encode() + b'\x00'
s.sendall(our_ns)
print(f'SENT our ns: {our_ns!r}')

# Wait for reply
time.sleep(3)
try:
    data = s.recv(8192)
    print(f'RECV after our ns: {data!r}')
except socket.timeout:
    print('no recv after our ns')

# Send TIME_SYNC_REQUEST
ts = json.dumps({'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': {'type': 0}}, separators=(',', ':')).encode() + b'\x00'
s.sendall(ts)
print(f'SENT ts: {ts!r}')

# Wait for time sync reply
time.sleep(3)
try:
    data = s.recv(8192)
    print(f'RECV after ts: {data!r}')
    # If we got time request, reply to it
    for f in data.split(b'\x00'):
        if not f.strip():
            continue
        try:
            j = json.loads(f)
            if j.get('type') == 4 and j.get('msg', {}).get('type') == 1:
                # TIME_REQUEST - need to reply with t1
                t0 = j['msg']['t0']
                tr = json.dumps({
                    'type': 4, 'dest': j['from'], 'from': NODE_ID,
                    'msg': {'type': 2, 't0': t0, 't1': int(time.time() * 1_000_000), 't2': int(time.time() * 1_000_000)},
                }, separators=(',', ':')).encode() + b'\x00'
                s.sendall(tr)
                print(f'SENT time reply: {tr!r}')
        except Exception as e:
            print(f'  parse err: {e}')
except socket.timeout:
    print('no time sync response')

time.sleep(2)

# NOW try S3 broadcast
s3 = json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps({'S': 3}, separators=(',', ':'))}, separators=(',', ':')).encode() + b'\x00'
s.sendall(s3)
print(f'SENT S3 bcast: {s3!r}')
time.sleep(3)
try:
    data = s.recv(8192)
    print(f'RECV after S3: {data!r}')
except socket.timeout:
    print('no S3 response')

# Try S3 single
s3s = json.dumps({'type': 9, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': json.dumps({'S': 3}, separators=(',', ':'))}, separators=(',', ':')).encode() + b'\x00'
s.sendall(s3s)
print(f'SENT S3 single: {s3s!r}')
time.sleep(3)
try:
    data = s.recv(8192)
    print(f'RECV after S3 single: {data!r}')
except socket.timeout:
    print('no S3 single response')

# Long listen for device-originated
print('Long listen (20s)...')
for i in range(4):
    time.sleep(5)
    try:
        data = s.recv(8192)
        if data:
            print(f'  [{i*5}s] RECV: {data!r}')
    except socket.timeout:
        pass

s.close()
print('done')
