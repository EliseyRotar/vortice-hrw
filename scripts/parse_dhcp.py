import subprocess

tshark = r"C:\Program Files\Wireshark\tshark.exe"
out = subprocess.run(
    [tshark, "-r", r"captures\dhcp.pcapng", "-T", "fields", "-e", "frame.number", "-e", "data.data"],
    capture_output=True, text=True
).stdout

frames = []
for line in out.strip().splitlines():
    parts = line.split("\t")
    if len(parts) == 2 and parts[1]:
        frames.append((int(parts[0]), bytes.fromhex(parts[1])))

def parse_llc_ip(frame: bytes):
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
    if proto == 17 and len(ip) >= ihl + 8:
        udp = ip[ihl:]
        sport = int.from_bytes(udp[0:2], "big")
        dport = int.from_bytes(udp[2:4], "big")
        payload = udp[8:]
        return ("udp", src, sport, dst, dport, payload)
    return ("ip", src, 0, dst, 0, ip[ihl:])

def parse_dhcp(payload: bytes):
    if len(payload) < 240:
        return None
    op = payload[0]
    xid = payload[4:8].hex()
    yiaddr = ".".join(str(b) for b in payload[16:20])
    siaddr = ".".join(str(b) for b in payload[20:24])
    options = {}
    if payload[236:240] == b"\x63\x82\x53\x63":
        i = 240
        while i < len(payload):
            t = payload[i]
            if t == 255:
                break
            if t == 0:
                i += 1
                continue
            if i + 1 >= len(payload):
                break
            l = payload[i+1]
            v = payload[i+2:i+2+l]
            options[t] = v
            i += 2 + l
    return op, xid, yiaddr, siaddr, options

for num, frame in frames:
    r = parse_llc_ip(frame)
    if r and r[0] == "udp" and (r[2] == 67 or r[4] == 67 or r[2] == 68 or r[4] == 68):
        _, src, sport, dst, dport, payload = r
        dhcp = parse_dhcp(payload)
        if dhcp:
            op, xid, yiaddr, siaddr, options = dhcp
            optstr = ", ".join(f"{t}={v.hex() if t not in (12,15,60,66,67) else v.decode(errors='replace')}" for t, v in options.items())
            print(f"#{num} {src}:{sport} -> {dst}:{dport} op={op} xid={xid} yiaddr={yiaddr} siaddr={siaddr}")
            print(f"   options: {optstr}")
