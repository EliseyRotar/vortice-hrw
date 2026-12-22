import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

def exchange(payload: bytes, label: str, wait: float = 4.0):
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

exchange(b'{"nodeId":1,"type":0,"dest":0,"from":1}\x00', "type 0")
exchange(b'{"nodeId":1,"type":1,"dest":0,"from":1}\x00', "type 1")
exchange(b'{"nodeId":1,"type":2,"dest":0,"from":1}\x00', "type 2")
exchange(b'{"nodeId":1,"type":0,"dest":1367035235,"from":1}\x00', "type 0 to device")
exchange(b'{"nodeId":1,"type":1,"dest":1367035235,"from":1}\x00', "type 1 to device")
exchange(b'{"nodeId":1,"type":2,"dest":1367035235,"from":1}\x00', "type 2 to device")
exchange(b'{"nodeId":1,"type":21,"dest":0,"from":1}\x00', "type 21")
exchange(b'{"nodeId":1,"type":22,"dest":0,"from":1}\x00', "type 22")
exchange(b'{"nodeId":1,"type":23,"dest":0,"from":1}\x00', "type 23")
exchange(b'{"nodeId":1,"type":24,"dest":0,"from":1}\x00', "type 24")
exchange(b'{"nodeId":1,"type":25,"dest":0,"from":1}\x00', "type 25")
exchange(b'{"nodeId":1,"type":30,"dest":0,"from":1}\x00', "type 30")
exchange(b'{"nodeId":1,"type":40,"dest":0,"from":1}\x00', "type 40")
exchange(b'{"nodeId":1,"type":50,"dest":0,"from":1}\x00', "type 50")
exchange(b'{"nodeId":1,"type":100,"dest":0,"from":1}\x00', "type 100")
