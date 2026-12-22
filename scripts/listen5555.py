import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect((HOST, PORT))
print("connected, waiting for unsolicited data...")
start = time.time()
while time.time() - start < 60:
    try:
        d = s.recv(4096)
        if d:
            print(f"[{time.time()-start:.1f}s] recv: {d!r}")
            try:
                print(f"json: {json.loads(d)}")
            except Exception as e:
                print(f"parse: {e}")
        else:
            print("connection closed by peer")
            break
    except socket.timeout:
        pass
s.close()
print("done")
