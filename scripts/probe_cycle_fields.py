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

# msg.type 3 with cycle/phase/direction fields
fields_list = [
    {"type": 3, "cycle": 1},
    {"type": 3, "cycle": 0},
    {"type": 3, "phase": 1},
    {"type": 3, "phase": 0},
    {"type": 3, "dir": 1},
    {"type": 3, "dir": 0},
    {"type": 3, "direction": 1},
    {"type": 3, "direction": 0},
    {"type": 3, "extract": 1},
    {"type": 3, "intake": 1},
    {"type": 3, "extraction": 1},
    {"type": 3, "immisione": 1},
    {"type": 3, "estrazione": 1},
    {"type": 3, "recupero": 1},
    {"type": 3, "recovery": 1},
    {"type": 3, "auto": 1},
    {"type": 3, "night": 1},
    {"type": 3, "notte": 1},
    {"type": 3, "boost": 1},
    {"type": 3, "velocita": 1},
    {"type": 3, "velocita": 5},
    {"type": 3, "modalita": 1},
    {"type": 3, "funzione": 1},
    {"type": 3, "on": 1},
    {"type": 3, "off": 1},
    {"type": 3, "standby": 1},
    {"type": 3, "filter": 1},
    {"type": 3, "filtro": 1},
    {"type": 3, "hum": 50},
    {"type": 3, "umidita": 50},
    {"type": 3, "temp": 20},
    {"type": 3, "temperatura": 20},
]
for f in fields_list:
    msg = json.dumps({"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": f}).encode() + b"\x00"
    exchange(msg, f"msg {json.dumps(f)}")
    time.sleep(0.3)
