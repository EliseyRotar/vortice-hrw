import socket
import time

def udp_probe(payload: bytes, port: int, label: str, timeout: float = 3.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    try:
        s.sendto(payload, ("255.255.255.255", port))
        print(f"--- {label} (broadcast:{port}) ---")
        start = time.time()
        while time.time() - start < timeout:
            try:
                data, addr = s.recvfrom(4096)
                print(f"  from {addr}: {data!r}")
            except socket.timeout:
                break
    except Exception as e:
        print(f"--- {label} --- ERROR: {e}")
    finally:
        s.close()

udp_probe(b"Are You Espressif IOT Smart Device?", 1025, "Espressif discovery 1025")
udp_probe(b"Are You Espressif IOT Smart Device?", 7000, "Espressif discovery 7000")
udp_probe(b"Are You Espressif IOT Smart Device?", 80, "Espressif discovery 80")
udp_probe(b"Are You Espressif IOT Smart Device?", 5555, "Espressif discovery 5555")
