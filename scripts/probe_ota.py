import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555
NODE_ID = 0x1234567A

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected as node 0x1234567A")

def send(obj):
    data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
    s.sendall(data)
    print(f"SEND: {data!r}")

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
            print(f"RECV: {m!r}")
            j = json.loads(m)
            if j.get("type") == 5:
                send({"nodeId": NODE_ID, "type": 6, "dest": j.get("from", 0), "from": NODE_ID})
            elif j.get("type") == 4 and j.get("msg", {}).get("type") == 0:
                send({"type": 4, "dest": j.get("from", 0), "from": NODE_ID, "msg": {"type": 1, "t0": int(time.monotonic() * 1000000) % (2**32)}})
        if closed:
            return False
    return True

send({"nodeId": NODE_ID, "type": 5, "dest": 0, "from": NODE_ID})
maintain(3)

# OTA Announce (type 10) - broadcast
print("\n--- OTA type 10 Announce ---")
send({"type": 10, "dest": 0, "from": NODE_ID, "md5": "d41d8cd98f00b204e9800998ecf8427e", "hardware": "ESP32", "role": "", "noPart": 1})
maintain(5)

# OTA DataRequest (type 11) - single
print("\n--- OTA type 11 DataRequest ---")
send({"type": 11, "dest": 1367035235, "from": NODE_ID, "md5": "d41d8cd98f00b204e9800998ecf8427e", "hardware": "ESP32", "role": "", "noPart": 1, "partNo": 0})
maintain(5)

# OTA Data (type 12) - single
print("\n--- OTA type 12 Data ---")
send({"type": 12, "dest": 1367035235, "from": NODE_ID, "md5": "d41d8cd98f00b204e9800998ecf8427e", "hardware": "ESP32", "role": "", "noPart": 1, "partNo": 0, "data": "AA=="})
maintain(5)

s.close()
print("done")
