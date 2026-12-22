import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

def connect_and_observe(node_id, label, duration=45):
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
                            elif j.get("type") == 4 and j.get("msg", {}).get("type") == 0:
                                resp = json.dumps({"nodeId": node_id, "type": 4, "dest": j.get("from", 0), "from": node_id, "msg": {"type": 1, "t0": int(time.time() * 1000000) % (2**32)}}).encode() + b"\x00"
                                s.sendall(resp)
                                print(f"[{t:6.1f}s] sent time")
                        except Exception:
                            print(f"[{t:6.1f}s] RAW: {m!r}")
            else:
                print("closed by peer")
                break
        except socket.timeout:
            pass
    s.close()

# different nodeIds
connect_and_observe(1, "nodeId=1")
connect_and_observe(0x517B4D64, "nodeId=0x517B4D64 (next MAC)")
connect_and_observe(0x517B4D63, "nodeId=0x517B4D63 (device MAC)")
connect_and_observe(0xFFFFFFFF, "nodeId=0xFFFFFFFF")
