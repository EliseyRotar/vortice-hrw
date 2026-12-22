#!/usr/bin/env python3
"""Blinded single-step sender: picks ONE random S/M command, sends it app-style,
prints NOTHING to stdout/stderr (silent by contract), records truth to
captures/session18_blind/truth.log. Exit code 0 = sent + listened, 1 = failed
(failure also recorded in truth.log with 'NOSEND').

Usage: python session18_blind_step.py          # one blind step
       python session18_blind_step.py --show   # print truth file (post-test only)
"""
import socket, time, json, random, sys, os

HOST, PORT = '10.77.99.1', 5555
TRUTH = r"<PROJECT_DIR>\captures\session18_blind\truth.log"
POOL = ['S1', 'S2', 'S3', 'S4', 'S5', 'M0', 'M1', 'M2', 'M3']

def tlog(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(TRUTH, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")

def frame(obj):
    return json.dumps(obj, separators=(',', ':')).encode() + b'\x00'

if '--show' in sys.argv:
    try:
        with open(TRUTH, encoding='utf-8') as f:
            sys.stdout.write(f.read())
    except FileNotFoundError:
        print("(no truth.log yet)")
    sys.exit(0)

NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID in (0x517B4D63, 0x12345678):
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF

cmd = random.choice(POOL)

try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(10)
    connected = False
    for _ in range(20):
        try:
            s.connect((HOST, PORT))
            connected = True
            break
        except Exception:
            time.sleep(6)
    if not connected:
        raise OSError("connect retries exhausted")

    def drain(seconds):
        end = time.time() + seconds
        s.settimeout(0.5)
        while time.time() < end:
            try:
                data = s.recv(8192)
                if not data:
                    return
                for f in data.split(b'\x00'):
                    if not f.strip():
                        continue
                    try:
                        j = json.loads(f)
                    except Exception:
                        continue
                    t = j.get('type')
                    if t in (8, 9):
                        tlog(f"APPRX {j}")
                    elif t == 4 and isinstance(j.get('msg'), dict) and j['msg'].get('type') == 0:
                        s.sendall(frame({'type': 4, 'dest': j['from'], 'from': NODE_ID,
                                         'msg': {'type': 1, 't0': int(time.monotonic() * 1_000_000) & 0xFFFFFFFF}}))
                    elif t == 5:
                        s.sendall(frame({'nodeId': NODE_ID, 'type': 6, 'dest': j['from'], 'from': NODE_ID}))
            except socket.timeout:
                pass

    drain(3)
    s.sendall(frame({'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}))
    drain(2)
    s.sendall(frame({'type': 4, 'dest': 0x517B4D63, 'from': NODE_ID, 'msg': {'type': 0}}))
    drain(3)
    s.sendall(frame({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': f'{cmd}\\r'}))
    sent_at = time.strftime("%H:%M:%S")
    drain(15)
    s.close()
    tlog(f"SENT cmd={cmd} sent_at={sent_at} nodeId=0x{NODE_ID:08X} result=ok")
    sys.exit(0)
except Exception as e:
    tlog(f"NOSEND cmd={cmd} nodeId=0x{NODE_ID:08X} error={type(e).__name__}:{e}")
    sys.exit(1)
