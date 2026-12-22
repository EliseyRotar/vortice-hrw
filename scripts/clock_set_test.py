import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected, testing clock setting...")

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

# wait for time request, respond with a specific time
msgs, closed = recv_until(15)
for m in msgs:
    print(f"recv: {json.dumps(m)}")
    if m.get("type") == 4 and m.get("msg", {}).get("type") == 0:
        target = 1000000000  # specific time value
        send({"nodeId": 1, "type": 4, "dest": m.get("from", 0), "from": 1, "msg": {"type": 1, "t0": target}})
        print(f"sent t0={target}")

msgs, closed = recv_until(5)
for m in msgs:
    print(f"recv: {json.dumps(m)}")

# now observe the device's own time values for 3 minutes
print("observing device time values for 180s...")
start = time.time()
while time.time() - start < 180:
    msgs, closed = recv_until(1)
    for m in msgs:
        t = time.time() - start
        print(f"[{t:6.1f}s] recv: {json.dumps(m)}")
        if m.get("type") == 5:
            send({"nodeId": 1, "type": 6, "dest": m.get("from", 0), "from": 1})
        elif m.get("type") == 4 and m.get("msg", {}).get("type") == 0:
            send({"nodeId": 1, "type": 4, "dest": m.get("from", 0), "from": 1, "msg": {"type": 1, "t0": int(time.time() * 1000000) % (2**32)}})
    if closed:
        print("closed")
        break

s.close()
print("done")
