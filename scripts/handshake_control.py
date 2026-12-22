import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected, doing full handshake then control probes...")
start = time.time()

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

# wait for heartbeat
msgs, closed = recv_until(15)
for m in msgs:
    print(f"recv: {json.dumps(m)}")
    if m.get("type") == 5:
        send({"nodeId": 1, "type": 6, "dest": m.get("from", 0), "from": 1})
        print("sent ack")

# wait for time sync request
msgs, closed = recv_until(15)
for m in msgs:
    print(f"recv: {json.dumps(m)}")
    if m.get("type") == 4 and m.get("msg", {}).get("type") == 0:
        send({"nodeId": 1, "type": 4, "dest": m.get("from", 0), "from": 1, "msg": {"type": 1, "t0": int(time.time() * 1000000) % (2**32)}})
        print("sent time response")

msgs, closed = recv_until(5)
for m in msgs:
    print(f"recv: {json.dumps(m)}")

# now try control messages
controls = [
    {"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "speed": 1}},
    {"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "speed": 2}},
    {"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "speed": 3}},
    {"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "speed": 4}},
    {"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "speed": 5}},
    {"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "mode": 1}},
    {"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "power": 0}},
    {"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "power": 1}},
    {"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "boost": 1}},
    {"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "night": 1}},
]

for c in controls:
    send(c)
    print(f"sent: {json.dumps(c)}")
    msgs, closed = recv_until(3)
    for m in msgs:
        print(f"recv: {json.dumps(m)}")
    if closed:
        print("connection closed")
        break

s.close()
print("done")
