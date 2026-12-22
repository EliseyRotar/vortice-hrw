#!/usr/bin/env python3
"""Parse wlan_trace.pcapng with proper 802.11 frame parsing.
Note: pcapng link type for 802.11 is 105 (LINKTYPE_IEEE802_11) or
127 (LINKTYPE_IEEE802_11_RADIOTAP) for radiotap headers."""
import struct
from collections import Counter

PATH = r"<PROJECT_DIR>\captures\wlan_trace.pcapng"
with open(PATH, 'rb') as f:
    data = f.read()

# First, find the link type from the IDB
pos = 0
link_type = None
while pos < len(data) - 12:
    btype = struct.unpack('<I', data[pos:pos+4])[0]
    blen = struct.unpack('<I', data[pos+4:pos+8])[0]
    if blen == 0 or blen > len(data) - pos:
        break
    if btype == 1:  # IDB
        # IDB: link_type(2), reserved(2), snap_len(4)
        lt = struct.unpack('<HH', data[pos+8:pos+12])[0]
        link_type = lt
        break
    pos += blen

print(f'Link type: {link_type}')
# 105 = raw 802.11, 127 = radiotap+802.11
# If link_type is 101 (raw IPv4) or 1 (ethernet), this is NOT a 802.11 capture

bssids = Counter()
ssids = set()
pos = 0
total = 0
our_bssid = bytes.fromhex("4291517b4d63")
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
            # If link_type is 105 (raw 802.11)
            if link_type == 105:
                if len(pkt) >= 24:
                    fc = struct.unpack('<H', pkt[:2])[0]
                    frame_type = (fc >> 2) & 0x3
                    if frame_type in (0, 1, 2):
                        for off in (4, 10, 16):
                            if off+6 <= len(pkt):
                                a = pkt[off:off+6]
                                bssid = ':'.join(f'{b:02x}' for b in a)
                                if bssid != '00:00:00:00:00:00' and bssid != 'ff:ff:ff:ff:ff:ff':
                                    bssids[bssid] += 1
                                    if a == our_bssid:
                                        print(f'  FOUND OUR BSSID! offset={off} frame_type={frame_type} pkt[:30]={pkt[:30].hex()}')
            else:
                # Maybe Ethernet or other
                pass
        except Exception:
            pass
    pos += blen
    if pos > 50_000_000: break

print(f'Total packets: {total}')
print(f'Top BSSIDs: {len(bssids)}')
for b, c in bssids.most_common(10):
    print(f'  {b}: {c}')
