import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555
NODE_ID = 0x12345679

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected as registered node 0x12345679")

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

# register: node sync request
send({"nodeId": NODE_ID, "type": 5, "dest": 0, "from": NODE_ID})
msgs, closed = recv_until(3)
for m in msgs:
    print(f"RECV: {m!r}")
    j = json.loads(m)
    if j.get("type") == 6:
        break

# time sync
send({"type": 4, "dest": 1367035235, "from": NODE_ID, "msg": {"type": 1, "t0": int(time.monotonic() * 1000000) % (2**32)}})
msgs, closed = recv_until(3)
for m in msgs:
    print(f"RECV: {m!r}")

# well-formed SINGLE to device with string msg
print("\n--- type 9 SINGLE, msg=string ---")
for msg_str in ['{"cmd":"status"}', '{"cmd":"get_state"}', '{"cmd":"speed","value":1}', 'hello']:
    send({"type": 9, "dest": 1367035235, "from": NODE_ID, "msg": msg_str})
    msgs, closed = recv_until(4)
    for m in msgs:
        print(f"RECV: {m!r}")
    if closed:
        print("closed")
        break

# well-formed BROADCAST with string msg
print("\n--- type 8 BROADCAST, msg=string ---")
for msg_str in ['{"cmd":"status"}', '{"cmd":"get_state"}']:
    send({"type": 8, "dest": 0, "from": NODE_ID, "msg": msg_str})
    msgs, closed = recv_until(4)
    for m in msgs:
        print(f"RECV: {m!r}")
    if closed:
        print("closed")
        break

s.close()
print("done")

