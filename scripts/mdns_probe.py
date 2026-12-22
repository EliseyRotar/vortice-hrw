import socket
import time

def mdns_query(name: str, label: str, timeout: float = 3.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("", 5353))
    except OSError:
        pass
    try:
        s.sendto(build_mdns_query(name), ("224.0.0.251", 5353))
        print(f"--- {label} ---")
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

def build_mdns_query(name: str) -> bytes:
    q = b""
    q += b"\x00\x00"  # ID
    q += b"\x00\x00"  # flags
    q += b"\x00\x01"  # QDCOUNT
    q += b"\x00\x00"  # ANCOUNT
    q += b"\x00\x00"  # NSCOUNT
    q += b"\x00\x00"  # ARCOUNT
    for part in name.split("."):
        q += bytes([len(part)]) + part.encode()
    q += b"\x00"
    q += b"\x00\x0c"  # PTR
    q += b"\x00\x01"  # IN
    return q

mdns_query("_mesh-https._tcp.local", "mDNS _mesh-https._tcp")
mdns_query("_http._tcp.local", "mDNS _http._tcp")
mdns_query("_services._dns-sd._udp.local", "mDNS services")
