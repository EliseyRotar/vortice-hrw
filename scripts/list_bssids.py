#!/usr/bin/env python3
"""List all BSSIDs in the pcapng capture."""
import struct
from collections import Counter

PATH = r"<PROJECT_DIR>\captures\wlan_trace.pcapng"
with open(PATH, 'rb') as f:
    data = f.read()

bssids = Counter()
ssids = set()
pos = 0
total = 0
while pos < len(data) - 12:
    btype = struct.unpack('<I', data[pos:pos+4])[0]
    blen = struct.unpack('<I', data[pos+4:pos+8])[0]
    if blen == 0 or blen > len(data) - pos:
        break
    if btype == 6:
        try:
            if_id, ts_h, ts_l, cap_len, pkt_len = struct.unpack('<IIIII', data[pos+8:pos+28])
            pkt = data[pos+28:pos+28+cap_len]
            total += 1
            if len(pkt) >= 24:
                fc = struct.unpack('<H', pkt[:2])[0]
                frame_type = (fc >> 2) & 0x3
                if frame_type in (0, 1, 2):  # Mgmt, Control, Data
                    for off in (4, 10, 16):
                        if off+6 <= len(pkt):
                            a = pkt[off:off+6]
                            if a != b'\x00\x00\x00\x00\x00\x00' and a != b'\xff\xff\xff\xff\xff\xff':
                                bssid = ':'.join(f'{b:02x}' for b in a)
                                bssids[bssid] += 1
                    # SSID in beacons/probes
                    if frame_type == 0 and len(pkt) > 36:
                        ie_offset = 24
                        while ie_offset < len(pkt) - 2:
                            tag = pkt[ie_offset]
                            ln = pkt[ie_offset+1]
                            if tag == 0:
                                if ln > 0 and ln < 33:
                                    ssid = pkt[ie_offset+2:ie_offset+2+ln]
                                    try:
                                        s = ssid.decode('utf-8', errors='replace')
                                        ssids.add(s)
                                    except Exception:
                                        pass
                                break
                            ie_offset += 2 + ln
                            if ln == 0: break
        except Exception:
            pass
    pos += blen
    if pos > 50_000_000: break

print(f'Total packets: {total}')
print(f'BSSIDs: {len(bssids)}')
for b, c in bssids.most_common(20):
    print(f'  {b}: {c}')
print(f'\nSSIDs:')
for s in sorted(ssids):
    print(f'  {s!r}')
