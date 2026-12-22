import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555
NODE_ID = 0x1234567C

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected as node 0x1234567C")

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

print("=== SENDING S1 (speed 1) NOW - watch the fan ===")
send({"type": 8, "dest": 0, "from": NODE_ID, "msg": "S1\r"})
maintain(15)

print("=== SENDING S5 (speed 5) NOW - watch the fan ===")
send({"type": 8, "dest": 0, "from": NODE_ID, "msg": "S5\r"})
maintain(15)

print("=== SENDING M0 (mode 0) NOW - watch the LEDs ===")
send({"type": 8, "dest": 0, "from": NODE_ID, "msg": "M0\r"})
maintain(15)

print("=== SENDING S3 (speed 3) NOW - watch the fan ===")
send({"type": 8, "dest": 0, "from": NODE_ID, "msg": "S3\r"})
maintain(15)

s.close()
print("done")
