#!/usr/bin/env python3
"""
ir_mesh_differential.py - IR remote button -> mesh traffic differential capture.

For each physical IR button press, captures all mesh traffic BEFORE/AFTER
and produces a report highlighting every changed field.

Usage:
  python ir_mesh_differential.py --node-id 0x12345750 --log captures/ir-diff
  python ir_mesh_differential.py --node-id 0x12345750 --log captures/ir-diff --button "AUTO NIGHT"

Interactive mode: type the button name + ENTER when you press it.
The tool records a 10s baseline, then waits for you to press the button,
captures 30s after, and diffs the traffic.
"""

import argparse
import json
import os
import socket
import sys
import time
from datetime import datetime

HOST = "10.77.99.1"
PORT = 5555

TIME_DELAY = 3
TIME_SYNC = 4
NODE_SYNC_REQUEST = 5
NODE_SYNC_REPLY = 6
CONTROL = 7
BROADCAST = 8
SINGLE = 9

TYPE_NAMES = {
    0: "TIME_SYNC_REQUEST",
    1: "TIME_REQUEST",
    2: "TIME_REPLY",
    3: "TIME_DELAY",
    4: "TIME_SYNC",
    5: "NODE_SYNC_REQUEST",
    6: "NODE_SYNC_REPLY",
    7: "CONTROL",
    8: "BROADCAST",
    9: "SINGLE",
    10: "OTA_ANNOUNCE",
    11: "OTA_DATA_REQUEST",
    12: "OTA_DATA",
}


class IRDifferential:
    def __init__(self, node_id, log_dir):
        self.node_id = node_id & 0xFFFFFFFF
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.raw = open(os.path.join(log_dir, "raw.log"), "a", buffering=1)
        self.report = open(os.path.join(log_dir, "report.md"), "a", buffering=1)
        self.sock = None
        self.device_node_id = None
        self.running = True
        self.events = []  # (ts, direction, parsed)

    def log(self, msg):
        line = f"{datetime.now().strftime('%H:%M:%S.%f')[:-3]} {msg}"
        print(line, flush=True)
        self.raw.write(line + "\n")

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(0.5)
        self.sock.connect((HOST, PORT))
        self.log(f"connected as node 0x{self.node_id:08X}")

    def send_json(self, obj):
        data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
        self.sock.sendall(data)
        self.events.append((time.time(), "SEND", obj))
        self.log(f"SEND: {data!r}")

    def recv_loop(self):
        buf = b""
        while self.running:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    self.log("connection closed by device")
                    break
                buf += chunk
                while b"\x00" in buf:
                    frame, buf = buf.split(b"\x00", 1)
                    try:
                        obj = json.loads(frame.decode("utf-8", "replace"))
                    except Exception:
                        self.log(f"UNPARSEABLE: {frame!r}")
                        continue
                    self.events.append((time.time(), "RECV", obj))
                    self.log(f"RECV: {frame!r}")
                    self.handle(obj)
            except socket.timeout:
                continue
            except OSError as e:
                self.log(f"socket error: {e}")
                break

    def handle(self, obj):
        t = obj.get("type")
        if t == NODE_SYNC_REQUEST:
            reply = {"nodeId": self.node_id, "type": NODE_SYNC_REPLY,
                     "dest": obj.get("from", 0), "from": self.node_id}
            self.send_json(reply)
        elif t == TIME_SYNC:
            msg = obj.get("msg", {})
            if isinstance(msg, dict) and msg.get("type") == 0:
                reply = {"type": TIME_SYNC, "dest": obj.get("from", 0),
                         "from": self.node_id,
                         "msg": {"type": 1, "t0": int(time.monotonic() * 1e6) & 0xFFFFFFFF}}
                self.send_json(reply)

    def snapshot(self):
        return list(self.events)

    def diff(self, before, after, label):
        """Compare two event lists, return changed/new events."""
        before_set = set()
        for ts, d, obj in before:
            before_set.add((d, json.dumps(obj, sort_keys=True)))
        new_events = []
        for ts, d, obj in after:
            key = (d, json.dumps(obj, sort_keys=True))
            if key not in before_set:
                new_events.append((ts, d, obj))
        return new_events

    def write_report(self, label, before, after, new_events):
        self.report.write(f"\n## BUTTON: {label}  ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\n\n")
        self.report.write(f"Baseline events: {len(before)}, after events: {len(after)}, NEW events: {len(new_events)}\n\n")
        if not new_events:
            self.report.write("**NO NEW MESH TRAFFIC**\n")
            return
        self.report.write("| Time | Dir | Type | From | Dest | Msg |\n")
        self.report.write("|------|-----|------|------|------|-----|\n")
        for ts, d, obj in new_events:
            t = obj.get("type", "?")
            tname = TYPE_NAMES.get(t, str(t))
            msg = obj.get("msg", "")
            if isinstance(msg, dict):
                msg = json.dumps(msg, sort_keys=True)
            self.report.write(
                f"| {datetime.fromtimestamp(ts).strftime('%H:%M:%S.%f')[:-3]} "
                f"| {d} | {tname} | {obj.get('from', '?')} | {obj.get('dest', '?')} | `{msg}` |\n")
        self.report.flush()

    def run_interactive(self):
        self.connect()
        import threading
        t = threading.Thread(target=self.recv_loop, daemon=True)
        t.start()
        print("\n=== IR DIFFERENTIAL CAPTURE ===")
        print("For each button: press the IR button, then type its name and press ENTER.")
        print("Type 'quit' to exit.\n")
        while True:
            label = input("> ").strip()
            if label.lower() in ("quit", "exit", "q"):
                break
            if not label:
                continue
            # baseline 10s
            print(f"[{label}] capturing 10s baseline...")
            time.sleep(10)
            before = self.snapshot()
            print(f"[{label}] baseline done ({len(before)} events). PRESS THE BUTTON NOW.")
            # wait for user to press button: 30s window
            time.sleep(30)
            after = self.snapshot()
            new_events = self.diff(before, after, label)
            self.write_report(label, before, after, new_events)
            print(f"[{label}] captured. NEW events: {len(new_events)}")
            if new_events:
                for ts, d, obj in new_events:
                    print(f"  {d} {TYPE_NAMES.get(obj.get('type'), obj.get('type'))} "
                          f"from={obj.get('from')} dest={obj.get('dest')} msg={obj.get('msg')!r}")
            else:
                print("  (no new mesh traffic)")
        self.running = False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--node-id", type=lambda x: int(x, 0), default=0x12345750)
    ap.add_argument("--log", default="captures/ir-diff")
    args = ap.parse_args()
    tool = IRDifferential(args.node_id, args.log)
    tool.run_interactive()


if __name__ == "__main__":
    main()
