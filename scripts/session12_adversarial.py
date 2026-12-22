#!/usr/bin/env python3
"""Final adversarial test:
- Send JSON-wrapped broadcasts mimicking namedMesh pattern
- Try every plausible Vortice-specific JSON
- Try binary/control chars in msg
- Try S/M as JSON nested object

All with full handshake.
"""
import socket, time, json, sys, os, random

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID in (0x517B4D63, 0x12345678):
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
DEVICE_NODE_ID = 0x517B4D63

LOG_DIR = r"<PROJECT_DIR>\captures\session12-adversarial"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = open(os.path.join(LOG_DIR, f"node-{NODE_ID:08X}.log"), "w", encoding="utf-8")

def log(msg):
    ts = time.strftime("%H:%M:%S.") + f"{int(time.time()*1000)%1000:03d}"
    line = f"[{ts}] {msg}"
    print(line)
    LOG_FILE.write(line + "\n")
    LOG_FILE.flush()

def send_json(s, obj, label=''):
    payload = json.dumps(obj, separators=(',', ':')).encode() + b'\x00'
    s.sendall(payload)
    log(f"  SENT {label} ({len(payload)} bytes)")

def recv_all(s, end, label=''):
    msgs = []
    while time.time() < end:
        try:
            data = s.recv(8192)
            if not data:
                log(f"  CONN CLOSED ({label})")
                return msgs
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
                    mt = msg.get('type') if isinstance(msg, dict) else None
                    if mt == 0:
                        nt = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 1, 't0': nt}}, 'TIME_REQ')
                    elif mt == 1:
                        nt = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 2, 't0': msg.get('t0', 0), 't1': nt, 't2': nt}}, 'TIME_REPLY')
                elif t == 5:
                    send_json(s, {'nodeId': NODE_ID, 'type': 6, 'dest': j['from'], 'from': NODE_ID}, 'NS_REPLY')
                elif t in (8, 9):
                    msgs.append(j)
                    log(f"  *** APP: {j}")
                else:
                    log(f"  RECV type={t}: {j}")
        except socket.timeout:
            pass
    return msgs

log(f"=== Adversarial test: nodeId=0x{NODE_ID:08X} ===")
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
s.connect((HOST, PORT))
log("Connected")

# Handshake
log("\n=== Phase 1: Handshake ===")
recv_all(s, time.time() + 12, 'phase 1')
send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
recv_all(s, time.time() + 8, 'after our NS')
send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
recv_all(s, time.time() + 10, 'time sync')

# Stabilize
log("\n=== Phase 2: Stabilize 3s ===")
recv_all(s, time.time() + 3, 'stabilize')

# Test 1: JSON object msg mimicking namedMesh
log("\n=== Test 1: JSON msg namedMesh-style ===")
test_msgs = [
    '{"topic":"nameBroadCast","name":"VorticeHRW"}',
    '{"topic":"command","cmd":"set_speed","value":3}',
    '{"topic":"status","state":{"speed":3,"mode":0,"rh":65}}',
    '{"topic":"sensor","type":"humidity","value":65.2}',
    '{"topic":"sensor","type":"temperature","value":22.5}',
    '{"topic":"sensor","type":"light","value":850}',
    '{"topic":"filter","days_remaining":180}',
    '{"topic":"firmware","version":"1.2.3"}',
    '{"topic":"master","state":"master","id":"517B4D63"}',
    '{"topic":"slave","state":"slave","id":"517B4D63"}',
    '{"topic":"even","state":"even"}',
    '{"topic":"odd","state":"odd"}',
    '{"topic":"ssid","value":"VOR_517B4D63"}',
    '{"topic":"auto_night","state":"on"}',
    '{"topic":"auto_hr","threshold":75}',
    '{"topic":"timed_boost","state":"on","remaining":1500}',
]
for tm in test_msgs:
    # Send as broadcast type 8
    send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': tm}, f'json-bcast:{tm[:40]}')
    time.sleep(0.3)
# Wait and check
app = recv_all(s, time.time() + 5, 'after json test')
log(f"  Test 1 result: {len(app)} app msgs")

# Test 2: S/M as JSON nested object
log("\n=== Test 2: S/M as JSON object ===")
test2 = [
    {"type": "speed", "value": 3},
    {"type": "mode", "value": 0},
    {"cmd": "S3"},
    {"cmd": "M0"},
    {"S": 3, "M": 0},
    {"speed": 3},
    {"mode": 0},
]
for tm in test2:
    send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': json.dumps(tm)}, f'json-nested:{str(tm)[:40]}')
    time.sleep(0.3)
app = recv_all(s, time.time() + 5, 'after nested json')
log(f"  Test 2 result: {len(app)} app msgs")

# Test 3: Binary content in msg
log("\n=== Test 3: Binary content in msg ===")
binary_tests = [
    bytes([0x53, 0x33, 0x0d]),  # S3\r in raw bytes
    bytes([0xFF, 0xFE, 0xFD, 0x00, 0x01]),  # random
    bytes([0x7b, 0x22, 0x53, 0x22, 0x3a, 0x33, 0x7d]),  # {"S":3}
    b'S3' + bytes([0x00] * 50),  # S3 + nulls
    b'X' * 256,  # 256 X's
    bytes(range(256)),  # all bytes
]
for bt in binary_tests:
    # Use raw send
    payload = b'{"type":8,"dest":0,"from":' + str(NODE_ID).encode() + b',"msg":' + json.dumps(bt.decode('latin-1')).encode() + b'}\x00'
    s.sendall(payload)
    log(f"  SENT binary ({len(bt)} bytes): {bt[:20].hex()}...")
    time.sleep(0.3)
app = recv_all(s, time.time() + 5, 'after binary')
log(f"  Test 3 result: {len(app)} app msgs")

# Test 4: Try with from=DEVICE_ID (impersonation of device sending commands)
log("\n=== Test 4: Impersonation commands (from=DEVICE_ID) ===")
for cmd in ['S3', 'M0', '{"cmd":"S3"}']:
    payload = b'{"type":8,"dest":0,"from":' + str(DEVICE_NODE_ID).encode() + b',"msg":' + json.dumps(cmd).encode() + b'}\x00'
    s.sendall(payload)
    log(f"  SENT impersonation: {cmd}")
    time.sleep(0.5)
app = recv_all(s, time.time() + 5, 'after impersonation')
log(f"  Test 4 result: {len(app)} app msgs")

# Test 5: Try with from=trusted 0x12345678 (the original nodeId)
log("\n=== Test 5: Trusted nodeId 0x12345678 ===")
# But that nodeId may be taken. Use a different trusted-looking one
TRUSTED = 0x12345750  # dashboard's nodeId
for cmd in ['S3', 'M0', '{"cmd":"S3"}', 'BOOST_ON', 'EVEN', 'ODD']:
    send_json(s, {'type': 8, 'dest': 0, 'from': TRUSTED, 'msg': cmd}, f'trusted:{cmd}')
    time.sleep(0.3)
app = recv_all(s, time.time() + 5, 'after trusted')
log(f"  Test 5 result: {len(app)} app msgs")

# Test 6: Maybe control needs a specific dest? Try with dest=DEVICE_ID
log("\n=== Test 6: dest=DEVICE_ID (SINGLE) with S/M ===")
for cmd in ['S3', 'M0', 'S5', 'M3', '{"cmd":"S3"}']:
    send_json(s, {'type': 9, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': cmd}, f'single-to-device:{cmd}')
    time.sleep(0.3)
app = recv_all(s, time.time() + 5, 'after single')
log(f"  Test 6 result: {len(app)} app msgs")

# Test 7: Maybe the device needs a different src? Try dest=DEVICE_ID and from=other
log("\n=== Test 7: dest=DEVICE_ID with S/M as second HRW ===")
SECOND_HRW = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while SECOND_HRW in (0x517B4D63, NODE_ID, 0x12345678, 0x12345750):
    SECOND_HRW = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
for cmd in ['S3', 'M0']:
    send_json(s, {'type': 9, 'dest': DEVICE_NODE_ID, 'from': SECOND_HRW, 'msg': cmd}, f'second-hrw:{cmd}')
    time.sleep(0.3)
app = recv_all(s, time.time() + 5, 'after second hrw')
log(f"  Test 7 result: {len(app)} app msgs")

# Long listen
log("\n=== Long listen 30s ===")
app = recv_all(s, time.time() + 30, 'long listen')
log(f"  Long listen: {len(app)} app msgs")
for a in app:
    log(f"    APP: {a}")

log("Done")
s.close()
LOG_FILE.close()
