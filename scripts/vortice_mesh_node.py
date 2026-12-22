#!/usr/bin/env python3
"""
vortice_mesh_node.py - Full painlessMesh-compatible node for Vortice 12443.

Features:
- TCP 5555 connection with auto-reconnect
- node sync (type 5/6) with topology tree
- time sync (type 4, msg 0/1/2) with NTP offset calculation
- time delay (type 3)
- broadcast (type 8) / single (type 9) send + receive
- full message logging (raw + parsed + app payloads)
- topology tracking
- command-line control interface

Usage:
  python vortice_mesh_node.py [--node-id N] [--log DIR] [--duration S]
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

TIME_SYNC_ERROR = -1
TIME_SYNC_REQUEST = 0
TIME_REQUEST = 1
TIME_REPLY = 2

NODE_SYNC_INTERVAL = 60.0
TIME_SYNC_INTERVAL = 60.0
TIME_SYNC_ACCURACY = 5000


class VorticeMeshNode:
    def __init__(self, node_id, log_dir):
        self.node_id = node_id & 0xFFFFFFFF
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.raw_log = open(os.path.join(log_dir, "raw_frames.log"), "ab", buffering=0)
        self.msg_log = open(os.path.join(log_dir, "messages.log"), "a", buffering=1)
        self.app_log = open(os.path.join(log_dir, "app_messages.log"), "a", buffering=1)
        self.sock = None
        self.time_offset = 0
        self.last_node_sync_sent = 0
        self.last_time_sync_sent = 0
        self.device_node_id = None
        self.device_tree = None
        self.msg_count = 0
        self.app_messages = []
        self.running = True
        self.connected = False
        self.connected_since = 0
        self.last_recv = 0
        self.on_app_message = None  # callback(msg_type, from_id, dest, payload)

    def node_time(self):
        return (int(time.monotonic() * 1_000_000) + self.time_offset) & 0xFFFFFFFF

    def clock_offset(self, t0, t1, t2, t3):
        offset = ((t1 - t0) // 2) + ((t2 - t3) // 2)
        if 4 < offset < 500_000:
            offset = offset // 4
        return offset

    def log(self, direction, raw_bytes, parsed=None):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        self.raw_log.write(f"{ts} {direction} {raw_bytes!r}\n".encode("utf-8", "replace"))
        if parsed is not None:
            self.msg_log.write(f"{ts} {direction} {json.dumps(parsed)}\n")
        print(f"[{ts}] {direction} {raw_bytes!r}", flush=True)

    def send_json(self, obj):
        data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
        self.sock.sendall(data)
        self.log("SEND", data, obj)
        return data

    def send_broadcast(self, msg_str):
        return self.send_json({"type": BROADCAST, "dest": 0, "from": self.node_id, "msg": msg_str})

    def send_single(self, dest, msg_str):
        return self.send_json({"type": SINGLE, "dest": dest, "from": self.node_id, "msg": msg_str})

    def recv_frames(self, timeout=1.0):
        self.sock.settimeout(timeout)
        frames = []
        try:
            data = self.sock.recv(65536)
            if not data:
                return None
            for f in data.split(b"\x00"):
                if f.strip():
                    frames.append(f)
        except socket.timeout:
            pass
        return frames

    def handle_frame(self, raw):
        self.msg_count += 1
        self.last_recv = time.time()
        try:
            j = json.loads(raw)
        except Exception:
            self.log("RECV", raw)
            return
        self.log("RECV", raw, j)

        t = j.get("type")
        if self.device_node_id is None and j.get("from"):
            self.device_node_id = j.get("from")
            print(f"  [learned device nodeId={self.device_node_id}]", flush=True)

        if t == NODE_SYNC_REQUEST:
            self.handle_node_sync_request(j)
        elif t == NODE_SYNC_REPLY:
            self.handle_node_sync_reply(j)
        elif t == TIME_SYNC:
            self.handle_time_sync(j)
        elif t == TIME_DELAY:
            self.handle_time_delay(j)
        elif t in (BROADCAST, SINGLE):
            self.handle_app_message(j)
        else:
            pass

    def handle_node_sync_request(self, j):
        reply = {
            "nodeId": self.node_id,
            "type": NODE_SYNC_REPLY,
            "dest": j.get("from", 0),
            "from": self.node_id,
        }
        self.send_json(reply)
        self.device_tree = j
        self.last_time_sync_sent = time.time() - TIME_SYNC_INTERVAL + 10

    def handle_node_sync_reply(self, j):
        self.device_tree = j

    def handle_time_sync(self, j):
        msg = j.get("msg", {})
        mtype = msg.get("type")
        if mtype == TIME_SYNC_REQUEST:
            reply = {
                "type": TIME_SYNC,
                "dest": j.get("from", 0),
                "from": self.node_id,
                "msg": {"type": TIME_REQUEST, "t0": self.node_time()},
            }
            self.send_json(reply)
        elif mtype == TIME_REQUEST:
            received_at = self.node_time()
            reply = {
                "type": TIME_SYNC,
                "dest": j.get("from", 0),
                "from": self.node_id,
                "msg": {
                    "type": TIME_REPLY,
                    "t0": msg.get("t0", 0),
                    "t1": received_at,
                    "t2": self.node_time(),
                },
            }
            self.send_json(reply)
        elif mtype == TIME_REPLY:
            t3 = self.node_time()
            offset = self.clock_offset(msg.get("t0", 0), msg.get("t1", 0),
                                       msg.get("t2", 0), t3)
            self.time_offset += offset
            print(f"  [time sync] offset={offset}us total={self.time_offset}us", flush=True)

    def handle_time_delay(self, j):
        msg = j.get("msg", {})
        mtype = msg.get("type")
        if mtype == TIME_REQUEST:
            received_at = self.node_time()
            reply = {
                "type": TIME_DELAY,
                "dest": j.get("from", 0),
                "from": self.node_id,
                "msg": {
                    "type": TIME_REPLY,
                    "t0": msg.get("t0", 0),
                    "t1": received_at,
                    "t2": self.node_time(),
                },
            }
            self.send_json(reply)

    def handle_app_message(self, j):
        entry = {
            "ts": datetime.now().isoformat(),
            "type": j.get("type"),
            "from": j.get("from"),
            "dest": j.get("dest"),
            "msg": j.get("msg"),
        }
        self.app_messages.append(entry)
        self.app_log.write(json.dumps(entry) + "\n")
        print(f"  *** APP MESSAGE: {json.dumps(entry)}", flush=True)
        if self.on_app_message:
            self.on_app_message(j.get("type"), j.get("from"), j.get("dest"), j.get("msg"))

    def periodic_tasks(self):
        now = time.time()
        if now - self.last_node_sync_sent >= NODE_SYNC_INTERVAL:
            self.last_node_sync_sent = now
            self.send_json({
                "nodeId": self.node_id,
                "type": NODE_SYNC_REQUEST,
                "dest": 0,
                "from": self.node_id,
            })
        if now - self.last_time_sync_sent >= TIME_SYNC_INTERVAL:
            self.last_time_sync_sent = now
            if self.device_node_id is None:
                return
            if self.node_id < self.device_node_id:
                req = {
                    "type": TIME_SYNC,
                    "dest": self.device_node_id,
                    "from": self.node_id,
                    "msg": {"type": TIME_REQUEST, "t0": self.node_time()},
                }
            else:
                req = {
                    "type": TIME_SYNC,
                    "dest": self.device_node_id,
                    "from": self.node_id,
                    "msg": {"type": TIME_SYNC_REQUEST},
                }
            self.send_json(req)

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(1.0)
        self.sock.connect((HOST, PORT))
        self.connected = True
        self.connected_since = time.time()
        self.last_node_sync_sent = 0
        self.last_time_sync_sent = time.time() - TIME_SYNC_INTERVAL + 10
        print(f"connected at {datetime.now().isoformat()}")

    def run(self, duration=0):
        start = time.time()
        print(f"mesh node starting: nodeId={self.node_id} (0x{self.node_id:08X}) -> {HOST}:{PORT}")
        while self.running:
            if duration and time.time() - start >= duration:
                break
            try:
                self.connect()
                while self.running:
                    if duration and time.time() - start >= duration:
                        break
                    frames = self.recv_frames(timeout=1.0)
                    if frames is None:
                        print("connection closed by device")
                        break
                    for f in frames:
                        self.handle_frame(f)
                    self.periodic_tasks()
            except (ConnectionRefusedError, OSError) as e:
                print(f"connect failed: {e}, retrying in 5s")
                time.sleep(5)
            finally:
                self.connected = False
                if self.sock:
                    try:
                        self.sock.close()
                    except OSError:
                        pass
                    self.sock = None
        print(f"done. {self.msg_count} messages, {len(self.app_messages)} app messages")
        self.raw_log.close()
        self.msg_log.close()
        self.app_log.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--node-id", type=lambda x: int(x, 0), default=0x12345678)
    ap.add_argument("--duration", type=float, default=0)
    ap.add_argument("--log", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "captures", "mesh-node"))
    args = ap.parse_args()
    node = VorticeMeshNode(args.node_id, args.log)
    try:
        node.run(args.duration)
    except KeyboardInterrupt:
        print("interrupted")


if __name__ == "__main__":
    main()
