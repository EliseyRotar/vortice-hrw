import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555
NODE_ID = 0x1234567D

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected as node 0x1234567D")

def send(obj):
    data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
    s.sendall(data)
    print(f"{time.strftime('%H:%M:%S')} SEND: {data!r}")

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
            print(f"{time.strftime('%H:%M:%S')} RECV: {m!r}")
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

tests = [
    ("S1", "SPEED 1 - fan should go to speed 1"),
    ("S2", "SPEED 2 - fan should go to speed 2"),
    ("S3", "SPEED 3 - fan should go to speed 3"),
    ("S4", "SPEED 4 - fan should go to speed 4"),
    ("S5", "SPEED 5 - fan should go to speed 5"),
    ("M0", "MODE 0 - mode LED should change"),
    ("M1", "MODE 1 - mode LED should change"),
    ("M2", "MODE 2 - mode LED should change"),
    ("M3", "MODE 3 - mode LED should change"),
]

for cmd, desc in tests:
    print(f"\n=== {desc} ===")
    send({"type": 8, "dest": 0, "from": NODE_ID, "msg": cmd + "\r"})
    maintain(10)

s.close()
print("done")
