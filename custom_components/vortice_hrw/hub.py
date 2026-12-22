"""Hub: async bridge between Home Assistant and the Vortice mesh protocol."""

from __future__ import annotations

import asyncio
import json
import logging
import time

from homeassistant.core import HomeAssistant

from .const import (
    CONF_PAYLOAD_FORMAT,
    DEFAULT_NODE_ID,
    DEFAULT_PAYLOAD_FORMAT,
    PAYLOAD_SUFFIX,
    MODE_NAMES,
    SPEED_NAMES,
)

_LOGGER = logging.getLogger(__name__)

TIME_DELAY = 3
TIME_SYNC = 4
NODE_SYNC_REQUEST = 5
NODE_SYNC_REPLY = 6
BROADCAST = 8
SINGLE = 9

TIME_SYNC_REQUEST = 0
TIME_REQUEST = 1
TIME_REPLY = 2

NODE_SYNC_INTERVAL = 60.0
TIME_SYNC_INTERVAL = 60.0


class VorticeHub:
    def __init__(self, hass: HomeAssistant, config: dict):
        self.hass = hass
        self.host = config.get("host", "10.77.99.1")
        self.port = config.get("port", 5555)
        self.node_id = config.get("node_id", DEFAULT_NODE_ID) & 0xFFFFFFFF
        fmt = config.get(CONF_PAYLOAD_FORMAT, DEFAULT_PAYLOAD_FORMAT)
        self._suffix = PAYLOAD_SUFFIX.get(fmt, PAYLOAD_SUFFIX[DEFAULT_PAYLOAD_FORMAT])
        self._reader = None
        self._writer = None
        self._task = None
        self._lock = asyncio.Lock()
        self._time_offset = 0
        self._last_node_sync = 0.0
        self._last_time_sync = 0.0
        self.device_node_id = None
        self.topology = []
        self.available = False
        self.speed = None
        self.mode = None
        self.last_seen = None
        self._listeners = []

    def add_listener(self, callback):
        self._listeners.append(callback)

    def _notify(self):
        for cb in self._listeners:
            cb()

    async def async_start(self):
        self._task = asyncio.create_task(self._run())

    async def async_stop(self):
        if self._task:
            self._task.cancel()
            self._task = None
        if self._writer:
            self._writer.close()
            self._writer = None

    async def _run(self):
        while True:
            try:
                await self._connect()
                await self._loop()
            except asyncio.CancelledError:
                raise
            except Exception as e:
                _LOGGER.warning("connection error: %s", e)
                self.available = False
                self._notify()
                await asyncio.sleep(5)

    async def _connect(self):
        self._reader, self._writer = await asyncio.open_connection(
            self.host, self.port)
        self.available = True
        self._last_node_sync = 0
        self._last_time_sync = time.time() - TIME_SYNC_INTERVAL + 10
        _LOGGER.info("connected to %s:%s as node 0x%08X",
                      self.host, self.port, self.node_id)
        await self._send({"nodeId": self.node_id, "type": NODE_SYNC_REQUEST,
                          "dest": 0, "from": self.node_id})
        self._notify()

    async def _loop(self):
        while True:
            try:
                data = await asyncio.wait_for(self._reader.read(65536), timeout=1.0)
            except asyncio.TimeoutError:
                data = None
            if data is None:
                await self._periodic()
                continue
            if data == b"":
                raise ConnectionError("closed by peer")
            for frame in data.split(b"\x00"):
                if frame.strip():
                    await self._handle_frame(frame)
            await self._periodic()

    async def _handle_frame(self, raw):
        self.last_seen = time.time()
        try:
            j = json.loads(raw)
        except Exception:
            return
        t = j.get("type")
        if self.device_node_id is None and j.get("from"):
            self.device_node_id = j.get("from")
        if t == NODE_SYNC_REQUEST:
            self.topology = [s.get("nodeId") for s in j.get("subs", [])]
            await self._send({"nodeId": self.node_id, "type": NODE_SYNC_REPLY,
                              "dest": j.get("from", 0), "from": self.node_id})
            self._last_time_sync = time.time() - TIME_SYNC_INTERVAL + 10
            self._notify()
        elif t == NODE_SYNC_REPLY:
            self.topology = [s.get("nodeId") for s in j.get("subs", [])]
            self._notify()
        elif t == TIME_SYNC:
            await self._handle_time_sync(j)
        elif t == TIME_DELAY:
            await self._handle_time_delay(j)
        elif t in (BROADCAST, SINGLE):
            await self._handle_app(j)

    async def _handle_time_sync(self, j):
        msg = j.get("msg", {})
        mtype = msg.get("type")
        if mtype == TIME_SYNC_REQUEST:
            await self._send({"type": TIME_SYNC, "dest": j.get("from", 0),
                              "from": self.node_id,
                              "msg": {"type": TIME_REQUEST,
                                      "t0": self._node_time()}})
        elif mtype == TIME_REQUEST:
            now = self._node_time()
            await self._send({"type": TIME_SYNC, "dest": j.get("from", 0),
                              "from": self.node_id,
                              "msg": {"type": TIME_REPLY,
                                      "t0": msg.get("t0", 0),
                                      "t1": now, "t2": self._node_time()}})
        elif mtype == TIME_REPLY:
            t3 = self._node_time()
            offset = ((msg.get("t1", 0) - msg.get("t0", 0)) // 2) + \
                     ((msg.get("t2", 0) - t3) // 2)
            if 4 < offset < 500000:
                offset = offset // 4
            self._time_offset += offset

    async def _handle_time_delay(self, j):
        msg = j.get("msg", {})
        if msg.get("type") == TIME_REQUEST:
            now = self._node_time()
            await self._send({"type": TIME_DELAY, "dest": j.get("from", 0),
                              "from": self.node_id,
                              "msg": {"type": TIME_REPLY,
                                      "t0": msg.get("t0", 0),
                                      "t1": now, "t2": self._node_time()}})

    async def _handle_app(self, j):
        payload = j.get("msg", "")
        sender = j.get("from")
        if sender == self.device_node_id and isinstance(payload, str) \
                and len(payload) >= 2:
            letter, digit = payload[0], payload[1]
            if letter == "S" and digit in "12345":
                self.speed = int(digit)
                _LOGGER.info("device state: speed=%s", self.speed)
                self._notify()
            elif letter == "M" and digit in "0123":
                self.mode = int(digit)
                _LOGGER.info("device state: mode=%s", self.mode)
                self._notify()

    async def _periodic(self):
        now = time.time()
        if now - self._last_node_sync >= NODE_SYNC_INTERVAL:
            self._last_node_sync = now
            await self._send({"nodeId": self.node_id,
                              "type": NODE_SYNC_REQUEST,
                              "dest": 0, "from": self.node_id})
        if now - self._last_time_sync >= TIME_SYNC_INTERVAL:
            self._last_time_sync = now
            if self.device_node_id is None:
                return
            if self.node_id < self.device_node_id:
                await self._send({"type": TIME_SYNC,
                                  "dest": self.device_node_id,
                                  "from": self.node_id,
                                  "msg": {"type": TIME_REQUEST,
                                          "t0": self._node_time()}})
            else:
                await self._send({"type": TIME_SYNC,
                                  "dest": self.device_node_id,
                                  "from": self.node_id,
                                  "msg": {"type": TIME_SYNC_REQUEST}})

    def _node_time(self):
        return (int(time.monotonic() * 1_000_000) + self._time_offset) & 0xFFFFFFFF

    async def _send(self, obj):
        data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
        async with self._lock:
            self._writer.write(data)
            await self._writer.drain()

    # ---- control API ----
    # The device applies S/M received over the mesh but does NOT re-broadcast
    # them (analysis/37), so state after a command is optimistic until the
    # device reports a local change (buttons, IR, sensors).
    def command_payload(self, letter: str, value: int) -> str:
        return f"{letter}{value}{self._suffix}"

    async def async_set_speed(self, speed: int):
        if speed not in (1, 2, 3, 4, 5):
            raise ValueError("speed must be 1-5")
        await self._send({"type": BROADCAST, "dest": 0, "from": self.node_id,
                          "msg": self.command_payload("S", speed)})
        self.speed = speed
        self._notify()

    async def async_set_mode(self, mode: int):
        if mode not in (0, 1, 2, 3):
            raise ValueError("mode must be 0-3")
        await self._send({"type": BROADCAST, "dest": 0, "from": self.node_id,
                          "msg": self.command_payload("M", mode)})
        self.mode = mode
        self._notify()

    @property
    def speed_name(self):
        return SPEED_NAMES.get(self.speed) if self.speed else None

    @property
    def mode_name(self):
        return MODE_NAMES.get(self.mode) if self.mode is not None else None
