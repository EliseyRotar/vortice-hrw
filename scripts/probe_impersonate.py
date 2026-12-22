import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

def exchange(payload: bytes, label: str, wait: float = 8.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1.0)
    try:
        s.connect((HOST, PORT))
        print(f"--- {label} ---")
        s.sendall(payload)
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

exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":0}}\x00', "msg0 as device itself")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":1}}\x00', "msg1 as device itself")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0,"t0":0}}\x00', "msg0 with t0=0")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0,"t0":1}}\x00', "msg0 with t0=1")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":1,"t0":0,"t1":0,"t2":0}}\x00', "msg1 with zeros")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":2,"t0":0,"t1":0,"t2":0}}\x00', "msg2 with zeros")
