import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555
NODE_ID = 0x1234567E

def connect():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1.0)
    s.connect((HOST, PORT))
    return s

s = connect()
print("connected as node 0x1234567E")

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
        except ConnectionResetError:
            return msgs, True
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

def reconnect():
    global s
    try:
        s.close()
    except OSError:
        pass
    time.sleep(3)
    s = connect()
    send({"nodeId": NODE_ID, "type": 5, "dest": 0, "from": NODE_ID})
    maintain(3)

send({"nodeId": NODE_ID, "type": 5, "dest": 0, "from": NODE_ID})
maintain(3)

candidates = ["N0", "N1", "H0", "H1", "A0", "A1", "P0", "P1", "O0", "O1", "E0", "E1", "I0", "I1", "R0", "R1", "C0", "C1", "T0", "T1", "D0", "D1", "U0", "U1", "V0", "V1", "W0", "W1", "X0", "X1", "Y0", "Y1", "Z0", "Z1"]

for cmd in candidates:
    print(f"\n=== {cmd} ===")
    try:
        send({"type": 8, "dest": 0, "from": NODE_ID, "msg": cmd + "\r"})
        if not maintain(4):
            print("connection lost, reconnecting...")
            reconnect()
    except (ConnectionResetError, OSError) as e:
        print(f"send failed: {e}, reconnecting...")
        reconnect()

s.close()
print("done")
