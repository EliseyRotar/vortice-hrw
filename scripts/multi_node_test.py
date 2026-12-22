#!/usr/bin/env python3
"""
multi_node_test.py - Phase 9: multiple software nodes topology test.

Connects 3 fake nodes simultaneously, observes topology tree evolution,
tests broadcast relay between nodes, and SINGLE routing.

Usage:
  python multi_node_test.py --log captures/multinode
"""

import json
import os
import socket
import threading
import time
from datetime import datetime

HOST = "10.77.99.1"
PORT = 5555

TIME_SYNC = 4
NODE_SYNC_REQUEST = 5
NODE_SYNC_REPLY = 6
BROADCAST = 8
SINGLE = 9

NODE_IDS = [0x1234A001, 0x1234A002]


class FakeNode(threading.Thread):
    def __init__(self, node_id, log_dir, name):
        super().__init__(daemon=True)
        self.node_id = node_id
        self.name = name
        self.log = open(os.path.join(log_dir, f"node_{name}.log"), "a", buffering=1)
        self.sock = None
        self.running = True
        self.received = []  # (ts, from, type, msg)

    def logline(self, msg):
        self.log.write(f"{datetime.now().strftime('%H:%M:%S.%f')[:-3]} {msg}\n")
        self.log.flush()

    def send(self, obj):
        data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
        try:
            self.sock.sendall(data)
            self.logline(f"SEND: {data!r}")
        except OSError as e:
            self.logline(f"SEND FAIL: {e}")

    def run(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(0.5)
        try:
            self.sock.connect((HOST, PORT))
            self.logline(f"connected as 0x{self.node_id:08X}")
        except OSError as e:
            self.logline(f"connect failed: {e}")
            return
        buf = b""
        while self.running:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    self.logline("closed by peer")
                    break
                buf += chunk
                while b"\x00" in buf:
                    frame, buf = buf.split(b"\x00", 1)
                    try:
                        obj = json.loads(frame.decode("utf-8", "replace"))
                    except Exception:
                        continue
                    self.logline(f"RECV: {frame!r}")
                    t = obj.get("type")
                    if t == NODE_SYNC_REQUEST:
                        self.send({"nodeId": self.node_id, "type": NODE_SYNC_REPLY,
                                   "dest": obj.get("from", 0), "from": self.node_id})
                    elif t == TIME_SYNC:
                        msg = obj.get("msg", {})
                        if isinstance(msg, dict) and msg.get("type") == 0:
                            self.send({"type": TIME_SYNC, "dest": obj.get("from", 0),
                                       "from": self.node_id,
                                       "msg": {"type": 1, "t0": int(time.monotonic() * 1e6) & 0xFFFFFFFF}})
                    elif t in (BROADCAST, SINGLE):
                        self.received.append((time.time(), obj.get("from"), t, obj.get("msg")))
            except socket.timeout:
                continue
            except OSError as e:
                self.logline(f"socket error: {e}")
                break

    def broadcast(self, msg):
        self.send({"type": BROADCAST, "dest": 0, "from": self.node_id, "msg": msg})

    def single(self, dest, msg):
        self.send({"type": SINGLE, "dest": dest, "from": self.node_id, "msg": msg})


def main():
    log_dir = "captures/multinode"
    os.makedirs(log_dir, exist_ok=True)
    nodes = [FakeNode(nid, log_dir, f"{i+1}") for i, nid in enumerate(NODE_IDS)]
    for n in nodes:
        n.start()
    time.sleep(15)  # let all register

    print("=== topology after 15s ===")
    time.sleep(5)

    # Test 1: node1 broadcasts, check node2/node3 receive relay
    print("=== TEST 1: node1 broadcast S3 ===")
    nodes[0].broadcast("S3\r")
    time.sleep(3)
    for n in nodes[1:]:
        print(f"  {n.name} received: {n.received[-3:] if n.received else 'NOTHING'}")

    # Test 2: node2 SINGLE to device
    print("=== TEST 2: node2 SINGLE M1 to device ===")
    nodes[1].single(1367035235, "M1\r")
    time.sleep(3)
    for n in nodes:
        print(f"  {n.name} received: {n.received[-3:] if n.received else 'NOTHING'}")

    # Test 3: node2 SINGLE to node1 (node-to-node routing)
    print("=== TEST 3: node2 SINGLE to node1 ===")
    nodes[1].single(NODE_IDS[0], "HELLO\r")
    time.sleep(3)
    print(f"  node1 received: {nodes[0].received[-3:] if nodes[0].received else 'NOTHING'}")

    # Test 4: duplicate nodeId (node4 with same id as node1)
    print("=== TEST 4: duplicate nodeId ===")
    dup = FakeNode(NODE_IDS[0], log_dir, "dup")
    dup.start()
    time.sleep(12)
    print(f"  dup alive: {dup.is_alive()}")

    # Test 5: node1 broadcast, check device relays to all
    print("=== TEST 5: node1 broadcast M0 ===")
    nodes[0].broadcast("M0\r")
    time.sleep(3)
    for n in nodes[1:]:
        print(f"  {n.name} received: {n.received[-3:] if n.received else 'NOTHING'}")

    print("=== DONE ===")
    time.sleep(2)
    for n in nodes:
        n.running = False
    dup.running = False


if __name__ == "__main__":
    main()
