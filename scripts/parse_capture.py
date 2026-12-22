import subprocess
import json

tshark = r"C:\Program Files\Wireshark\tshark.exe"
out = subprocess.run(
    [tshark, "-r", r"captures\sync.pcapng", "-T", "fields", "-e", "frame.number", "-e", "data.data"],
    capture_output=True, text=True
).stdout

frames = []
for line in out.strip().splitlines():
    parts = line.split("\t")
    if len(parts) == 2 and parts[1]:
        frames.append((int(parts[0]), bytes.fromhex(parts[1])))

print(f"total frames with data: {len(frames)}")

def parse_llc_ip(frame: bytes):
    # structure: 2-byte pseudo (SA suffix) + 6-byte DA + 2-byte field + 6-byte LLC SNAP + 2-byte ethertype + IP
    if len(frame) < 20:
        return None
    off = 2 + 6 + 2 + 6 + 2
    if frame[off-2:off] != b"\x08\x00":
        return None
    ip = frame[off:]
    if len(ip) < 20:
        return None
    ihl = (ip[0] & 0x0F) * 4
    proto = ip[9]
    src = ".".join(str(b) for b in ip[12:16])
    dst = ".".join(str(b) for b in ip[16:20])
    if proto == 6 and len(ip) >= ihl + 20:
        tcp = ip[ihl:]
        sport = int.from_bytes(tcp[0:2], "big")
        dport = int.from_bytes(tcp[2:4], "big")
        doff = (tcp[12] >> 4) * 4
        flags = tcp[13]
        payload = tcp[doff:]
        return ("tcp", src, sport, dst, dport, flags, payload)
    elif proto == 17 and len(ip) >= ihl + 8:
        udp = ip[ihl:]
        sport = int.from_bytes(udp[0:2], "big")
        dport = int.from_bytes(udp[2:4], "big")
        payload = udp[8:]
        return ("udp", src, sport, dst, dport, 0, payload)
    elif proto == 1:
        return ("icmp", src, 0, dst, 0, 0, ip[ihl:])
    return ("ip", src, 0, dst, 0, proto, ip[ihl:])

for num, frame in frames:
    r = parse_llc_ip(frame)
    if r and r[0] == "tcp" and (r[2] == 5555 or r[4] == 5555):
        _, src, sport, dst, dport, flags, payload = r
        flagstr = ""
        if flags & 0x02: flagstr += "SYN "
        if flags & 0x10: flagstr += "ACK "
        if flags & 0x01: flagstr += "FIN "
        if flags & 0x04: flagstr += "RST "
        if flags & 0x08: flagstr += "PSH "
        extra = ""
        if payload:
            extra = payload.decode(errors="replace").rstrip("\x00")
        print(f"#{num} {src}:{sport} -> {dst}:{dport} [{flagstr}] {extra}")
