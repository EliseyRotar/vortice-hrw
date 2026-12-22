import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

def exchange(payload: bytes, label: str, wait: float = 5.0):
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

exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"data":"hello"}\x00', "type3 with data")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"x":1}}\x00', "type3 with msg")
exchange(b'{"nodeId":1367035235,"type":3,"dest":1,"from":1}\x00', "type3 dest=1")
exchange(b'{"nodeId":1367035235,"type":3,"dest":1367035235,"from":1}\x00', "type3 dest=device")
exchange(b'{"nodeId":2,"type":3,"dest":0,"from":2}\x00', "type3 nodeId=2")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1367035235}\x00', "type3 from=device")
