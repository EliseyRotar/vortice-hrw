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

exchange(b'{"nodeId":1,"type":7,"dest":0,"from":1}\x00', "type 7 retry")
exchange(b'{"nodeId":1,"type":14,"dest":0,"from":1}\x00', "type 14 retry")
exchange(b'{"nodeId":1,"type":16,"dest":0,"from":1}\x00', "type 16")
exchange(b'{"nodeId":1,"type":17,"dest":0,"from":1}\x00', "type 17")
exchange(b'{"nodeId":1,"type":18,"dest":0,"from":1}\x00', "type 18")
exchange(b'{"nodeId":1,"type":19,"dest":0,"from":1}\x00', "type 19")
exchange(b'{"nodeId":1,"type":20,"dest":0,"from":1}\x00', "type 20")
