#!/usr/bin/env python3
"""
targeted_fuzz.py - Phase 10: targeted fuzzing with real observed formats as seeds.

Tests protocol structures suggested by actual evidence:
- type 8 vs type 9 with valid S/M
- from/dest combinations
- payload length boundaries
- CR/LF semantics
- multiple commands in one payload
- command concatenation
- duplicate commands
- replay of real captured messages
- stale state messages
- source node substitution
- destination substitution
- commands around synchronization boundaries

Usage:
  python targeted_fuzz.py --node-id 0x1234C001 --log captures/targeted
"""

import json
import os
import socket
import time
from datetime import datetime

HOST = "10.77.99.1"
PORT = 5555

TIME_SYNC = 4
NODE_SYNC_REQUEST = 5
NODE_SYNC_REPLY = 6
BROADCAST = 8
SINGLE = 9

DEVICE = 1367035235


class TargetedFuzz:
    def __init__(self, node_id, log_dir):
        self.node_id = node_id & 0xFFFFFFFF
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.logfile = open(os.path.join(log_dir, "fuzz.log"), "a", buffering=1)
        self.sock = None
        self.responses = []

    def log(self, msg):
        line = f"{datetime.now().strftime('%H:%M:%S.%f')[:-3]} {msg}"
        print(line, flush=True)
        self.logfile.write(line + "\n")

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(0.5)
        self.sock.connect((HOST, PORT))
        self.log(f"connected as 0x{self.node_id:08X}")

    def send_raw(self, data):
        self.sock.sendall(data)
        self.log(f"SEND: {data!r}")

    def drain(self, wait=1.5):
        end = time.time() + wait
        got = []
        buf = b""
        while time.time() < end:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    self.log("connection closed")
                    break
                buf += chunk
                while b"\x00" in buf:
                    frame, buf = buf.split(b"\x00", 1)
                    try:
                        obj = json.loads(frame.decode("utf-8", "replace"))
                    except Exception:
                        obj = {"raw": frame.decode("utf-8", "replace")}
                    got.append(obj)
                    self.log(f"RECV: {frame!r}")
                    self.handle(obj)
            except socket.timeout:
                continue
            except OSError as e:
                self.log(f"socket error: {e}")
                break
        return got

    def handle(self, obj):
        t = obj.get("type")
        if t == NODE_SYNC_REQUEST:
            self.send_raw(json.dumps({"nodeId": self.node_id, "type": NODE_SYNC_REPLY,
                                      "dest": obj.get("from", 0), "from": self.node_id},
                                     separators=(",", ":")).encode() + b"\x00")
        elif t == TIME_SYNC:
            msg = obj.get("msg", {})
            if isinstance(msg, dict) and msg.get("type") == 0:
                self.send_raw(json.dumps({"type": TIME_SYNC, "dest": obj.get("from", 0),
                                          "from": self.node_id,
                                          "msg": {"type": 1, "t0": int(time.monotonic() * 1e6) & 0xFFFFFFFF}},
                                         separators=(",", ":")).encode() + b"\x00")

    def test(self, label, raw_bytes):
        self.log(f"=== TEST: {label} ===")
        self.send_raw(raw_bytes)
        got = self.drain(1.5)
        interesting = [g for g in got if g.get("type") not in (NODE_SYNC_REQUEST, TIME_SYNC)]
        if interesting:
            self.log(f"  *** RESPONSE: {interesting}")
            self.responses.append((label, interesting))
        else:
            self.log("  (no response)")

    def run(self):
        self.connect()
        self.log("waiting for registration...")
        self.drain(12)

        # 1. type 8 vs type 9 with valid S/M (from our node)
        for t, tname in [(BROADCAST, "broadcast"), (SINGLE, "single")]:
            for cmd in ["S1\r", "S5\r", "M0\r", "M3\r"]:
                obj = {"type": t, "dest": DEVICE if t == SINGLE else 0,
                       "from": self.node_id, "msg": cmd}
                self.test(f"{tname} {cmd!r}", json.dumps(obj, separators=(",", ":")).encode() + b"\x00")

        # 2. from/dest combinations
        combos = [
            ("from=0", {"type": BROADCAST, "dest": 0, "from": 0, "msg": "S3\r"}),
            ("from=device", {"type": BROADCAST, "dest": 0, "from": DEVICE, "msg": "S3\r"}),
            ("dest=device single", {"type": SINGLE, "dest": DEVICE, "from": self.node_id, "msg": "S3\r"}),
            ("dest=0 single", {"type": SINGLE, "dest": 0, "from": self.node_id, "msg": "S3\r"}),
            ("dest=random single", {"type": SINGLE, "dest": 0xDEADBEEF, "from": self.node_id, "msg": "S3\r"}),
        ]
        for label, obj in combos:
            self.test(label, json.dumps(obj, separators=(",", ":")).encode() + b"\x00")

        # 3. payload length boundaries
        for n in [0, 1, 2, 3, 4, 8, 16, 32, 64, 128, 256, 512, 1024]:
            payload = "A" * n
            obj = {"type": BROADCAST, "dest": 0, "from": self.node_id, "msg": payload}
            self.test(f"length {n}", json.dumps(obj, separators=(",", ":")).encode() + b"\x00")

        # 4. CR/LF semantics
        for variant in ["S3\r", "S3\n", "S3\r\n", "S3", "S3\r\r", "S3\n\n", "S3\r\n\r\n", "S3\rS3\r"]:
            obj = {"type": BROADCAST, "dest": 0, "from": self.node_id, "msg": variant}
            self.test(f"crlf {variant!r}", json.dumps(obj, separators=(",", ":")).encode() + b"\x00")

        # 5. multiple commands / concatenation
        for seq in ["S1\rS2\r", "S1\rM0\r", "M0\rS1\r", "S1S2", "S1\rS2", "S1\r\nS2\r\n"]:
            obj = {"type": BROADCAST, "dest": 0, "from": self.node_id, "msg": seq}
            self.test(f"seq {seq!r}", json.dumps(obj, separators=(",", ":")).encode() + b"\x00")

        # 6. duplicate commands (rapid)
        for i in range(5):
            obj = {"type": BROADCAST, "dest": 0, "from": self.node_id, "msg": "S3\r"}
            self.test(f"dup {i}", json.dumps(obj, separators=(",", ":")).encode() + b"\x00")

        # 7. replay of real captured messages (device's own broadcasts)
        replays = [
            '{"type":8,"dest":0,"from":1367035235,"msg":"S2\\r"}',
            '{"type":8,"dest":0,"from":1367035235,"msg":"M0\\r"}',
            '{"nodeId":1367035235,"subs":[{"nodeId":305419896}],"type":5,"dest":0,"from":1367035235}',
        ]
        for r in replays:
            self.test(f"replay {r[:40]}", r.encode() + b"\x00")

        # 8. stale state messages (old speed after new speed)
        obj = {"type": BROADCAST, "dest": 0, "from": self.node_id, "msg": "S5\r"}
        self.test("set S5", json.dumps(obj, separators=(",", ":")).encode() + b"\x00")
        time.sleep(0.5)
        obj = {"type": BROADCAST, "dest": 0, "from": self.node_id, "msg": "S1\r"}
        self.test("stale S1 after S5", json.dumps(obj, separators=(",", ":")).encode() + b"\x00")

        # 9. source node substitution (valid command from different registered nodes)
        for fake_from in [0x1234C002, 0x1234C003, 0xFFFFFFFF, 0x00000001]:
            obj = {"type": BROADCAST, "dest": 0, "from": fake_from, "msg": "S3\r"}
            self.test(f"from={fake_from:08X}", json.dumps(obj, separators=(",", ":")).encode() + b"\x00")

        # 10. commands around sync boundaries (send right after node sync)
        self.log("waiting for next node sync...")
        self.drain(65)
        obj = {"type": BROADCAST, "dest": 0, "from": self.node_id, "msg": "S2\r"}
        self.test("S2 right after sync", json.dumps(obj, separators=(",", ":")).encode() + b"\x00")

        self.log("=== FUZZ COMPLETE ===")
        self.log(f"Total interesting responses: {len(self.responses)}")
        for r in self.responses:
            self.log(f"  {r}")


if __name__ == "__main__":
    fz = TargetedFuzz(0x1234C001, "captures/targeted")
    fz.run()
