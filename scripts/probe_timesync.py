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

# time sync broadcast variants
exchange(b'{"nodeId":1,"type":3,"dest":0,"from":1,"msg":{"type":0}}\x00', "type3 broadcast msg0 (time req)")
exchange(b'{"nodeId":1,"type":3,"dest":0,"from":1,"msg":{"type":1,"t0":123}}\x00', "type3 broadcast msg1 (time resp)")
exchange(b'{"nodeId":1,"type":3,"dest":0,"from":1,"msg":{"type":2,"t0":123,"t1":456,"t2":789}}\x00', "type3 broadcast msg2")

# unsolicited time response
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":1,"t0":123456}}\x00', "unsolicited msg1 t0=123456")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":2,"t0":123,"t1":456,"t2":789}}\x00', "unsolicited msg2")

# type 4 with msg.type 0 to device (time request to device)
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0}}\x00', "msg0 to device (ask device time)")
