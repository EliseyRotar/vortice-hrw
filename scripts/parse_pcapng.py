#!/usr/bin/env python3
"""Extract all 802.11 frames to/from device BSSID 42:91:51:7b:4d:63
and all TCP/5555 traffic from wlan_trace.pcapng."""
import struct, os
from collections import Counter

PATH = r"<PROJECT_DIR>\captures\wlan_trace.pcapng"
DEVICE_BSSID = bytes.fromhex("4291517b4d63")  # Note: 802.11 BSSID is 6 bytes, sometimes LSB-first in pcap
# 802.11 BSSID format: xx:xx:xx:xx:xx:xx - stored as-is
DEVICE_BSSID_HEX = "42:91:51:7b:4d:63"

with open(PATH, 'rb') as f:
    data = f.read()
print(f'File: {len(data)} bytes')

pos = 0
total_packets = 0
match_bssid = 0
match_5555 = 0
ssid_seen = set()
bssid_seen = Counter()
tcp_5555_streams = []
seen_tcp_payloads = set()

while pos < len(data) - 12:
    btype = struct.unpack('<I', data[pos:pos+4])[0]
    blen = struct.unpack('<I', data[pos+4:pos+8])[0]
    if blen == 0 or blen > len(data) - pos:
        break
    if btype == 6:  # EPB
        try:
            if_id, ts_h, ts_l, cap_len, pkt_len = struct.unpack('<IIIII', data[pos+8:pos+28])
            pkt = data[pos+28:pos+28+cap_len]
            total_packets += 1
            # 802.11 frame: first 2 bytes are Frame Control
            # Type bits (3-2): 00=Management, 01=Control, 10=Data
            # Subtype bits (7-4)
            if len(pkt) >= 24:
                fc = struct.unpack('<H', pkt[:2])[0]
                frame_type = (fc >> 2) & 0x3
                frame_subtype = (fc >> 4) & 0xF
                # Address 2 (transmitter) at offset 10-16 in data frames
                # Address 1 (receiver) at offset 4-10
                # Address 3 (BSSID or source/dest) at offset 16-22
                if frame_type == 2:  # Data frame
                    # Check if any of the 3 addresses match our BSSID
                    a1 = pkt[4:10]
                    a2 = pkt[10:16]
                    a3 = pkt[16:22]
                    if a1 == DEVICE_BSSID or a2 == DEVICE_BSSID or a3 == DEVICE_BSSID:
                        match_bssid += 1
                        # Look for IP+TCP
                        if len(pkt) >= 26 and pkt[24:26] == b'\x08\x00':
                            # IP packet
                            ip_header_len = (pkt[26] & 0x0F) * 4
                            ip_start = 26
                            tcp_start = ip_start + ip_header_len
                            if len(pkt) > tcp_start + 20 and pkt[tcp_start+9] == 6:  # TCP
                                src_port = struct.unpack('>H', pkt[tcp_start:tcp_start+2])[0]
                                dst_port = struct.unpack('>H', pkt[tcp_start+2:tcp_start+4])[0]
                                if src_port == 5555 or dst_port == 5555:
                                    match_5555 += 1
                                    tcp_header_len = (pkt[tcp_start+12] >> 4) * 4
                                    payload = pkt[tcp_start+tcp_header_len:]
                                    if payload and payload not in seen_tcp_payloads:
                                        seen_tcp_payloads.add(payload[:200])
                                        tcp_5555_streams.append((ts_h*0x100000000+ts_l, payload[:200]))
                elif frame_type == 0:  # Management frame (beacons, probes)
                    # 802.11 mgmt frame: addresses start at offset 4 (DA), 10 (SA), 16 (BSSID)
                    a1 = pkt[4:10]
                    a2 = pkt[10:16]
                    a3 = pkt[16:22]
                    if a1 == DEVICE_BSSID or a2 == DEVICE_BSSID or a3 == DEVICE_BSSID:
                        match_bssid += 1
                        # Check for SSID in beacon/probe
                        if frame_subtype in (8, 5) and len(pkt) > 36:  # beacon or probe response
                            # 802.11 mgmt frame body: 24 bytes header + IE
                            ie_offset = 24
                            while ie_offset < len(pkt) - 2:
                                tag = pkt[ie_offset]
                                ln = pkt[ie_offset+1]
                                if tag == 0:  # SSID IE
                                    if ln > 0 and ln < 33:
                                        ssid = pkt[ie_offset+2:ie_offset+2+ln]
                                        try:
                                            ssid_s = ssid.decode('utf-8', errors='replace')
                                            if ssid_s not in ssid_seen:
                                                ssid_seen.add(ssid_s)
                                                print(f'  SSID: {ssid_s!r}')
                                        except Exception:
                                            pass
                                    break
                                ie_offset += 2 + ln
                                if ln == 0:
                                    break
        except Exception as e:
            pass
    pos += blen
    if pos > 50_000_000:
        break

print(f'\nTotal packets: {total_packets}')
print(f'Packets matching our BSSID: {match_bssid}')
print(f'TCP 5555 packets: {match_5555}')

if tcp_5555_streams:
    print(f'\nUnique TCP payloads (first 200 bytes each):')
    seen = set()
    for ts, payload in tcp_5555_streams[:50]:
        key = payload[:200]
        if key in seen:
            continue
        seen.add(key)
        try:
            txt = payload.decode('utf-8', errors='replace')[:200]
        except Exception:
            txt = payload.hex()[:400]
        print(f'  ts={ts} {txt!r}')
