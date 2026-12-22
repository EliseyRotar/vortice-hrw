import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

def exchange(payload: bytes, label: str, wait: float = 4.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1.0)
    try:
        s.connect((HOST, PORT))
        print(f"--- {label} ---")
        s.sendall(payload)
        start = time.time()
        while time.time() - start < wait:
            try:
                d = s.recv(4096)
                if d:
                    print(f"[{time.time()-start:.1f}s] recv: {d!r}")
                else:
                    print("closed by peer")
                    break
            except socket.timeout:
                pass
    except Exception as e:
        print(f"ERROR: {e}")
    finally:
        s.close()

# type 3 broadcast with state-like msg fields
states = [
    {"type": 3, "speed": 1},
    {"type": 3, "speed": 5},
    {"type": 3, "mode": 1},
    {"type": 3, "power": 0},
    {"type": 3, "power": 1},
    {"type": 3, "boost": 1},
    {"type": 3, "night": 1},
    {"type": 3, "hum": 50},
    {"type": 3, "state": {"speed": 1}},
    {"type": 3, "status": {"speed": 1}},
    {"type": 3, "data": {"speed": 1}},
    {"type": 3, "value": 1},
    {"type": 3, "cmd": "speed"},
    {"type": 3, "cmd": "speed", "value": 1},
    {"type": 3, "speed": 1, "mode": 1, "power": 1},
]
for st in states:
    msg = json.dumps({"nodeId": 1, "type": 3, "dest": 0, "from": 1, "msg": st}).encode() + b"\x00"
    exchange(msg, f"type3 broadcast {json.dumps(st)}")
    time.sleep(0.3)
