import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555
NODE_ID = 0x12345679

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected as node 0x12345679, maintaining sync")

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
    """Ack node sync + respond to time sync for `wait` seconds."""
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

# register
send({"nodeId": NODE_ID, "type": 5, "dest": 0, "from": NODE_ID})
if not maintain(3):
    print("closed during registration")
    s.close()
    exit()

# send app messages while maintaining connection
print("\n--- type 9 SINGLE probes ---")
for msg_str in ['{"cmd":"status"}', '{"cmd":"get_state"}', '{"cmd":"speed","value":1}', '{"cmd":"on"}', '{"cmd":"off"}', '{"type":"status"}', '{"type":"get"}', '{"type":"set","speed":1}']:
    send({"type": 9, "dest": 1367035235, "from": NODE_ID, "msg": msg_str})
    if not maintain(5):
        print("closed")
        break

print("\n--- type 8 BROADCAST probes ---")
for msg_str in ['{"cmd":"status"}', '{"type":"status"}']:
    send({"type": 8, "dest": 0, "from": NODE_ID, "msg": msg_str})
    if not maintain(5):
        print("closed")
        break

print("\n--- type 3 TIME_DELAY probe ---")
send({"type": 3, "dest": 1367035235, "from": NODE_ID, "msg": {"type": 1, "t0": int(time.monotonic() * 1000000) % (2**32)}})
maintain(5)

s.close()
print("done")
