import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

# Long observation with plausible nodeId, catching any state messages
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected as nodeId=0x517B4D64, observing 1200s...")
start = time.time()
count = 0
while time.time() - start < 1200:
    try:
        d = s.recv(4096)
        if d:
            for m in d.split(b"\x00"):
                if m.strip():
                    count += 1
                    t = time.time() - start
                    try:
                        j = json.loads(m)
                        print(f"[{t:7.1f}s] recv: {json.dumps(j)}")
                        if j.get("type") == 5:
                            ack = json.dumps({"nodeId": 1367035236, "type": 6, "dest": j.get("from", 0), "from": 1367035236}).encode() + b"\x00"
                            s.sendall(ack)
                        elif j.get("type") == 4 and j.get("msg", {}).get("type") == 0:
                            resp = json.dumps({"nodeId": 1367035236, "type": 4, "dest": j.get("from", 0), "from": 1367035236, "msg": {"type": 1, "t0": int(time.time() * 1000000) % (2**32)}}).encode() + b"\x00"
                            s.sendall(resp)
                        elif j.get("type") == 4 and j.get("msg", {}).get("type") == 1:
                            now = int(time.time() * 1000000) % (2**32)
                            resp = json.dumps({"nodeId": 1367035236, "type": 4, "dest": j.get("from", 0), "from": 1367035236, "msg": {"type": 2, "t0": j["msg"].get("t0", 0), "t1": now, "t2": now}}).encode() + b"\x00"
                            s.sendall(resp)
                    except Exception:
                        print(f"[{t:7.1f}s] RAW: {m!r}")
        else:
            print("closed by peer")
            break
    except socket.timeout:
        pass
s.close()
print(f"done, {count} messages")
