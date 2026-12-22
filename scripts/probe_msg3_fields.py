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

# msg.type 3 with various field names
for fields in [
    {"speed": 1}, {"speed": 2}, {"speed": 3}, {"speed": 4}, {"speed": 5},
    {"vel": 1}, {"velocita": 1},
    {"mode": 0}, {"mode": 1}, {"mode": 2}, {"mode": 3}, {"mode": 4},
    {"power": 0}, {"power": 1}, {"on": 0}, {"on": 1},
    {"boost": 1}, {"night": 1}, {"hum": 50}, {"humidity": 50},
    {"state": 1}, {"cmd": 1}, {"value": 1}, {"data": 1},
    {"fan": 1}, {"speed": 1, "mode": 1},
]:
    msg = json.dumps({"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": dict({"type": 3}, **fields)}).encode() + b"\x00"
    exchange(msg, f"msg3 {json.dumps(fields)}")
    time.sleep(0.3)
