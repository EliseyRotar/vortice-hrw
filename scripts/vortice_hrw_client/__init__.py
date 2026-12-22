#!/usr/bin/env python3
"""
vortice_hrw_client - Software-only client for VORTICE VORT HRW MONO EVO HCS WiFi.

Implements the painlessMesh-compatible protocol discovered on the real device:
- TCP 5555, null-terminated JSON
- node registration (type 5/6), time sync (type 4), time delay (type 3)
- application control: speed S1-S5, mode M0-M3 (type 8 broadcast)
- state tracking from device broadcasts

Usage:
    from vortice_hrw_client import VorticeHRWClient
    c = VorticeHRWClient(node_id=0x12345678)
    c.connect()
    c.set_speed(3)
    c.set_mode(0)
    print(c.speed, c.mode)
"""

import json
import socket
import threading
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

TIME_SYNC_REQUEST = 0
TIME_REQUEST = 1
TIME_REPLY = 2

NODE_SYNC_INTERVAL = 60.0
TIME_SYNC_INTERVAL = 60.0

SPEED_NAMES = {1: "night", 2: "quiet", 3: "performance",
               4: "high_performance", 5: "boost"}
MODE_NAMES = {0: "recovery", 1: "intake", 2: "extraction",
              3: "natural_ventilation"}


class UnsupportedCapability(Exception):
    """Raised when a capability is not exposed by the device firmware."""


class VorticeHRWClient:
    def __init__(self, node_id=0x12345678, host=HOST, port=PORT,
                 on_state_change=None, log=None):
        self.node_id = node_id & 0xFFFFFFFF
        self.host = host
        self.port = port
        self.on_state_change = on_state_change
        self.log = log or (lambda msg: None)
        self.sock = None
        self.connected = False
        self.connected_since = None
        self.last_recv = None
        self.device_node_id = None
        self.topology = []
        self.time_offset = 0
        self._last_node_sync = 0
        self._last_time_sync = 0
        self._stop = False
        self._thread = None
        self._lock = threading.Lock()

        # device-reported state
        self.speed = None
        self.mode = None

    # ---- connection ----
    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(1.0)
        self.sock.connect((self.host, self.port))
        self.connected = True
        self.connected_since = time.time()
        self._last_node_sync = 0
        self._last_time_sync = time.time() - TIME_SYNC_INTERVAL + 10
        self.log(f"connected to {self.host}:{self.port} as node 0x{self.node_id:08X}")
        self._send({"nodeId": self.node_id, "type": NODE_SYNC_REQUEST,
                    "dest": 0, "from": self.node_id})

    def disconnect(self):
        self._stop = True
        if self._thread:
            self._thread.join(timeout=3)
            self._thread = None
        self._stop = False
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None
        self.connected = False

    def start(self):
        """Start background maintenance thread (node sync + time sync)."""
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._maintain_loop, daemon=True)
        self._thread.start()

    def _maintain_loop(self):
        while not self._stop:
            if not self.connected:
                try:
                    self.connect()
                except OSError:
                    time.sleep(5)
                    continue
            try:
                self._process_once()
            except (ConnectionResetError, OSError):
                self.log("connection lost")
                self.connected = False
                try:
                    self.sock.close()
                except OSError:
                    pass
                self.sock = None
                time.sleep(5)

    def _process_once(self):
        self.sock.settimeout(1.0)
        try:
            data = self.sock.recv(65536)
        except socket.timeout:
            data = None
        if data is None:
            self._periodic()
            return
        if data == b"":
            raise ConnectionResetError("closed by peer")
        for frame in data.split(b"\x00"):
            if frame.strip():
                self._handle_frame(frame)
        self._periodic()

    def _handle_frame(self, raw):
        self.last_recv = time.time()
        try:
            j = json.loads(raw)
        except Exception:
            return
        t = j.get("type")
        if self.device_node_id is None and j.get("from"):
            self.device_node_id = j.get("from")
        if t == NODE_SYNC_REQUEST:
            self.topology = [s.get("nodeId") for s in j.get("subs", [])]
            self._send({"nodeId": self.node_id, "type": NODE_SYNC_REPLY,
                        "dest": j.get("from", 0), "from": self.node_id})
            self._last_time_sync = time.time() - TIME_SYNC_INTERVAL + 10
        elif t == NODE_SYNC_REPLY:
            self.topology = [s.get("nodeId") for s in j.get("subs", [])]
        elif t == TIME_SYNC:
            self._handle_time_sync(j)
        elif t == TIME_DELAY:
            self._handle_time_delay(j)
        elif t == BROADCAST:
            self._handle_app(j)
        elif t == SINGLE:
            self._handle_app(j)

    def _handle_time_sync(self, j):
        msg = j.get("msg", {})
        mtype = msg.get("type")
        if mtype == TIME_SYNC_REQUEST:
            self._send({"type": TIME_SYNC, "dest": j.get("from", 0),
                        "from": self.node_id,
                        "msg": {"type": TIME_REQUEST, "t0": self._node_time()}})
        elif mtype == TIME_REQUEST:
            now = self._node_time()
            self._send({"type": TIME_SYNC, "dest": j.get("from", 0),
                        "from": self.node_id,
                        "msg": {"type": TIME_REPLY, "t0": msg.get("t0", 0),
                                "t1": now, "t2": self._node_time()}})
        elif mtype == TIME_REPLY:
            t3 = self._node_time()
            offset = ((msg.get("t1", 0) - msg.get("t0", 0)) // 2) + \
                     ((msg.get("t2", 0) - t3) // 2)
            if 4 < offset < 500000:
                offset = offset // 4
            self.time_offset += offset

    def _handle_time_delay(self, j):
        msg = j.get("msg", {})
        if msg.get("type") == TIME_REQUEST:
            now = self._node_time()
            self._send({"type": TIME_DELAY, "dest": j.get("from", 0),
                        "from": self.node_id,
                        "msg": {"type": TIME_REPLY, "t0": msg.get("t0", 0),
                                "t1": now, "t2": self._node_time()}})

    def _handle_app(self, j):
        payload = j.get("msg", "")
        sender = j.get("from")
        if sender == self.device_node_id:
            # device state broadcast
            if isinstance(payload, str) and len(payload) >= 2:
                letter, digit = payload[0], payload[1]
                if letter == "S" and digit in "12345":
                    self.speed = int(digit)
                    self.log(f"device state: speed={self.speed}")
                    if self.on_state_change:
                        self.on_state_change("speed", self.speed)
                elif letter == "M" and digit in "0123":
                    self.mode = int(digit)
                    self.log(f"device state: mode={self.mode}")
                    if self.on_state_change:
                        self.on_state_change("mode", self.mode)

    def _periodic(self):
        now = time.time()
        if now - self._last_node_sync >= NODE_SYNC_INTERVAL:
            self._last_node_sync = now
            self._send({"nodeId": self.node_id, "type": NODE_SYNC_REQUEST,
                        "dest": 0, "from": self.node_id})
        if now - self._last_time_sync >= TIME_SYNC_INTERVAL:
            self._last_time_sync = now
            if self.device_node_id is None:
                return
            if self.node_id < self.device_node_id:
                self._send({"type": TIME_SYNC, "dest": self.device_node_id,
                            "from": self.node_id,
                            "msg": {"type": TIME_REQUEST,
                                    "t0": self._node_time()}})
            else:
                self._send({"type": TIME_SYNC, "dest": self.device_node_id,
                            "from": self.node_id,
                            "msg": {"type": TIME_SYNC_REQUEST}})

    def _node_time(self):
        return (int(time.monotonic() * 1_000_000) + self.time_offset) & 0xFFFFFFFF

    def _send(self, obj):
        data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
        with self._lock:
            self.sock.sendall(data)

    # ---- control API ----
    def set_speed(self, speed):
        if speed not in (1, 2, 3, 4, 5):
            raise ValueError("speed must be 1-5")
        self._send({"type": BROADCAST, "dest": 0, "from": self.node_id,
                    "msg": f"S{speed}\r"})
        self.speed = speed  # locally assumed until device confirms

    def set_mode(self, mode):
        if mode not in (0, 1, 2, 3):
            raise ValueError("mode must be 0-3")
        self._send({"type": BROADCAST, "dest": 0, "from": self.node_id,
                    "msg": f"M{mode}\r"})
        self.mode = mode

    def get_speed(self):
        return self.speed

    def get_mode(self):
        return self.mode

    def get_topology(self):
        return list(self.topology)

    def get_mesh_time(self):
        return self._node_time()

    def get_device_node_id(self):
        return self.device_node_id

    # ---- unsupported capabilities (explicit) ----
    def get_temperature(self):
        raise UnsupportedCapability("temperature telemetry not exposed by firmware")

    def get_humidity(self):
        raise UnsupportedCapability("humidity telemetry not exposed by firmware")

    def get_light(self):
        raise UnsupportedCapability("light telemetry not exposed by firmware")

    def get_filter_status(self):
        raise UnsupportedCapability("filter state not exposed by firmware")

    def get_firmware_version(self):
        raise UnsupportedCapability("firmware version not exposed by firmware")

    def set_power(self, on):
        raise UnsupportedCapability("power control not exposed by firmware")

    def set_boost(self, on):
        raise UnsupportedCapability("boost is speed 5 (set_speed(5))")

    def set_night(self, on):
        raise UnsupportedCapability("night is speed 1 (set_speed(1))")

    def set_auto_hr(self, on):
        raise UnsupportedCapability("auto HR% not exposed by firmware")

    def set_auto_comfort(self, on):
        raise UnsupportedCapability("auto comfort not exposed by firmware")

    def set_humidity_threshold(self, level):
        raise UnsupportedCapability("humidity threshold not exposed by firmware")


if __name__ == "__main__":
    import sys
    c = VorticeHRWClient(node_id=0x12345678)
    c.connect()
    c.start()
    try:
        if len(sys.argv) > 1:
            cmd = sys.argv[1]
            if cmd.startswith("S"):
                c.set_speed(int(cmd[1]))
                print(f"speed set to {c.speed}")
            elif cmd.startswith("M"):
                c.set_mode(int(cmd[1]))
                print(f"mode set to {c.mode}")
            else:
                print("usage: vortice_hrw_client.py S<1-5>|M<0-3>")
        else:
            print("connected. Ctrl+C to exit.")
            while True:
                time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        c.disconnect()
