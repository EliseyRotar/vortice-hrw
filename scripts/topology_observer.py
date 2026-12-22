import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("observer connected, nodeId=0x77777777")
start = time.time()
while time.time() - start < 180:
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
                            ack = json.dumps({"nodeId": 0x77777777, "type": 6, "dest": j.get("from", 0), "from": 0x77777777}).encode() + b"\x00"
                            s.sendall(ack)
                        elif j.get("type") == 4 and j.get("msg", {}).get("type") == 0:
                            resp = json.dumps({"nodeId": 0x77777777, "type": 4, "dest": j.get("from", 0), "from": 0x77777777, "msg": {"type": 1, "t0": int(time.monotonic() * 1000000) % (2**32)}}).encode() + b"\x00"
                            s.sendall(resp)
                    except Exception:
                        print(f"[{t:6.1f}s] RAW: {m!r}")
        else:
            print("closed by peer")
            break
    except socket.timeout:
        pass
s.close()
print("done")
