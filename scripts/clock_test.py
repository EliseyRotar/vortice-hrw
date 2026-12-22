import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected, testing clock influence...")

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

# wait for time request, respond with t0=0
msgs, closed = recv_until(15)
for m in msgs:
    print(f"recv: {json.dumps(m)}")
    if m.get("type") == 4 and m.get("msg", {}).get("type") == 0:
        send({"nodeId": 1, "type": 4, "dest": m.get("from", 0), "from": 1, "msg": {"type": 1, "t0": 0}})
        print("sent t0=0")

msgs, closed = recv_until(5)
for m in msgs:
    print(f"recv: {json.dumps(m)}")

# wait for next time request, respond with t0=123456789
msgs, closed = recv_until(70)
for m in msgs:
    print(f"recv: {json.dumps(m)}")
    if m.get("type") == 5:
        send({"nodeId": 1, "type": 6, "dest": m.get("from", 0), "from": 1})
        print("sent ack")
    if m.get("type") == 4 and m.get("msg", {}).get("type") == 0:
        send({"nodeId": 1, "type": 4, "dest": m.get("from", 0), "from": 1, "msg": {"type": 1, "t0": 123456789}})
        print("sent t0=123456789")

msgs, closed = recv_until(5)
for m in msgs:
    print(f"recv: {json.dumps(m)}")

# wait for next time request, respond with extra fields
msgs, closed = recv_until(70)
for m in msgs:
    print(f"recv: {json.dumps(m)}")
    if m.get("type") == 5:
        send({"nodeId": 1, "type": 6, "dest": m.get("from", 0), "from": 1})
        print("sent ack")
    if m.get("type") == 4 and m.get("msg", {}).get("type") == 0:
        send({"nodeId": 1, "type": 4, "dest": m.get("from", 0), "from": 1, "msg": {"type": 1, "t0": 0, "speed": 1, "mode": 1, "state": 1}})
        print("sent t0=0 + extra fields")

msgs, closed = recv_until(5)
for m in msgs:
    print(f"recv: {json.dumps(m)}")

s.close()
print("done")
