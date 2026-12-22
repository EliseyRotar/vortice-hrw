import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555
NODE_ID = 0x1234567E

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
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

# Test candidate function letters. Watch the device for reactions.
# F=function, B=boost, N=night, H=humidity, A=auto, P=power, O=on/off, E=extraction, I=intake, R=recovery, T=time, C=comfort, D=dir, U=up, V=ventilation, W=wifi, X=?, Y=?, Z=?
candidates = ["F0", "F1", "F2", "F3", "B0", "B1", "N0", "N1", "H0", "H1", "A0", "A1", "P0", "P1", "O0", "O1", "E0", "E1", "I0", "I1", "R0", "R1", "C0", "C1", "T0", "T1", "D0", "D1", "U0", "U1", "V0", "V1", "W0", "W1", "X0", "X1", "Y0", "Y1", "Z0", "Z1"]

for cmd in candidates:
    print(f"\n=== {cmd} ===")
    send({"type": 8, "dest": 0, "from": NODE_ID, "msg": cmd + "\r"})
    maintain(4)

s.close()
print("done")
