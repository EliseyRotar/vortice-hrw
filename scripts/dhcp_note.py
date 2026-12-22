import socket
import struct
import time

# craft DHCP INFORM to see what options the server returns
# simpler: use ipconfig /renew and capture with pktmon
print("run: ipconfig /renew WiFi 2 while pktmon captures")
