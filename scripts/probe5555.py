import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

def probe(payload: bytes, label: str, timeout: float = 3.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((HOST, PORT))
        if payload:
            s.sendall(payload)
        time.sleep(0.5)
        chunks = []
        while True:
            try:
                d = s.recv(4096)
                if not d:
                    break
                chunks.append(d)
            except socket.timeout:
                break
        data = b"".join(chunks)
        print(f"--- {label} ---")
        print(f"sent: {payload!r}")
        print(f"recv: {data!r}")
        if data:
            try:
                print(f"json: {json.loads(data)}")
            except Exception as e:
                print(f"json parse error: {e}")
    except Exception as e:
        print(f"--- {label} --- ERROR: {e}")
    finally:
        s.close()

probe(b"", "empty connect")
probe(b"\n", "newline")
probe(b"{}", "empty json object")
probe(b'{"type":0}', "type 0")
probe(b'{"type":1}', "type 1")
probe(b'{"type":2}', "type 2")
probe(b'{"type":3}', "type 3")
probe(b'{"type":4}', "type 4")
probe(b'{"type":5}', "type 5")
probe(b'{"type":6}', "type 6")
probe(b'{"type":7}', "type 7")
probe(b'{"type":8}', "type 8")
probe(b'{"type":9}', "type 9")
probe(b'{"type":10}', "type 10")
