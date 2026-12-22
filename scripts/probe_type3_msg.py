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

exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":0}}\x00', "type3 broadcast msg0")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":1}}\x00', "type3 broadcast msg1")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":2}}\x00', "type3 broadcast msg2")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":3}}\x00', "type3 broadcast msg3")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":4}}\x00', "type3 broadcast msg4")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":5}}\x00', "type3 broadcast msg5")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":6}}\x00', "type3 broadcast msg6")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":7}}\x00', "type3 broadcast msg7")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":8}}\x00', "type3 broadcast msg8")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":9}}\x00', "type3 broadcast msg9")
exchange(b'{"nodeId":1367035235,"type":3,"dest":0,"from":1,"msg":{"type":10}}\x00', "type3 broadcast msg10")
