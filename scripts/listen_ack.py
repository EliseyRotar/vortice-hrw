import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected, acking heartbeats...")
start = time.time()
count = 0
while time.time() - start < 120:
    try:
        d = s.recv(4096)
        if d:
            for msg in d.split(b"\x00"):
                if msg.strip():
                    count += 1
                    t = time.time() - start
                    try:
                        j = json.loads(msg)
                        print(f"[{t:7.1f}s] recv: {json.dumps(j)}")
                        if j.get("type") == 5:
                            ack = json.dumps({"nodeId": 1, "type": 6, "dest": j.get("from", 0), "from": 1}).encode() + b"\x00"
                            s.sendall(ack)
                            print(f"[{t:7.1f}s] sent ack: {ack!r}")
                    except Exception:
                        print(f"[{t:7.1f}s] RAW: {msg!r}")
        else:
            print("closed by peer")
            break
    except socket.timeout:
        pass
s.close()
print(f"done, {count} messages")
