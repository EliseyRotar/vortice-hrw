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

exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"speed":1}\x00', "type4 speed field")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"speed":1}}\x00', "type4 msg speed")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"speed":1,"mode":1,"power":1,"boost":0,"night":0,"hum":50}}\x00', "type4 msg3 full state")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"state":1}}\x00', "type4 msg3 state")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"get":1}}\x00', "type4 msg3 get")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"query":1}}\x00', "type4 msg3 query")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"status":1}}\x00', "type4 msg3 status")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"info":1}}\x00', "type4 msg3 info")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"read":1}}\x00', "type4 msg3 read")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"sync":1}}\x00', "type4 msg3 sync")
