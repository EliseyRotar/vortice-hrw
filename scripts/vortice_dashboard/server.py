#!/usr/bin/env python3
"""
Vortice HRW dashboard server (v2, sessione 19).

Fa da ponte fra la mesh Vortice (TCP 5555, painlessMesh) e la dashboard web
locale. Serve la UI, una WebSocket per lo stato live e un endpoint con i dati
del manuale per le funzioni non controllabili via WiFi.

Cosa e cambiato rispetto alla v1:
  - Il payload dei comandi di default e quello verificato con la telecamera in
    sessione 18: S<n> + backslash + "r" (sul filo 5c 5c 72). La variante con CR
    vero (quella del device) si sceglie con --payload cr.
  - Lo stato e separato in "comandato" (ultimo comando inviato) e "confermato"
    (ultimo broadcast del device). Il device applica i comandi remoti senza
    farne eco, quindi un comando resta "non confermato" finche il device non
    broadcasta un cambio locale.
  - Host/porta configurabili (--host/--device-port) per puntare al finto
    device (sim_device.py) e testare tutto offline.
  - Corretto il bug _last_time_sync (attributo sbagliato, il timer non si
    resettava dopo un NODE_SYNC).

v3 (sessione 21): funzioni extra in automation.py (boost a tempo, programmi,
scene, storico, filtro), monitor dei frame mesh, eventi con chiave per la UI
multilingua, ultimo stato salvato su disco.

Uso:
    python -I server.py [--port 8080] [--host 10.77.99.1] [--device-port 5555]
                        [--node-id 0x12345750] [--payload literal|cr]
"""

import argparse
import asyncio
import json
import logging
import pathlib
import random
import sys
import time

from aiohttp import web, WSMsgType

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("vortice-dashboard")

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
RECONNECT_DELAY = 5.0

PAYLOAD_SUFFIX = {"literal": "\\r", "cr": "\r"}

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:      # con python -I la cartella dello script non è nel path
    sys.path.insert(0, str(HERE))
STATIC_DIR = HERE / "static"
DATA_DIR = pathlib.Path(__file__).parent / "data"


class CmdError(ValueError):
    """Errore con un codice stabile, che la UI traduce."""
    def __init__(self, code, text):
        super().__init__(text)
        self.code = code


class OfflineError(ConnectionError):
    code = "offline"

# ------------------------------------------------------------------ reference
# Dati dal libretto WiFi 5.671.084.685 (research/manuals/wifi_12441.txt) e dai
# fatti accertati del progetto. "control": come si comanda questa funzione.
REFERENCE = {
    "model": "VORT HRW 30 MONO EVO HCS WiFi",
    "code": "12443",
    "manual": "5.671.084.685",
    "speeds": [
        {"value": 1, "name": "Night", "flow_m3h": 6},
        {"value": 2, "name": "Quiet", "flow_m3h": 10},
        {"value": 3, "name": "Performance", "flow_m3h": 15},
        {"value": 4, "name": "High performance", "flow_m3h": 21},
        {"value": 5, "name": "Boost", "flow_m3h": 38},
    ],
    "speed_status": "verified",
    "modes": [
        {"value": 0, "name": "Recupero", "desc": "Recupero di calore, il flusso si inverte a ciclo"},
        {"value": 1, "name": "Immissione", "desc": "Solo aria esterna verso l'interno"},
        {"value": 2, "name": "Estrazione", "desc": "Solo aria interna verso l'esterno"},
        {"value": 3, "name": "Ventilazione naturale",
         "desc": "Solo con più unità in rete: le pari estraggono, le dispari immettono"},
    ],
    "mode_status": "unverified",
    "local_only": [
        {"name": "Accensione / stand-by", "how": "Tasto FUNZIONE o telecomando IR",
         "note": "Nessun comando mesh. Lo stand-by non è visibile in rete."},
        {"name": "Auto Night", "how": "Tasto FUNZIONE >2 s, poi LED1",
         "note": "Sensore di luce: al buio blocca le velocità alte e il boost. Default ON."},
        {"name": "Auto HR%", "how": "Tasto FUNZIONE >2 s, poi LED2",
         "note": "Sopra la soglia di umidità passa a estrazione alla massima velocità."},
        {"name": "Auto Comfort", "how": "Tasto FUNZIONE >2 s, poi LED3",
         "note": "In recupero accorcia il ciclo se l'aria immessa e troppo fredda. Default ON."},
        {"name": "Timed Boost", "how": "Solo telecomando IR LCD",
         "note": "Boost a tempo (30 min). Default OFF."},
        {"name": "Allarme filtro", "how": "LED filtro sul pannello",
         "note": "Contatore giorni di funzionamento, soglia 90 / 180 / 365 giorni."},
        {"name": "Contatto pulito (IN + GND)", "how": "Morsettiera",
         "note": "Contatto chiuso: tutte le unità in estrazione al massimo, tastiera disabilitata."},
    ],
    "parameters": [
        {"name": "Soglia umidità (Auto HR%)", "options": "60 / 75 / 90 %", "default": "75 %"},
        {"name": "Tempo di ciclo inversione", "options": "50 / 60 / 90 s", "default": "60 s",
         "note": "Solo sull'unità MASTER"},
        {"name": "Allarme filtro", "options": "90 / 180 / 365 giorni", "default": "-"},
    ],
    # Tasti: V = VELOCITA, M = MODALITA, F = FUNZIONE. Si parte sempre premendo
    # insieme V+M+F (si accende LED5), poi la sequenza, poi il tasto finale
    # entro 20 s.
    "sequences": [
        {"name": "Imposta MASTER", "keys": "M M V V F F", "final": "M"},
        {"name": "Imposta SLAVE (default)", "keys": "M M V V F F", "final": "V"},
        {"name": "Unità PARI", "keys": "V V F F M M", "final": "V"},
        {"name": "Unità DISPARI", "keys": "V V F F M M", "final": "F"},
        {"name": "SSID univoco (dal MASTER)", "keys": "M M V V M M", "final": "V"},
        {"name": "Reset SSID globale", "keys": "M V F M V F", "final": "M"},
        {"name": "Reset contatore filtro", "keys": "M M V V M M", "final": "F"},
    ],
    "network": {
        "ssid": "VORTICE_HRW (12 byte, spazio finale)",
        "psk": "12345678 (12 byte, 4 spazi finali), non modificabile",
        "device_ip": "10.77.99.1",
        "port": 5555,
        "protocol": "painlessMesh v1.4.2",
    },
}


class VorticeHub:
    """Nodo mesh async: registrazione, time sync, comandi, stato."""

    def __init__(self, host, port, node_id, payload="literal"):
        self.host = host
        self.port = port
        self.node_id = node_id & 0xFFFFFFFF
        self.payload = payload if payload in PAYLOAD_SUFFIX else "literal"
        self.reader = None
        self.writer = None
        self.lock = asyncio.Lock()
        self.time_offset = 0
        self.last_node_sync = 0.0
        self.last_time_sync = 0.0
        self.device_node_id = None
        self.topology = []
        self.connected = False
        self.connected_since = None
        self.last_seen = None
        self.msg_count = 0
        self.reconnects = 0
        self.last_error = None
        # stato comandato (ottimistico) e stato confermato dal device
        self.cmd_speed = None
        self.cmd_mode = None
        self.cmd_speed_at = None
        self.cmd_mode_at = None
        self.dev_speed = None
        self.dev_mode = None
        self.dev_speed_at = None
        self.dev_mode_at = None
        self.events = []
        self.frames = []
        self.listeners = set()
        self.recorder = None      # automation.record(what, value, src)
        self.stored = {}          # ultimo stato salvato su disco

    # ---- listeners / events ----
    def add_listener(self, cb):
        self.listeners.add(cb)

    def remove_listener(self, cb):
        self.listeners.discard(cb)

    def _notify(self):
        for cb in list(self.listeners):
            try:
                asyncio.create_task(cb())
            except Exception:
                pass

    def _event(self, kind, text, key=None, args=None):
        self.events.append({"ts": time.time(), "kind": kind, "text": text,
                            "key": key, "args": args or []})
        self.events = self.events[-100:]
        self._notify()

    # ---- derived state ----
    def _frame(self, direction, raw):
        try:
            t = json.loads(raw).get("type")
        except Exception:
            t = None
        self.frames.append({"ts": time.time(), "dir": direction, "type": t,
                            "raw": raw[:300]})
        self.frames = self.frames[-120:]

    def _merge(self, what, cmd, cmd_at, dev, dev_at):
        """Valore mostrato: il piu recente fra comando e broadcast del device."""
        if cmd is None and dev is None:
            st = self.stored.get(what)
            if st:
                return st[0], "stored"
            return None, "unknown"
        if dev is not None and (cmd is None or (dev_at or 0) >= (cmd_at or 0)):
            return dev, "confirmed"
        return cmd, "assumed"

    def state(self):
        speed, speed_src = self._merge("speed", self.cmd_speed, self.cmd_speed_at,
                                       self.dev_speed, self.dev_speed_at)
        mode, mode_src = self._merge("mode", self.cmd_mode, self.cmd_mode_at,
                                     self.dev_mode, self.dev_mode_at)
        return {
            "connected": self.connected,
            "host": f"{self.host}:{self.port}",
            "node_id": f"0x{self.node_id:08X}",
            "device_node_id": f"0x{self.device_node_id:08X}" if self.device_node_id else None,
            "topology": [f"0x{n:08X}" for n in self.topology if isinstance(n, int)],
            "payload": self.payload,
            "speed": speed,
            "speed_source": speed_src,
            "mode": mode,
            "mode_source": mode_src,
            "cmd_speed": self.cmd_speed,
            "cmd_mode": self.cmd_mode,
            "dev_speed": self.dev_speed,
            "dev_mode": self.dev_mode,
            "dev_speed_at": self.dev_speed_at,
            "dev_mode_at": self.dev_mode_at,
            "last_seen": self.last_seen,
            "connected_since": self.connected_since,
            "msg_count": self.msg_count,
            "reconnects": self.reconnects,
            "last_error": self.last_error,
            "server_time": time.time(),
            "stored": self.stored,
            "events": self.events[-60:],
            "frames": self.frames[-60:],
        }

    # ---- connection ----
    async def run(self):
        while True:
            try:
                await self._connect()
                await self._loop()
            except asyncio.CancelledError:
                raise
            except Exception as e:
                was = self.connected
                self.connected = False
                self.last_error = f"{type(e).__name__}: {e}"
                if was:
                    self._event("error", f"Connessione persa: {e}", key="ev_lost", args=[str(e)])
                self._notify()
                await asyncio.sleep(RECONNECT_DELAY)

    async def _connect(self):
        self.reader, self.writer = await asyncio.wait_for(
            asyncio.open_connection(self.host, self.port), timeout=8)
        if self.connected_since is not None:
            self.reconnects += 1
        self.connected = True
        self.connected_since = time.time()
        self.last_error = None
        self.last_node_sync = 0
        self.last_time_sync = time.time() - TIME_SYNC_INTERVAL + 10
        log.info("connected to %s:%s as node 0x%08X", self.host, self.port, self.node_id)
        self._event("ok", f"Collegato a {self.host}:{self.port}", key="ev_connected",
                    args=[f"{self.host}:{self.port}"])
        await self._send({"nodeId": self.node_id, "type": NODE_SYNC_REQUEST,
                          "dest": 0, "from": self.node_id})
        self._notify()

    async def _loop(self):
        buf = b""
        while True:
            try:
                data = await asyncio.wait_for(self.reader.read(65536), timeout=1.0)
            except asyncio.TimeoutError:
                data = None
            if data is None:
                await self._periodic()
                continue
            if data == b"":
                raise ConnectionError("chiusa dal device")
            buf += data
            while b"\x00" in buf:
                raw, buf = buf.split(b"\x00", 1)
                if raw.strip():
                    await self._handle_frame(raw)
            await self._periodic()

    async def _handle_frame(self, raw):
        self.last_seen = time.time()
        self.msg_count += 1
        self._frame("in", raw.decode("utf-8", "replace"))
        try:
            j = json.loads(raw)
        except Exception:
            return
        t = j.get("type")
        frm = j.get("from")
        if self.device_node_id is None and frm and frm != self.node_id:
            self.device_node_id = frm
            self._event("ok", f"Device trovato: 0x{frm:08X}", key="ev_device", args=[f"0x{frm:08X}"])
        if t == NODE_SYNC_REQUEST:
            self.topology = [s.get("nodeId") for s in j.get("subs", []) or []]
            await self._send({"nodeId": self.node_id, "type": NODE_SYNC_REPLY,
                              "dest": frm or 0, "from": self.node_id})
            self.last_time_sync = time.time() - TIME_SYNC_INTERVAL + 10  # fix v1 bug
            self._notify()
        elif t == NODE_SYNC_REPLY:
            self.topology = [s.get("nodeId") for s in j.get("subs", []) or []]
            self._notify()
        elif t == TIME_SYNC:
            await self._handle_time_sync(j)
        elif t == TIME_DELAY:
            await self._handle_time_delay(j)
        elif t in (BROADCAST, SINGLE):
            await self._handle_app(j)

    async def _handle_time_sync(self, j):
        msg = j.get("msg", {}) or {}
        mtype = msg.get("type")
        frm = j.get("from", 0)
        if mtype == TIME_SYNC_REQUEST:
            await self._send({"type": TIME_SYNC, "dest": frm, "from": self.node_id,
                              "msg": {"type": TIME_REQUEST, "t0": self._node_time()}})
        elif mtype == TIME_REQUEST:
            now = self._node_time()
            await self._send({"type": TIME_SYNC, "dest": frm, "from": self.node_id,
                              "msg": {"type": TIME_REPLY, "t0": msg.get("t0", 0),
                                      "t1": now, "t2": self._node_time()}})
        elif mtype == TIME_REPLY:
            t3 = self._node_time()
            offset = ((msg.get("t1", 0) - msg.get("t0", 0)) // 2) + \
                     ((msg.get("t2", 0) - t3) // 2)
            if 4 < offset < 500000:
                offset = offset // 4
            self.time_offset += offset

    async def _handle_time_delay(self, j):
        msg = j.get("msg", {}) or {}
        if msg.get("type") == TIME_REQUEST:
            now = self._node_time()
            await self._send({"type": TIME_DELAY, "dest": j.get("from", 0),
                              "from": self.node_id,
                              "msg": {"type": TIME_REPLY, "t0": msg.get("t0", 0),
                                      "t1": now, "t2": self._node_time()}})

    async def _handle_app(self, j):
        payload = j.get("msg", "")
        sender = j.get("from")
        if not isinstance(payload, str) or len(payload) < 2:
            return
        if sender != self.device_node_id:
            # un altro nodo (es. un'altra unita o un altro client) ha mandato un comando
            self._event("info", f"Nodo 0x{sender:08X} ha inviato {payload[:2]}",
                        key="ev_other_node", args=[f"0x{sender:08X}", payload[:2]])
            return
        letter, digit = payload[0], payload[1]
        now = time.time()
        if letter == "S" and digit in "12345":
            self.dev_speed, self.dev_speed_at = int(digit), now
            self._event("state", f"Il device segnala velocità {digit} (cambio locale)",
                        key="ev_dev_speed", args=[int(digit)])
            self._record("speed", int(digit), "device")
        elif letter == "M" and digit in "0123":
            self.dev_mode, self.dev_mode_at = int(digit), now
            self._event("state", f"Il device segnala modalità {digit} (cambio locale)",
                        key="ev_dev_mode", args=[int(digit)])
            self._record("mode", int(digit), "device")
        self._notify()

    async def _periodic(self):
        now = time.time()
        if now - self.last_node_sync >= NODE_SYNC_INTERVAL:
            self.last_node_sync = now
            await self._send({"nodeId": self.node_id, "type": NODE_SYNC_REQUEST,
                              "dest": 0, "from": self.node_id})
        if now - self.last_time_sync >= TIME_SYNC_INTERVAL:
            self.last_time_sync = now
            if self.device_node_id is None:
                return
            if self.node_id < self.device_node_id:
                await self._send({"type": TIME_SYNC, "dest": self.device_node_id,
                                  "from": self.node_id,
                                  "msg": {"type": TIME_REQUEST, "t0": self._node_time()}})
            else:
                await self._send({"type": TIME_SYNC, "dest": self.device_node_id,
                                  "from": self.node_id,
                                  "msg": {"type": TIME_SYNC_REQUEST}})

    def _node_time(self):
        return (int(time.monotonic() * 1_000_000) + self.time_offset) & 0xFFFFFFFF

    async def _send(self, obj):
        if not self.writer:
            raise OfflineError("non collegato")
        text = json.dumps(obj, separators=(",", ":"))
        self._frame("out", text)
        data = text.encode() + b"\x00"
        async with self.lock:
            self.writer.write(data)
            await self.writer.drain()

    # ---- control ----
    def command_payload(self, letter, value):
        return f"{letter}{value}{PAYLOAD_SUFFIX[self.payload]}"

    def _record(self, what, value, src):
        if self.recorder:
            try:
                self.recorder(what, value, src)
            except Exception as e:
                log.warning("history: %s", e)

    async def set_speed(self, speed, src="user"):
        try:
            speed = int(speed)
        except (TypeError, ValueError):
            raise CmdError("speed_range", "La velocità va da 1 a 5")
        if speed not in (1, 2, 3, 4, 5):
            raise CmdError("speed_range", "La velocità va da 1 a 5")
        if not self.connected:
            raise OfflineError("Device non collegato: comando non inviato")
        await self._send({"type": BROADCAST, "dest": 0, "from": self.node_id,
                          "msg": self.command_payload("S", speed)})
        self.cmd_speed, self.cmd_speed_at = speed, time.time()
        self._event("cmd", f"Inviata velocità {speed}", key="ev_cmd_speed", args=[speed, src])
        self._record("speed", speed, src)
        self._notify()

    async def set_mode(self, mode, src="user"):
        try:
            mode = int(mode)
        except (TypeError, ValueError):
            raise CmdError("mode_range", "La modalità va da 0 a 3")
        if mode not in (0, 1, 2, 3):
            raise CmdError("mode_range", "La modalità va da 0 a 3")
        if not self.connected:
            raise OfflineError("Device non collegato: comando non inviato")
        await self._send({"type": BROADCAST, "dest": 0, "from": self.node_id,
                          "msg": self.command_payload("M", mode)})
        self.cmd_mode, self.cmd_mode_at = mode, time.time()
        self._event("cmd", f"Inviata modalità {mode}", key="ev_cmd_mode", args=[mode, src])
        self._record("mode", mode, src)
        self._notify()

    def set_payload(self, payload):
        if payload not in PAYLOAD_SUFFIX:
            raise CmdError("payload", "Formato non valido")
        self.payload = payload
        self._event("info", f"Formato comando: {payload}", key="ev_payload", args=[payload])
        self._notify()


# ------------------------------------------------------------------ web
def full_state(app):
    st = app["hub"].state()
    auto = app.get("auto")
    st["auto"] = auto.state() if auto else None
    st["camera"] = bool(app["camera_input"])
    return st


async def dispatch(app, data):
    """Una richiesta da WebSocket o REST. Solleva eccezioni con .code."""
    hub = app["hub"]
    kind = data.get("type")
    if kind == "set_speed":
        await hub.set_speed(data["value"])
    elif kind == "set_mode":
        await hub.set_mode(data["value"])
    elif kind == "set_payload":
        hub.set_payload(data["value"])
    elif kind == "ping":
        pass
    elif app.get("auto") and await app["auto"].handle(kind, data):
        pass
    else:
        raise CmdError("unknown", f"Richiesta sconosciuta: {kind}")


def error_body(e):
    return {"ok": False, "error": str(e), "code": getattr(e, "code", "error")}


async def ws_handler(request):
    app = request.app
    hub = app["hub"]
    ws = web.WebSocketResponse(heartbeat=20)
    await ws.prepare(request)
    pending = {"flag": False}

    async def push():
        if pending["flag"] or ws.closed:
            return
        pending["flag"] = True
        await asyncio.sleep(0.05)  # coalesce bursts
        pending["flag"] = False
        try:
            await ws.send_json({"type": "state", "state": full_state(app)})
        except Exception:
            pass

    hub.add_listener(push)
    await ws.send_json({"type": "state", "state": full_state(app)})
    try:
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                if msg.type == WSMsgType.ERROR:
                    break
                continue
            try:
                data = json.loads(msg.data)
            except Exception:
                continue
            rid = data.get("id")
            try:
                await dispatch(app, data)
                await ws.send_json({"type": "ack", "id": rid, "ok": True})
            except Exception as e:
                await ws.send_json(dict(error_body(e), type="ack", id=rid))
    finally:
        hub.remove_listener(push)
    return ws


async def api_state(request):
    return web.json_response(full_state(request.app))


async def api_reference(request):
    return web.json_response(REFERENCE)


async def api_history(request):
    auto = request.app.get("auto")
    hours = min(24 * 31, max(1, float(request.query.get("hours", 24))))
    return web.json_response({"hours": hours,
                              "events": auto.history_since(hours * 3600) if auto else []})


async def api_command(request):
    """POST /api/command {"type":"set_speed","value":3} - per script e test."""
    try:
        data = await request.json()
        await dispatch(request.app, data)
        return web.json_response({"ok": True, "state": full_state(request.app)})
    except Exception as e:
        return web.json_response(error_body(e), status=400)


async def api_camera(request):
    return web.json_response({"enabled": bool(request.app["camera_input"])})


async def camera_mjpeg(request):
    """RTSP o finestra Windows -> MJPEG via ffmpeg, per un <img> nel browser."""
    src = request.app["camera_input"]
    if not src:
        raise web.HTTPNotFound()
    vf = "scale=960:-2"
    crop = request.app["camera_crop"]
    if crop == "auto":
        crop = await detect_crop(src)
    if crop:
        vf = "crop=" + crop + "," + vf
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-hide_banner", "-loglevel", "error", *src,
        "-an", "-vf", vf, "-r", "5", "-q:v", "6",
        "-f", "mpjpeg", "pipe:1",
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
    resp = web.StreamResponse(headers={
        "Content-Type": "multipart/x-mixed-replace;boundary=ffmpeg",
        "Cache-Control": "no-store"})
    await resp.prepare(request)
    try:
        while True:
            chunk = await proc.stdout.read(65536)
            if not chunk:
                break
            await resp.write(chunk)
    except (ConnectionResetError, asyncio.CancelledError):
        pass
    finally:
        if proc.returncode is None:
            proc.kill()
    return resp


async def index_handler(request):
    return web.FileResponse(STATIC_DIR / "index.html",
                            headers={"Cache-Control": "no-store"})


async def detect_crop(src):
    """Trova il riquadro del video dentro la finestra (bordi scuri dell'app).

    Prende un fotogramma, misura la luminosità media di ogni colonna e riga
    (senza la fascia bassa con la barra di navigazione) e tiene la zona chiara.
    """
    try:
        proc = await asyncio.create_subprocess_exec(
            "ffmpeg", "-hide_banner", "-loglevel", "error", *src, "-frames:v", "1",
            "-f", "rawvideo", "-pix_fmt", "gray", "-vf", "scale=iw:ih", "pipe:1",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        out, err = await asyncio.wait_for(proc.communicate(), timeout=15)
        size = None
        probe = await asyncio.create_subprocess_exec(
            "ffmpeg", "-hide_banner", *src, "-frames:v", "1", "-f", "null", "-",
            stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        _, perr = await asyncio.wait_for(probe.communicate(), timeout=15)
        import re
        m = re.search(rb"Video: .*?, (\d{2,5})x(\d{2,5})", perr)
        if m:
            size = int(m.group(1)), int(m.group(2))
        if not size or len(out) < size[0] * size[1]:
            return None
        w, h = size
        rows = range(0, int(h * 0.85))
        cols = [sum(out[y * w + x] for y in rows[::4]) / len(rows[::4]) for x in range(w)]
        lit = [x for x, v in enumerate(cols) if v > 55]
        if not lit:
            return None
        x0, x1 = lit[0], lit[-1]
        rmeans = [sum(out[y * w + x] for x in range(x0, x1, 4)) / len(range(x0, x1, 4)) for y in range(h)]
        lity = [y for y, v in enumerate(rmeans) if v > 40]
        y0, y1 = lity[0], lity[-1]
        cw, ch = (x1 - x0 + 1) // 2 * 2, (y1 - y0 + 1) // 2 * 2
        if cw < w * 0.3 or ch < h * 0.3:
            return None
        log.info("camera crop auto: %dx%d+%d+%d", cw, ch, x0, y0)
        return f"{cw}:{ch}:{x0}:{y0}"
    except Exception as e:
        log.warning("camera crop auto failed: %s", e)
        return None


def camera_input(rtsp=None, window=None):
    """Argomenti di input ffmpeg: stream RTSP oppure cattura di una finestra."""
    if rtsp:
        return ["-rtsp_transport", "tcp", "-i", rtsp]
    if window:
        return ["-f", "gdigrab", "-framerate", "5", "-i", "title=" + window]
    return None


def build_app(hub, rtsp=None, window=None, crop=None, data_dir=None):
    app = web.Application()
    app["hub"] = hub
    if data_dir is not None:
        from automation import Automation
        app["auto"] = Automation(hub, data_dir)
    app["camera_input"] = camera_input(rtsp, window)
    app["camera_crop"] = crop
    app.router.add_get("/", index_handler)
    app.router.add_get("/api/state", api_state)
    app.router.add_get("/api/reference", api_reference)
    app.router.add_post("/api/command", api_command)
    app.router.add_get("/api/history", api_history)
    app.router.add_get("/api/camera", api_camera)
    app.router.add_get("/camera.mjpg", camera_mjpeg)
    app.router.add_get("/ws", ws_handler)
    app.router.add_static("/static", STATIC_DIR)

    async def start_hub(app):
        app["hub_task"] = asyncio.create_task(hub.run())
        if app.get("auto"):
            app["auto_task"] = asyncio.create_task(app["auto"].run())

    async def stop_hub(app):
        app["hub_task"].cancel()
        if app.get("auto_task"):
            app["auto_task"].cancel()

    app.on_startup.append(start_hub)
    app.on_cleanup.append(stop_hub)
    return app


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--bind", default="127.0.0.1")
    ap.add_argument("--host", default="10.77.99.1", help="IP del device")
    ap.add_argument("--device-port", type=int, default=5555)
    ap.add_argument("--node-id", type=lambda x: int(x, 0), default=None,
                    help="default: casuale a ogni avvio")
    ap.add_argument("--payload", choices=list(PAYLOAD_SUFFIX), default="literal")
    ap.add_argument("--rtsp", default=None, help="URL RTSP della telecamera (opzionale)")
    ap.add_argument("--camera-window", default=None,
                    help="titolo di una finestra da catturare come video, es. l'emulatore")
    ap.add_argument("--camera-crop", default=None,
                    help="ritaglio ffmpeg w:h:x:y, oppure 'auto' per trovarlo da solo")
    ap.add_argument("--data-dir", default=str(DATA_DIR),
                    help="cartella per programmi, scene e storico")
    args = ap.parse_args()

    node_id = args.node_id
    if node_id is None:
        node_id = random.randint(0x10000000, 0x7FFFFFFF)
        while node_id in (0x517B4D63, 0x12345678):
            node_id = random.randint(0x10000000, 0x7FFFFFFF)

    hub = VorticeHub(args.host, args.device_port, node_id, args.payload)
    log.info("dashboard on http://%s:%d  device %s:%d  payload=%s",
             args.bind, args.port, args.host, args.device_port, args.payload)
    web.run_app(build_app(hub, args.rtsp, args.camera_window, args.camera_crop,
                               args.data_dir), host=args.bind, port=args.port, print=None)


if __name__ == "__main__":
    main()
