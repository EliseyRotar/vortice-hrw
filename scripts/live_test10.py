#!/usr/bin/env python3
"""Full painlessMesh handshake: complete TIME_SYNC (4 round trips)."""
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

# Local time tracking
def node_time():
    return int(time.monotonic() * 1_000_000) & 0xFFFFFFFF

TIME_OFFSET = 0  # we'll accumulate

def adjust_offset(t0, t1, t2, t3):
    global TIME_OFFSET
    # Standard NTP-ish: ((t1-t0) + (t2-t3)) / 2
    offset = ((t1 - t0) // 2) + ((t2 - t3) // 2)
    if 4 < offset < 500_000:
        offset = offset // 4
    TIME_OFFSET += offset
    print(f'  [time sync] added {offset}us, total {TIME_OFFSET}us')

def send_json(obj, label=''):
    payload = json.dumps(obj, separators=(',', ':')).encode() + b'\x00'
    s.sendall(payload)
    print(f'  [t={time.time():.1f}] SENT {label}: {payload!r}')

def handle_device_messages(end_time, label=''):
    """Read all incoming until end_time, respond to handshake, count app msgs."""
    app_msgs = []
    handshake_msgs = []
    while time.time() < end_time:
        try:
            data = s.recv(8192)
            if not data:
                print(f'  [t={time.time():.1f}] connection closed (during {label})')
                return app_msgs, handshake_msgs, False
            for f in data.split(b'\x00'):
                if not f.strip():
                    continue
                try:
                    j = json.loads(f)
                except Exception as e:
                    print(f'  [parse err] {e}: {f!r}')
                    continue
                t = j.get('type')
                # Respond to type 4 time sync
                if t == 4:
                    msg = j.get('msg', {})
                    mt = msg.get('type')
                    if mt == 0:  # TIME_SYNC_REQUEST - we should send TIME_REQUEST
                        # We are the higher nodeId, so we initiate
                        send_json({'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 1, 't0': node_time() + TIME_OFFSET}}, 'TIME_REQUEST to device')
                    elif mt == 1:  # TIME_REQUEST - reply with TIME_REPLY
                        t0 = msg.get('t0', 0)
                        send_json({'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 2, 't0': t0, 't1': node_time() + TIME_OFFSET, 't2': node_time() + TIME_OFFSET}}, 'TIME_REPLY to device')
                        # The device will compute our offset from t0, t1, t2, t3
                    else:
                        pass
                elif t == 6:  # NODE_SYNC_REPLY
                    handshake_msgs.append(j)
                    print(f'  [t={time.time():.1f}] RECV NS_REPLY: {j!r}')
                elif t == 5:  # NODE_SYNC_REQUEST - reply
                    send_json({'nodeId': NODE_ID, 'type': 6, 'dest': j['from'], 'from': NODE_ID}, 'NS_REPLY')
                elif t in (8, 9):  # BROADCAST or SINGLE
                    app_msgs.append(j)
                    print(f'  [t={time.time():.1f}] RECV APP MSG: {j!r}')
                else:
                    print(f'  [t={time.time():.1f}] RECV type={t}: {j!r}')
        except socket.timeout:
            pass
    return app_msgs, handshake_msgs, True

# Step 1: Wait for device's NODE_SYNC
print('\n=== Step 1: Wait for device NS ===')
app, hn, ok = handle_device_messages(time.time() + 10, 'wait device NS')
if not ok:
    print('connection lost')
    sys.exit(1)
print(f'  got {len(hn)} handshake msgs, {len(app)} app msgs')

# Step 2: Send OUR NODE_SYNC (we are new)
print('\n=== Step 2: Send our NS ===')
send_json({'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
app, hn, ok = handle_device_messages(time.time() + 8, 'after our NS')
if not ok:
    sys.exit(1)
print(f'  got {len(hn)} handshake msgs, {len(app)} app msgs')

# Step 3: Send TIME_SYNC_REQUEST
print('\n=== Step 3: Send TIME_SYNC_REQUEST ===')
send_json({'type': 4, 'dest': 0x517B4D63, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
app, hn, ok = handle_device_messages(time.time() + 15, 'time sync round 1')
if not ok:
    sys.exit(1)
print(f'  got {len(hn)} handshake msgs, {len(app)} app msgs')

# Step 4: Now mesh is fully synced. Try S3
print('\n=== Step 4: Send S3 broadcast ===')
send_json({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'S3\\r'}, 'S3 bcast')
app, hn, ok = handle_device_messages(time.time() + 10, 'after S3 bcast')
if not ok:
    sys.exit(1)
print(f'  got {len(hn)} handshake msgs, {len(app)} app msgs')

# Step 5: Send M0
print('\n=== Step 5: Send M0 broadcast ===')
send_json({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'M0\\r'}, 'M0 bcast')
app, hn, ok = handle_device_messages(time.time() + 10, 'after M0 bcast')
if not ok:
    sys.exit(1)
print(f'  got {len(hn)} handshake msgs, {len(app)} app msgs')

# Step 6: Send S1
print('\n=== Step 6: Send S1 broadcast ===')
send_json({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'S1\\r'}, 'S1 bcast')
app, hn, ok = handle_device_messages(time.time() + 10, 'after S1 bcast')
if not ok:
    sys.exit(1)
print(f'  got {len(hn)} handshake msgs, {len(app)} app msgs')

# Step 7: Long listen
print('\n=== Step 7: Long listen 30s ===')
app, hn, ok = handle_device_messages(time.time() + 30, 'long listen')
print(f'  got {len(hn)} handshake msgs, {len(app)} app msgs')

s.close()
print('done')
