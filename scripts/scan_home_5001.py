"""Scan 192.168.42.0/24 for TCP/5001 in parallel."""
import socket
import concurrent.futures as cf
import sys

TIMEOUT = 0.4
results = []

def probe(ip):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(TIMEOUT)
    try:
        s.connect((ip, 5001))
        s.close()
        return ip
    except (socket.timeout, OSError):
        return None

with cf.ThreadPoolExecutor(max_workers=64) as ex:
    for i, ip in enumerate(ex.map(probe, (f"192.168.42.{j}" for j in range(1, 255)))):
        if ip:
            print(f"  OPEN: {ip}:5001", flush=True)
            results.append(ip)

print(f"\nTotal open: {len(results)}")
if results:
    for ip in results:
        # Try the VMNM? query
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(2)
            s.connect((ip, 5001))
            s.sendall(b"VMNM?\n")
            data = s.recv(256)
            print(f"  {ip} VMNM? -> {data!r}")
            s.close()
        except Exception as e:
            print(f"  {ip} VMNM? failed: {e}")