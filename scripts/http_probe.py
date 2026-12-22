import socket
import time

HOST = "10.77.99.1"

def http_probe(path: str, label: str, timeout: float = 5.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((HOST, 80))
        req = f"GET {path} HTTP/1.1\r\nHost: {HOST}\r\n\r\n".encode()
        s.sendall(req)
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
        print(f"--- {label} ---")
        print(b"".join(chunks).decode(errors="replace")[:2000])
    except Exception as e:
        print(f"--- {label} --- ERROR: {e}")
    finally:
        s.close()

http_probe("/", "GET /")
http_probe("/mesh_info", "GET /mesh_info")
http_probe("/device_request", "GET /device_request")
