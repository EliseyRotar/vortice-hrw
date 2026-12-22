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

# type 9 with msg and dest variants
exchange(b'{"nodeId":1,"type":9,"dest":1367035235,"from":1}\x00', "type9 dest=device")
exchange(b'{"nodeId":1,"type":9,"dest":0,"from":1,"msg":{"type":0}}\x00', "type9 dest=0 msg0")
exchange(b'{"nodeId":1,"type":9,"dest":0,"from":1,"msg":{"type":1,"t0":123}}\x00', "type9 dest=0 msg1")
exchange(b'{"nodeId":1,"type":9,"dest":0,"from":1,"msg":{"type":3,"speed":1}}\x00', "type9 dest=0 msg3 speed")
exchange(b'{"nodeId":1,"type":9,"dest":0,"from":1,"data":"x"}\x00', "type9 dest=0 data")

# type 7, 8 with payloads
exchange(b'{"nodeId":1,"type":7,"dest":0,"from":1,"msg":{"type":0}}\x00', "type7 dest=0 msg0")
exchange(b'{"nodeId":1,"type":8,"dest":0,"from":1,"msg":{"type":0}}\x00', "type8 dest=0 msg0")
exchange(b'{"nodeId":1,"type":7,"dest":1367035235,"from":1,"msg":{"type":0}}\x00', "type7 dest=device msg0")
exchange(b'{"nodeId":1,"type":8,"dest":1367035235,"from":1,"msg":{"type":0}}\x00', "type8 dest=device msg0")

# heartbeat from device's own nodeId
exchange(b'{"nodeId":1367035235,"type":5,"dest":0,"from":1367035235}\x00', "heartbeat as device")
exchange(b'{"nodeId":1367035235,"type":6,"dest":0,"from":1367035235}\x00', "ack as device")
