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

exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0}}\x00', "msg0 to device")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":1}}\x00', "msg1 to device")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":2}}\x00', "msg2 to device")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3}}\x00', "msg3 to device")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":4}}\x00', "msg4 to device")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":5}}\x00', "msg5 to device")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":6}}\x00', "msg6 to device")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":7}}\x00', "msg7 to device")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":8}}\x00', "msg8 to device")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":9}}\x00', "msg9 to device")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":10}}\x00', "msg10 to device")
