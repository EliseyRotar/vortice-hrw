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

# type 3 broadcast with msg types (relayed to all nodes including device itself)
for mt in range(0, 12):
    msg = json.dumps({"nodeId": 1, "type": 3, "dest": 0, "from": 1, "msg": {"type": mt}}).encode() + b"\x00"
    exchange(msg, f"type3 broadcast msg.type={mt}")
    time.sleep(0.3)

# type 4 with dest=0 (broadcast data?)
for mt in range(0, 6):
    msg = json.dumps({"nodeId": 1, "type": 4, "dest": 0, "from": 1, "msg": {"type": mt}}).encode() + b"\x00"
    exchange(msg, f"type4 dest=0 msg.type={mt}")
    time.sleep(0.3)
