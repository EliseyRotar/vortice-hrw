#!/usr/bin/env python3
"""
Test if Vortice firmware handles type 7 CONTROL (deprecated in painlessMesh).
Even though painlessMesh v1.4.2 marks type 7 as deprecated, Vortice firmware
might have implemented it as a vendor extension.
"""
import socket, time, json, sys, os, random

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID == 0x517B4D63 or NODE_ID == 0x12345678:
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
DEVICE_NODE_ID = 0x517B4D63

LOG_DIR = r"<PROJECT_DIR>\captures\session10-type7-test"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = open(os.path.join(LOG_DIR, f"type7-test.log"), "w", encoding="utf-8")

def log(msg):
    ts = time.strftime("%H:%M:%S.") + f"{int(time.time()*1000)%1000:03d}"
    line = f"[{ts}] {msg}"
    print(line)
    LOG_FILE.write(line + "\n")
    LOG_FILE.flush()

def send_json(s, obj, label=''):
    payload = json.dumps(obj, separators=(',', ':')).encode() + b'\x00'
    s.sendall(payload)
    log(f"  SENT {label} {payload.hex()}")

def recv_loop(s, end, label=''):
    app = []
    hs = []
    while time.time() < end:
        try:
            data = s.recv(8192)
            if not data:
                log(f"  CONN CLOSED during {label}")
                return app, hs, False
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
                        nt = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 1, 't0': nt}}, 'TIME_REQ')
                    elif mt == 1:
                        nt1 = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        nt2 = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 2, 't0': msg.get('t0', 0), 't1': nt1, 't2': nt2}}, 'TIME_REPLY')
                elif t == 5:
                    send_json(s, {'nodeId': NODE_ID, 'type': 6, 'dest': j['from'], 'from': NODE_ID}, 'NS_REPLY')
                    hs.append(j)
                    log(f"  RECV type5 subs={j.get('subs')}")
                elif t == 6:
                    hs.append(j)
                    log(f"  RECV type6 subs={j.get('subs')}")
                elif t in (8, 9):
                    app.append(j)
                    log(f"  *** APP: {j}")
                elif t == 7:
                    log(f"  *** TYPE 7 CONTROL: {j}")
                    app.append(j)
                elif t == 3:
                    log(f"  *** TYPE 3 TIME_DELAY: {j}")
                else:
                    log(f"  RECV type={t}: {j}")
        except socket.timeout:
            pass
    return app, hs, True

log(f"=== Type 7 CONTROL test: nodeId=0x{NODE_ID:08X} ===")
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
s.connect((HOST, PORT))
log("Connected")

app, hs, alive = recv_loop(s, time.time() + 12, 'phase 1')
if not alive:
    s.close()
    sys.exit(1)

send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
app, hs, alive = recv_loop(s, time.time() + 8, 'after our NS')
if not alive:
    s.close()
    sys.exit(1)

# Time sync
send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
app, hs, alive = recv_loop(s, time.time() + 8, 'time sync')
if not alive:
    s.close()
    sys.exit(1)

# Test 1: type 7 with various payloads
log("\n=== Test 1: type 7 CONTROL with various payloads ===")
for payload in [
    'RESTART',
    'RESET',
    'OTA',
    'UPDATE',
    'CONFIG',
    'STATUS',
    'PING',
    'S3',  # As if it were S/M in a control packet
    'M0',
    '{"cmd":"restart"}',
    '{"cmd":"status"}',
    '{"cmd":"config"}',
    'A',  # single char
    '',
    'A' * 256,  # long
]:
    send_json(s, {'type': 7, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': payload}, f'type7:{payload[:30]}')
    time.sleep(0.5)

# Listen
app, hs, alive = recv_loop(s, time.time() + 15, 'after type 7')
log(f"  After type 7: {len(app)} app msgs")
for a in app:
    log(f"    {a}")

# Test 2: type 7 broadcast
log("\n=== Test 2: type 7 broadcast ===")
send_json(s, {'type': 7, 'dest': 0, 'from': NODE_ID, 'msg': 'RESTART'}, 'type7 bcast RESTART')
app, hs, alive = recv_loop(s, time.time() + 10, 'after type 7 bcast')
log(f"  After bcast: {len(app)} app msgs")

# Test 3: Send type 7 expecting it to return state
log("\n=== Test 3: type 7 with expected state query ===")
for payload in ['{"query":"state"}', '{"get":"all"}', 'STATE', 'GET_STATE', 'STATUS']:
    send_json(s, {'type': 7, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': payload}, f'type7:{payload[:30]}')
    time.sleep(0.3)
app, hs, alive = recv_loop(s, time.time() + 10, 'after state queries')
log(f"  After queries: {len(app)} app msgs")
for a in app:
    log(f"    {a}")

# Test 4: Long listen
log("\n=== Test 4: Long listen 30s ===")
app, hs, alive = recv_loop(s, time.time() + 30, 'long listen')
log(f"  Long listen: {len(app)} app msgs")
for a in app:
    log(f"    APP: {a}")

log("Done")
s.close()
LOG_FILE.close()
