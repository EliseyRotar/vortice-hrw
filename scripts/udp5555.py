import socket
import json
import time

HOST = "10.77.99.1"
PORT = 5555

# UDP test
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.settimeout(2.0)
for payload in [b'{"nodeId":1,"type":5,"dest":0,"from":1}\x00', b'{"nodeId":1,"type":4,"dest":1367035235,"from":1,"msg":{"type":0}}\x00']:
    try:
        s.sendto(payload, (HOST, PORT))
        print(f"UDP sent: {payload!r}")
        try:
            data, addr = s.recvfrom(4096)
            print(f"UDP recv from {addr}: {data!r}")
        except socket.timeout:
            print("UDP no response")
    except Exception as e:
        print(f"UDP error: {e}")
s.close()
