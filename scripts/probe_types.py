import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

def exchange(payload: bytes, label: str, wait: float = 6.0):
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

exchange(b'{"nodeId":1,"type":7,"dest":0,"from":1}\x00', "type 7")
exchange(b'{"nodeId":1,"type":8,"dest":0,"from":1}\x00', "type 8")
exchange(b'{"nodeId":1,"type":9,"dest":0,"from":1}\x00', "type 9")
exchange(b'{"nodeId":1,"type":10,"dest":0,"from":1}\x00', "type 10")
exchange(b'{"nodeId":1,"type":11,"dest":0,"from":1}\x00', "type 11")
exchange(b'{"nodeId":1,"type":12,"dest":0,"from":1}\x00', "type 12")
exchange(b'{"nodeId":1,"type":13,"dest":0,"from":1}\x00', "type 13")
exchange(b'{"nodeId":1,"type":14,"dest":0,"from":1}\x00', "type 14")
exchange(b'{"nodeId":1,"type":15,"dest":0,"from":1}\x00', "type 15")
