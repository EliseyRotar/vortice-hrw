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

# Italian field names in msg.type 3
fields_list = [
    {"type": 3, "velocita": 1},
    {"type": 3, "velocita": 2},
    {"type": 3, "velocita": 3},
    {"type": 3, "velocita": 4},
    {"type": 3, "velocita": 5},
    {"type": 3, "modalita": 0},
    {"type": 3, "modalita": 1},
    {"type": 3, "modalita": 2},
    {"type": 3, "modalita": 3},
    {"type": 3, "modalita": 4},
    {"type": 3, "accensione": 1},
    {"type": 3, "spegnimento": 1},
    {"type": 3, "umidita": 50},
    {"type": 3, "umidita": 65},
    {"type": 3, "umidita": 80},
    {"type": 3, "notte": 1},
    {"type": 3, "filtro": 1},
    {"type": 3, "estrazione": 1},
    {"type": 3, "immissione": 1},
    {"type": 3, "recupero": 1},
    {"type": 3, "automatico": 1},
]
for f in fields_list:
    msg = json.dumps({"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": f}).encode() + b"\x00"
    exchange(msg, f"msg {json.dumps(f)}")
    time.sleep(0.3)
