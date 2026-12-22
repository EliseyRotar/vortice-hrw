import socket
import json
import time
import os
import sys

HOST = "10.77.99.1"
PORT = 5555
NODE_ID = 0x12345678
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "captures", "physical-test")

os.makedirs(LOG_DIR, exist_ok=True)
logfile = open(os.path.join(LOG_DIR, "physical_test.log"), "a", buffering=1)

def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    logfile.write(line + "\n")

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
log(f"connected as node 0x{NODE_ID:08X}, logging all traffic")

def send(obj):
    data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
    s.sendall(data)
    log(f"SEND: {data!r}")

def recv_until(wait):
    end = time.time() + wait
    msgs = []
    while time.time() < end:
        try:
            d = s.recv(4096)
            if d:
                for m in d.split(b"\x00"):
                    if m.strip():
                        msgs.append(m)
            else:
                return msgs, True
        except socket.timeout:
            pass
    return msgs, False

def maintain(wait):
    end = time.time() + wait
    while time.time() < end:
        msgs, closed = recv_until(1)
        for m in msgs:
            log(f"RECV: {m!r}")
            j = json.loads(m)
            if j.get("type") == 5:
                send({"nodeId": NODE_ID, "type": 6, "dest": j.get("from", 0), "from": NODE_ID})
            elif j.get("type") == 4 and j.get("msg", {}).get("type") == 0:
                send({"type": 4, "dest": j.get("from", 0), "from": NODE_ID, "msg": {"type": 1, "t0": int(time.monotonic() * 1000000) % (2**32)}})
        if closed:
            return False
    return True

# register
send({"nodeId": NODE_ID, "type": 5, "dest": 0, "from": NODE_ID})
maintain(3)

log("=== BASELINE 60s ===")
maintain(60)

log("=== READY FOR PHYSICAL ACTIONS ===")
log("=== Press buttons on the Vortice now. Each action will be logged. ===")
log("=== This session runs 30 minutes total. ===")

start = time.time()
while time.time() - start < 1800:
    if not maintain(5):
        log("connection lost, reconnecting...")
        try:
            s.close()
        except OSError:
            pass
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1.0)
        s.connect((HOST, PORT))
        send({"nodeId": NODE_ID, "type": 5, "dest": 0, "from": NODE_ID})
        maintain(3)

log("=== SESSION END ===")
s.close()
logfile.close()
