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

# msg.type 3 with "cmd" string values
for cmd in ["speed", "mode", "power", "boost", "night", "hum", "filter", "status", "state", "get", "set", "on", "off", "sync", "time", "cycle", "phase", "dir", "extract", "intake", "recovery", "auto"]:
    msg = json.dumps({"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "cmd": cmd}}).encode() + b"\x00"
    exchange(msg, f"msg3 cmd={cmd}")
    time.sleep(0.3)
