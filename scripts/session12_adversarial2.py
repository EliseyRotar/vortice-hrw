#!/usr/bin/env python3
"""Compact test: continue from where we left off.
Tests 5-7: trusted nodeId, single-to-device, second-HRW impersonation, long listen."""
import socket, time, json, sys, os, random

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID in (0x517B4D63, 0x12345678, 0x12345750):
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
DEVICE_NODE_ID = 0x517B4D63
TRUSTED = 0x12345750
SECOND_HRW = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF

LOG_DIR = r"<PROJECT_DIR>\captures\session12-adversarial2"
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
    log(f"  SENT {label}")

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
        except socket.timeout:
            pass
    return msgs

log(f"=== Compact adversarial test 2: nodeId=0x{NODE_ID:08X} ===")
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(8)
s.connect((HOST, PORT))
log("Connected")

# Quick handshake
log("\n=== Handshake ===")
recv_all(s, time.time() + 10, 'phase 1')
send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
recv_all(s, time.time() + 5, 'after our NS')
send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
recv_all(s, time.time() + 8, 'time sync')

# Test 5: Trusted nodeId
log("\n=== Test 5: Trusted nodeId 0x12345750 (dashboard's) ===")
for cmd in ['S3', 'M0', '{"cmd":"S3"}', 'BOOST_ON', 'EVEN', 'ODD', 'MASTER', 'SLAVE']:
    send_json(s, {'type': 8, 'dest': 0, 'from': TRUSTED, 'msg': cmd}, f'trusted:{cmd}')
    time.sleep(0.3)
app = recv_all(s, time.time() + 5, 'after trusted')
log(f"  Test 5 result: {len(app)} app msgs")

# Test 6: SINGLE type 9 to device
log("\n=== Test 6: SINGLE to device ===")
for cmd in ['S3', 'M0', 'S5', 'M3', '{"cmd":"S3"}']:
    send_json(s, {'type': 9, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': cmd}, f'single:{cmd}')
    time.sleep(0.3)
app = recv_all(s, time.time() + 5, 'after single')
log(f"  Test 6 result: {len(app)} app msgs")

# Test 7: Second-HRW impersonation (faking as a real HRW unit)
log("\n=== Test 7: Second-HRW impersonation (from=fake_2nd_HRW) ===")
for cmd in ['S3', 'M0']:
    send_json(s, {'type': 9, 'dest': DEVICE_NODE_ID, 'from': SECOND_HRW, 'msg': cmd}, f'second_hrw:{cmd}')
    time.sleep(0.3)
app = recv_all(s, time.time() + 5, 'after second hrw')
log(f"  Test 7 result: {len(app)} app msgs")

# Test 8: Try connecting as a SECOND physical HRW, then send S/M
# This simulates a real second HRW joining the mesh
log("\n=== Test 8: Simulated second HRW joins, broadcasts S3 ===")
# Connect as a different nodeId
SECOND = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
s2 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s2.settimeout(5)
try:
    s2.connect((HOST, PORT))
    log("  Second HRW connected")
    def send_json2(sock, obj, label=''):
        payload = json.dumps(obj, separators=(',', ':')).encode() + b'\x00'
        sock.sendall(payload)
    def recv_all2(sock, end, label=''):
        msgs = []
        while time.time() < end:
            try:
                data = sock.recv(8192)
                if not data:
                    return msgs
                for f in data.split(b'\x00'):
                    if not f.strip():
                        continue
                    try:
                        j = json.loads(f)
                    except:
                        continue
                    t = j.get('type')
                    if t == 4:
                        msg = j.get('msg', {})
                        mt = msg.get('type') if isinstance(msg, dict) else None
                        if mt == 0:
                            send_json2(sock, {'type': 4, 'dest': j['from'], 'from': SECOND, 'msg': {'type': 1, 't0': 0}}, 'TR')
                        elif mt == 1:
                            send_json2(sock, {'type': 4, 'dest': j['from'], 'from': SECOND, 'msg': {'type': 2, 't0': 0, 't1': 0, 't2': 0}}, 'TRp')
                    elif t == 5:
                        send_json2(sock, {'nodeId': SECOND, 'type': 6, 'dest': j['from'], 'from': SECOND}, 'NR')
                    elif t in (8, 9):
                        msgs.append(j)
                        log(f"  SecondHRW APP: {j}")
                return msgs
            except socket.timeout:
                pass
        return msgs
    # Handshake for second
    recv_all2(s2, time.time() + 6, 'handshake')
    send_json2(s2, {'nodeId': SECOND, 'type': 5, 'dest': 0, 'from': SECOND}, 'OUR NS')
    recv_all2(s2, time.time() + 5, 'after our NS')
    send_json2(s2, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': SECOND, 'msg': {'type': 0}}, 'TSR')
    recv_all2(s2, time.time() + 6, 'time sync')
    # Now broadcast S3 as the second HRW
    log("  Second HRW sending S3 broadcast...")
    send_json2(s2, {'type': 8, 'dest': 0, 'from': SECOND, 'msg': 'S3\\r'}, 'S3 from 2nd')
    time.sleep(1)
    send_json2(s2, {'type': 8, 'dest': 0, 'from': SECOND, 'msg': 'M0\\r'}, 'M0 from 2nd')
    time.sleep(1)
    send_json2(s2, {'type': 8, 'dest': 0, 'from': SECOND, 'msg': 'S5\\r'}, 'S5 from 2nd')
    time.sleep(2)
    app2 = recv_all2(s2, time.time() + 5, 'after 2nd hrw')
    log(f"  Test 8 result (2nd HRW): {len(app2)} app msgs")
    s2.close()
except Exception as e:
    log(f"  Second HRW test failed: {e}")

# Test 9: Long listen
log("\n=== Test 9: Long listen 30s ===")
app = recv_all(s, time.time() + 30, 'long listen')
log(f"  Long listen: {len(app)} app msgs")
for a in app:
    log(f"    APP: {a}")

log("Done")
s.close()
LOG_FILE.close()
