import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

def connect_and_observe(node_id, label, duration=60, respond_time=True):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1.0)
    s.connect((HOST, PORT))
    print(f"=== {label} (nodeId={node_id}) ===")
    start = time.time()
    while time.time() - start < duration:
        try:
            d = s.recv(4096)
            if d:
                for m in d.split(b"\x00"):
                    if m.strip():
                        t = time.time() - start
                        try:
                            j = json.loads(m)
                            print(f"[{t:6.1f}s] recv: {json.dumps(j)}")
                            if j.get("type") == 5:
                                ack = json.dumps({"nodeId": node_id, "type": 6, "dest": j.get("from", 0), "from": node_id}).encode() + b"\x00"
                                s.sendall(ack)
                                print(f"[{t:6.1f}s] sent ack")
                            elif respond_time and j.get("type") == 4 and j.get("msg", {}).get("type") == 0:
                                resp = json.dumps({"nodeId": node_id, "type": 4, "dest": j.get("from", 0), "from": node_id, "msg": {"type": 1, "t0": int(time.time() * 1000000) % (2**32)}}).encode() + b"\x00"
                                s.sendall(resp)
                                print(f"[{t:6.1f}s] sent time")
                            elif respond_time and j.get("type") == 4 and j.get("msg", {}).get("type") == 1:
                                resp = json.dumps({"nodeId": node_id, "type": 4, "dest": j.get("from", 0), "from": node_id, "msg": {"type": 2, "t0": j["msg"].get("t0", 0), "t1": int(time.time() * 1000000) % (2**32), "t2": int(time.time() * 1000000) % (2**32)}}).encode() + b"\x00"
                                s.sendall(resp)
                                print(f"[{t:6.1f}s] sent time ack (msg2)")
                        except Exception:
                            print(f"[{t:6.1f}s] RAW: {m!r}")
            else:
                print("closed by peer")
                break
        except socket.timeout:
            pass
    s.close()

connect_and_observe(0x517B4D64, "nodeId=0x517B4D64, respond to msg1 with msg2")
