import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected, listening 180s...")
start = time.time()
count = 0
while time.time() - start < 180:
    try:
        d = s.recv(4096)
        if d:
            count += 1
            t = time.time() - start
            for msg in d.split(b"\x00"):
                if msg.strip():
                    try:
                        j = json.loads(msg)
                        print(f"[{t:7.1f}s] {json.dumps(j)}")
                    except Exception:
                        print(f"[{t:7.1f}s] RAW: {msg!r}")
        else:
            print("closed by peer")
            break
    except socket.timeout:
        pass
s.close()
print(f"done, {count} messages")
