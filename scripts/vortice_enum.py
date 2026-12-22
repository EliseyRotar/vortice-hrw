#!/usr/bin/env python3
"""
vortice_enum.py - Systematic command enumeration for Vortice 12443.

Sends candidate application commands via type 8 broadcast and type 9 single,
captures all responses, logs everything with timestamps.

Usage:
  python vortice_enum.py --mode commands   # enumerate command letters
  python vortice_enum.py --mode queries    # test query forms
  python vortice_enum.py --mode single     # test SINGLE vs BROADCAST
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
BROADCAST = 8
SINGLE = 9

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "captures", "enum")


class EnumClient:
    def __init__(self, node_id):
        self.node_id = node_id & 0xFFFFFFFF
        os.makedirs(LOG_DIR, exist_ok=True)
        self.logfile = open(os.path.join(LOG_DIR, "enum.log"), "a", buffering=1)
        self.sock = None
        self.device_node_id = None

    def log(self, msg):
        line = f"{time.strftime('%H:%M:%S')} {msg}"
        print(line, flush=True)
        self.logfile.write(line + "\n")

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(1.0)
        self.sock.connect((HOST, PORT))
        self.log(f"connected as node 0x{self.node_id:08X}")

    def send_json(self, obj):
        data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
        self.sock.sendall(data)
        self.log(f"SEND: {data!r}")

    def recv_until(self, wait):
        end = time.time() + wait
        msgs = []
        while time.time() < end:
            try:
                d = self.sock.recv(65536)
                if d:
                    for m in d.split(b"\x00"):
                        if m.strip():
                            msgs.append(m)
                else:
                    return msgs, True
            except socket.timeout:
                pass
        return msgs, False

    def maintain(self, wait):
        """Ack node sync + respond to time sync."""
        end = time.time() + wait
        while time.time() < end:
            msgs, closed = self.recv_until(1)
            for m in msgs:
                self.log(f"RECV: {m!r}")
                j = json.loads(m)
                if self.device_node_id is None and j.get("from"):
                    self.device_node_id = j.get("from")
                if j.get("type") == NODE_SYNC_REQUEST:
                    self.send_json({"nodeId": self.node_id, "type": NODE_SYNC_REPLY,
                                    "dest": j.get("from", 0), "from": self.node_id})
                elif j.get("type") == TIME_SYNC and j.get("msg", {}).get("type") == 0:
                    self.send_json({"type": TIME_SYNC, "dest": j.get("from", 0),
                                    "from": self.node_id,
                                    "msg": {"type": 1, "t0": int(time.monotonic() * 1000000) % (2**32)}})
            if closed:
                return False
        return True

    def register(self):
        self.send_json({"nodeId": self.node_id, "type": NODE_SYNC_REQUEST,
                        "dest": 0, "from": self.node_id})
        self.maintain(3)

    def send_cmd(self, payload, use_single=False):
        if use_single:
            self.send_json({"type": SINGLE, "dest": self.device_node_id or 1367035235,
                            "from": self.node_id, "msg": payload})
        else:
            self.send_json({"type": BROADCAST, "dest": 0,
                            "from": self.node_id, "msg": payload})

    def run_commands(self, commands, wait=6, use_single=False):
        self.connect()
        self.register()
        for cmd in commands:
            self.log(f"=== CMD: {cmd!r} ===")
            try:
                self.send_cmd(cmd, use_single)
                if not self.maintain(wait):
                    self.log("connection lost, reconnecting")
                    self.connect()
                    self.register()
            except (ConnectionResetError, OSError) as e:
                self.log(f"send failed: {e}, reconnecting")
                self.connect()
                self.register()
        self.sock.close()
        self.logfile.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["commands", "queries", "single"], default="commands")
    ap.add_argument("--node-id", type=lambda x: int(x, 0), default=0x12345710)
    args = ap.parse_args()

    client = EnumClient(args.node_id)

    if args.mode == "commands":
        # letters A-Z with digits 0-5, plus multi-digit and lowercase variants
        cmds = []
        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            for digit in "012345":
                cmds.append(f"{letter}{digit}\r")
        client.run_commands(cmds, wait=3)
    elif args.mode == "queries":
        cmds = [
            "S\r", "M\r", "S?\r", "M?\r", "?\r", "??\r",
            "STATUS\r", "status\r", "GET\r", "get\r", "INFO\r", "info\r",
            "VER\r", "VERSION\r", "version\r", "ID\r", "id\r",
            "TEMP\r", "temp\r", "HUM\r", "hum\r", "LIGHT\r", "light\r",
            "LUX\r", "lux\r", "FILTER\r", "filter\r", "TIME\r", "time\r",
            "UPTIME\r", "uptime\r", "STATE\r", "state\r", "ALL\r", "all\r",
            "S0\r", "M4\r", "M5\r", "S6\r", "S9\r",
            "S1\n", "S1\r\n", "S1", "s1\r", "S 1\r", "S1 \r",
        ]
        client.run_commands(cmds, wait=5)
    elif args.mode == "single":
        cmds = ["S1\r", "S3\r", "S5\r", "M0\r", "M1\r"]
        client.run_commands(cmds, wait=6, use_single=True)


if __name__ == "__main__":
    main()
