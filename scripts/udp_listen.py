import socket
import time
import threading

results = []

def udp_listener(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("", port))
    s.settimeout(1.0)
    start = time.time()
    while time.time() - start < 60:
        try:
            data, addr = s.recvfrom(4096)
            results.append((port, time.time() - start, addr, data))
        except socket.timeout:
            pass
    s.close()

threads = []
for port in [5555, 1025, 7000, 80, 8080, 1900, 5353, 57621]:
    t = threading.Thread(target=udp_listener, args=(port,))
    t.start()
    threads.append(t)

for t in threads:
    t.join()

for port, t, addr, data in results:
    print(f"[UDP {port} {t:6.1f}s] from {addr}: {data!r}")
print("done")
