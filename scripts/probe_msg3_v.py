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

# msg.type 3 with numeric-only fields (maybe positional)
for i in range(0, 10):
    msg = json.dumps({"nodeId": 1, "type": 4, "dest": 1367035235, "from": 1, "msg": {"type": 3, "v": i}}).encode() + b"\x00"
    exchange(msg, f"msg3 v={i}")
    time.sleep(0.3)

# msg.type 3 with array
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"v":[1,2,3]}}\x00', "msg3 v=[1,2,3]")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"v":"1"}}\x00', "msg3 v='1'")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"v":true}}\x00', "msg3 v=true")
exchange(b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":3,"v":false}}\x00', "msg3 v=false")
