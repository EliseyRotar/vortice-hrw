import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected, sending state broadcasts then observing...")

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

# send state broadcasts as a "master" unit
state_msgs = [
    {"nodeId": 2, "type": 3, "dest": 0, "from": 2, "msg": {"type": 3, "speed": 1}},
    {"nodeId": 2, "type": 3, "dest": 0, "from": 2, "msg": {"type": 3, "speed": 5}},
    {"nodeId": 2, "type": 3, "dest": 0, "from": 2, "msg": {"type": 3, "mode": 1}},
    {"nodeId": 2, "type": 3, "dest": 0, "from": 2, "msg": {"type": 3, "power": 0}},
    {"nodeId": 2, "type": 3, "dest": 0, "from": 2, "msg": {"type": 3, "power": 1}},
]

for m in state_msgs:
    send(m)
    print(f"sent: {json.dumps(m)}")
    time.sleep(2)

# observe for 90s
print("observing 90s...")
start = time.time()
while time.time() - start < 90:
    try:
        d = s.recv(4096)
        if d:
            for m in d.split(b"\x00"):
                if m.strip():
                    t = time.time() - start
                    try:
                        j = json.loads(m)
                        print(f"[{t:6.1f}s] recv: {json.dumps(j)}")
                        if j.get("type") == 5:
                            send({"nodeId": 2, "type": 6, "dest": j.get("from", 0), "from": 2})
                        elif j.get("type") == 4 and j.get("msg", {}).get("type") == 0:
                            send({"nodeId": 2, "type": 4, "dest": j.get("from", 0), "from": 2, "msg": {"type": 1, "t0": int(time.time() * 1000000) % (2**32)}})
                    except Exception:
                        print(f"[{t:6.1f}s] RAW: {m!r}")
        else:
            print("closed by peer")
            break
    except socket.timeout:
        pass

s.close()
print("done")
