#!/usr/bin/env python3
"""
ir_timed_capture.py - Timed mesh capture for IR button mapping.

Captures ALL mesh traffic for a fixed duration with millisecond timestamps.
The user presses IR buttons at pre-agreed times; afterwards we correlate.

Usage:
  python ir_timed_capture.py --node-id 0x12345799 --log captures/ir-session --duration 600
"""

import argparse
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


class TimedCapture:
    def __init__(self, node_id, log_dir):
        self.node_id = node_id & 0xFFFFFFFF
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.app_log = open(os.path.join(log_dir, "app_messages.log"), "a", buffering=1)
        self.raw_log = open(os.path.join(log_dir, "raw.log"), "a", buffering=1)
        self.sock = None
        self.running = True

    def log(self, msg):
        line = f"{datetime.now().strftime('%H:%M:%S.%f')[:-3]} {msg}"
        print(line, flush=True)
        self.raw_log.write(line + "\n")

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(0.5)
        self.sock.connect((HOST, PORT))
        self.log(f"connected as node 0x{self.node_id:08X}")

    def send_json(self, obj):
        data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
        self.sock.sendall(data)

    def run(self, duration):
        self.connect()
        end = time.time() + duration
        buf = b""
        while self.running and time.time() < end:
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
                        self.log(f"UNPARSEABLE: {frame!r}")
                        continue
                    self.log(f"RECV: {frame!r}")
                    t = obj.get("type")
                    if t == NODE_SYNC_REQUEST:
                        self.send_json({"nodeId": self.node_id, "type": NODE_SYNC_REPLY,
                                        "dest": obj.get("from", 0), "from": self.node_id})
                    elif t == TIME_SYNC:
                        msg = obj.get("msg", {})
                        if isinstance(msg, dict) and msg.get("type") == 0:
                            self.send_json({"type": TIME_SYNC, "dest": obj.get("from", 0),
                                            "from": self.node_id,
                                            "msg": {"type": 1, "t0": int(time.monotonic() * 1e6) & 0xFFFFFFFF}})
                    elif t in (8, 9):
                        # app message: log to app_messages.log
                        entry = {"ts": datetime.now().isoformat(), "type": t,
                                 "from": obj.get("from"), "dest": obj.get("dest"),
                                 "msg": obj.get("msg")}
                        self.app_log.write(json.dumps(entry) + "\n")
                        self.app_log.flush()
                        print(f"*** APP MSG: {entry}", flush=True)
            except socket.timeout:
                continue
            except OSError as e:
                self.log(f"socket error: {e}")
                break
        self.log("capture complete")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--node-id", type=lambda x: int(x, 0), default=0x12345799)
    ap.add_argument("--log", default="captures/ir-session")
    ap.add_argument("--duration", type=int, default=600)
    args = ap.parse_args()
    cap = TimedCapture(args.node_id, args.log)
    cap.run(args.duration)


if __name__ == "__main__":
    main()
