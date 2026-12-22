import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555
NODE_ID = 0x12345732

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected as node 0x12345732")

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

# Verify M0-M3 mapping: send each mode, user reports which LED lights
print("\n=== M0 - which LED? (RECUPERO expected) ===")
send({"type": 8, "dest": 0, "from": NODE_ID, "msg": "M0\r"})
maintain(20)

print("\n=== M1 - which LED? (IMMISSIONE expected) ===")
send({"type": 8, "dest": 0, "from": NODE_ID, "msg": "M1\r"})
maintain(20)

print("\n=== M2 - which LED? (ESTRAZIONE expected) ===")
send({"type": 8, "dest": 0, "from": NODE_ID, "msg": "M2\r"})
maintain(20)

print("\n=== M3 - which LEDs? (IMMISSIONE+ESTRAZIONE = NATURALE expected) ===")
send({"type": 8, "dest": 0, "from": NODE_ID, "msg": "M3\r"})
maintain(20)

s.close()
print("done")
