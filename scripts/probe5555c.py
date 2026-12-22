import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

def exchange(payload: bytes, label: str, wait: float = 12.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1.0)
    try:
        s.connect((HOST, PORT))
        print(f"--- {label} ---")
        if payload:
            s.sendall(payload)
            print(f"sent: {payload!r}")
        start = time.time()
        while time.time() - start < wait:
            try:
                d = s.recv(4096)
                if d:
                    print(f"[{time.time()-start:.1f}s] recv: {d!r}")
                else:
                    print("closed by peer")
                    break
            except socket.timeout:
                pass
    except Exception as e:
        print(f"ERROR: {e}")
    finally:
        s.close()

exchange(b'{"nodeId":1367035235,"type":5,"dest":0,"from":1367035235}\x00', "echo same message")
exchange(b'{"nodeId":1,"type":5,"dest":0,"from":1}\x00', "nodeId 1 type 5")
exchange(b'{"nodeId":1367035235,"type":0,"dest":0,"from":1}\x00', "type 0")
exchange(b'{"nodeId":1367035235,"type":1,"dest":0,"from":1}\x00', "type 1")
exchange(b'{"nodeId":1367035235,"type":2,"dest":0,"from":1}\x00', "type 2")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1}\x00', "type 3")
exchange(b'{"nodeId":1367035235,"type":4,"dest":0,"from":1}\x00', "type 4")
