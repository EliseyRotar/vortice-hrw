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

probe(b"\r\n\r\n", "CRLF CRLF (GenericLines)")
probe(b"\r\n", "CRLF")
probe(b"\n\n", "LF LF")
probe(b"\x00", "null byte")
probe(b"\x00\x00\x00\x00", "4 null bytes")
probe(b"GET / HTTP/1.0\r\n\r\n", "HTTP GET")
