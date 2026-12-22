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

# impersonate device nodeId for control
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"speed":1}}\x00', "impersonate msg3 speed1")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"speed":5}}\x00', "impersonate msg3 speed5")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"power":0}}\x00', "impersonate msg3 power0")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"power":1}}\x00', "impersonate msg3 power1")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"mode":0}}\x00', "impersonate msg3 mode0")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"mode":1}}\x00', "impersonate msg3 mode1")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"mode":2}}\x00', "impersonate msg3 mode2")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"mode":3}}\x00', "impersonate msg3 mode3")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"mode":4}}\x00', "impersonate msg3 mode4")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"boost":1}}\x00', "impersonate msg3 boost")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"night":1}}\x00', "impersonate msg3 night")
exchange(b'{"nodeId":1367035235,"type":4,"dest":1367035235,"from":1367035235,"msg":{"type":3,"hum":50}}\x00', "impersonate msg3 hum50")
