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

# msg.type 0 with extra fields - does device echo them?
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0,"speed":1}}\x00', "msg0 + speed")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0,"query":"speed"}}\x00', "msg0 + query speed")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0,"get":"state"}}\x00', "msg0 + get state")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0,"cmd":"status"}}\x00', "msg0 + cmd status")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0,"t0":123}}\x00', "msg0 + t0")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0,"t1":123}}\x00', "msg0 + t1")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0,"t2":123}}\x00', "msg0 + t2")
