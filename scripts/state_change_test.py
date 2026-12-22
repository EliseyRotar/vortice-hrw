import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected, baseline 120s...")

def send(obj):
    s.sendall(json.dumps(obj).encode() + b"\x00")

def recv_until(wait):
    end = time.time() + wait
    msgs = []
    while time.time() < end:
        try:
            d = s.recv(4096)
            if d:
                for m in d.split(b"\x00"):
                    if m.strip():
                        msgs.append(json.loads(m))
            else:
                return msgs, True
        except socket.timeout:
            pass
    return msgs, False

start = time.time()
baseline = []
while time.time() - start < 120:
    msgs, closed = recv_until(1)
    for m in msgs:
        t = time.time() - start
        baseline.append((t, m))
        print(f"[{t:6.1f}s] recv: {json.dumps(m)}")
        if m.get("type") == 5:
            send({"nodeId": 1, "type": 6, "dest": m.get("from", 0), "from": 1})
        elif m.get("type") == 4 and m.get("msg", {}).get("type") == 0:
            send({"nodeId": 1, "type": 4, "dest": m.get("from", 0), "from": 1, "msg": {"type": 1, "t0": int(time.time() * 1000000) % (2**32)}})
    if closed:
        print("closed during baseline")
        break

print("sending state broadcast speed=5...")
send({"nodeId": 2, "type": 3, "dest": 0, "from": 2, "msg": {"type": 3, "speed": 5}})

print("observing 120s after broadcast...")
start2 = time.time()
while time.time() - start2 < 120:
    msgs, closed = recv_until(1)
    for m in msgs:
        t = time.time() - start2
        print(f"[{t:6.1f}s] recv: {json.dumps(m)}")
        if m.get("type") == 5:
            send({"nodeId": 1, "type": 6, "dest": m.get("from", 0), "from": 1})
        elif m.get("type") == 4 and m.get("msg", {}).get("type") == 0:
            send({"nodeId": 1, "type": 4, "dest": m.get("from", 0), "from": 1, "msg": {"type": 1, "t0": int(time.time() * 1000000) % (2**32)}})
    if closed:
        print("closed after broadcast")
        break

s.close()
print("done")
