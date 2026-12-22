#!/usr/bin/env python3
"""Finto device Vortice HRW: un server TCP che imita il nodo mesh reale, per
testare la dashboard senza l'unita fisica (e senza telecamera).

Cosa modella, in base ai fatti accertati (analysis/37, RESEARCH_LOG):
  - painlessMesh v1.4.2: handshake NODE_SYNC (5/6) + TIME_SYNC (4), frame JSON
    null-terminated su TCP 5555.
  - Il device APPLICA i comandi S/M ricevuti via mesh ma NON li ri-broadcasta
    (questo e il punto chiave: per questo le sessioni 9-12 non vedevano "eco").
  - Il device broadcasta S/M SOLO per cambi nati localmente (tasti/IR/sensori).
    Qui lo si puo simulare con --local-change per verificare che la UI corregga
    lo stato ottimistico.
  - Parser comandi: legge i primi due caratteri (S<n>/M<n>), ignora il resto.
    Con --strict-cr accetta solo il payload con CR vero, per testare il caso in
    cui la variante non verificata NON funzioni.

NON e una prova sul device reale: e un modello di quello che sappiamo, utile
solo per collaudare il software. Il device vero resta da verificare con la
telecamera (scripts/session19_confirm_test.py).

Uso:
    python -I sim_device.py [--host 127.0.0.1] [--port 5555]
                            [--node-id 0x517B4D63] [--strict-cr]
                            [--local-change 0]   # secondi fra cambi locali, 0=off
"""
import argparse
import asyncio
import json
import random
import time

SPEED_NAMES = {1: "night", 2: "quiet", 3: "performance", 4: "high", 5: "boost"}
MODE_NAMES = {0: "recovery", 1: "intake", 2: "extraction", 3: "natural"}


class SimDevice:
    def __init__(self, node_id, strict_cr=False, local_change=0):
        self.node_id = node_id & 0xFFFFFFFF
        self.strict_cr = strict_cr
        self.local_change = local_change
        self.speed = 3            # power-on default
        self.mode = 0
        self.clients = set()      # writers of connected mesh nodes
        self.applied = 0          # count of applied remote commands (for tests)

    # ---- framing ----
    @staticmethod
    def frame(obj):
        return json.dumps(obj, separators=(",", ":")).encode() + b"\x00"

    def _node_time(self):
        return int(time.monotonic() * 1_000_000) & 0xFFFFFFFF

    async def _broadcast(self, letter, value):
        """A LOCAL state change -> the device broadcasts it (the only time it
        emits S/M). Received commands are NOT echoed here."""
        msg = f"{letter}{value}\r"
        data = self.frame({"type": 8, "dest": 0, "from": self.node_id, "msg": msg})
        for w in list(self.clients):
            try:
                w.write(data)
                await w.drain()
            except Exception:
                self.clients.discard(w)

    # ---- per-connection ----
    async def handle(self, reader, writer):
        peer = writer.get_extra_info("peername")
        self.clients.add(writer)
        subs = []
        try:
            buf = b""
            while True:
                data = await reader.read(65536)
                if not data:
                    break
                buf += data
                while b"\x00" in buf:
                    raw, buf = buf.split(b"\x00", 1)
                    if raw.strip():
                        await self._on_frame(raw, writer)
        except (ConnectionError, asyncio.CancelledError):
            pass
        finally:
            self.clients.discard(writer)
            try:
                writer.close()
            except Exception:
                pass

    async def _on_frame(self, raw, writer):
        try:
            j = json.loads(raw)
        except Exception:
            return
        t = j.get("type")
        frm = j.get("from")
        # impersonation of the device's own nodeId -> drop the connection
        if frm == self.node_id:
            writer.close()
            return
        if t == 5:  # NODE_SYNC_REQUEST -> reply with our subs tree
            writer.write(self.frame({
                "nodeId": self.node_id, "type": 6, "dest": frm, "from": self.node_id,
                "subs": [{"nodeId": frm}]}))
            await writer.drain()
        elif t == 6:
            pass
        elif t == 4:  # TIME_SYNC handshake
            msg = j.get("msg", {})
            mt = msg.get("type")
            if mt == 0:   # request -> send t0
                writer.write(self.frame({"type": 4, "dest": frm, "from": self.node_id,
                                         "msg": {"type": 1, "t0": self._node_time()}}))
                await writer.drain()
            elif mt == 1:  # our peer asks: reply t1/t2
                writer.write(self.frame({"type": 4, "dest": frm, "from": self.node_id,
                                         "msg": {"type": 2, "t0": msg.get("t0", 0),
                                                 "t1": self._node_time(),
                                                 "t2": self._node_time()}}))
                await writer.drain()
        elif t in (8, 9):  # application payload
            await self._apply(j.get("msg", ""))

    async def _apply(self, payload):
        if not isinstance(payload, str) or len(payload) < 2:
            return
        # strict device: only S<n> + real CR is honored
        if self.strict_cr and not payload.endswith("\r"):
            return
        letter, digit = payload[0], payload[1]
        if letter == "S" and digit in "12345":
            self.speed = int(digit)
            self.applied += 1
        elif letter == "M" and digit in "0123":
            self.mode = int(digit)
            self.applied += 1
        # NOTE: no broadcast here. Applied, silent. This is the real behavior.

    async def local_changes(self):
        """Simulate the user pressing buttons on the unit now and then."""
        if self.local_change <= 0:
            return
        while True:
            await asyncio.sleep(self.local_change)
            if random.random() < 0.5:
                self.speed = random.randint(1, 5)
                await self._broadcast("S", self.speed)
            else:
                self.mode = random.randint(0, 3)
                await self._broadcast("M", self.mode)

    async def run(self, host, port):
        server = await asyncio.start_server(self.handle, host, port)
        addr = ", ".join(str(s.getsockname()) for s in server.sockets)
        print(f"[sim] Vortice device on {addr} nodeId=0x{self.node_id:08X} "
              f"strict_cr={self.strict_cr} local_change={self.local_change}s")
        asyncio.create_task(self.local_changes())
        async with server:
            await server.serve_forever()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=5555)
    ap.add_argument("--node-id", type=lambda x: int(x, 0), default=0x517B4D63)
    ap.add_argument("--strict-cr", action="store_true")
    ap.add_argument("--local-change", type=int, default=0)
    a = ap.parse_args()
    dev = SimDevice(a.node_id, a.strict_cr, a.local_change)
    try:
        asyncio.run(dev.run(a.host, a.port))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
