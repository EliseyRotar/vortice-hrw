import socket
import json
import time
import threading

HOST = "10.77.99.1"
PORT = 5555

results = []

def client_a():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1.0)
    s.connect((HOST, PORT))
    start = time.time()
    while time.time() - start < 30:
        try:
            d = s.recv(4096)
            if d:
                for m in d.split(b"\x00"):
                    if m.strip():
                        results.append(("A", time.time() - start, m.decode(errors="replace")))
        except socket.timeout:
            pass
    s.close()

def client_b():
    time.sleep(5)
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1.0)
    s.connect((HOST, PORT))
    # send broadcast
    s.sendall(b'{"nodeId":2,"type":3,"dest":0,"from":2,"msg":{"hello":"world"}}\x00')
    start = time.time()
    while time.time() - start < 25:
        try:
            d = s.recv(4096)
            if d:
                for m in d.split(b"\x00"):
                    if m.strip():
                        results.append(("B", time.time() - start, m.decode(errors="replace")))
        except socket.timeout:
            pass
    s.close()

ta = threading.Thread(target=client_a)
tb = threading.Thread(target=client_b)
ta.start()
tb.start()
ta.join()
tb.join()

for who, t, msg in results:
    print(f"[{who} {t:6.1f}s] {msg}")
