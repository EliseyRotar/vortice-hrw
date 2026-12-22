#!/usr/bin/env python3
"""Test automatici della dashboard contro il finto device (sim_device.py).

Non tocca il device reale: tutto gira su 127.0.0.1 con porte libere.
Uso:  python -I test_dashboard.py
"""
import asyncio
import json
import os
import socket
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import server as S          # noqa: E402
import sim_device as D      # noqa: E402

FAILS = []
sys.stdout.reconfigure(encoding="utf-8")


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


class Tap:
    """Wraps the sim so we can see the raw payload of each app message."""
    def __init__(self, dev):
        self.dev = dev
        self.payloads = []
        orig = dev._apply

        async def spy(payload):
            self.payloads.append(payload)
            await orig(payload)
        dev._apply = spy


async def wait_for(pred, timeout=5.0):
    end = asyncio.get_event_loop().time() + timeout
    while asyncio.get_event_loop().time() < end:
        if pred():
            return True
        await asyncio.sleep(0.05)
    return False


async def start_sim(strict=False):
    port = free_port()
    dev = D.SimDevice(0x517B4D63, strict_cr=strict)
    server = await asyncio.start_server(dev.handle, "127.0.0.1", port)
    return dev, server, port


async def start_hub(port, payload="literal"):
    hub = S.VorticeHub("127.0.0.1", port, 0x2468ACE0, payload)
    task = asyncio.create_task(hub.run())
    ok = await wait_for(lambda: hub.connected and hub.device_node_id)
    return hub, task, ok


async def test_protocol():
    dev, srv, port = await start_sim()
    tap = Tap(dev)
    hub, task, ok = await start_hub(port)
    check("si collega e trova il device", ok and hub.device_node_id == 0x517B4D63)
    check("topologia ricevuta", await wait_for(lambda: hub.topology != []))

    # literal (verified) payload
    await hub.set_speed(5)
    await wait_for(lambda: dev.speed == 5)
    check("velocità 5 applicata dal device", dev.speed == 5)
    check("payload literal = S5 + backslash + r", tap.payloads[-1] == "S5\\r", repr(tap.payloads[-1]))
    st = hub.state()
    check("stato velocità 'assumed' dopo un comando", st["speed"] == 5 and st["speed_source"] == "assumed")
    check("nessuna eco dal device dopo il comando", st["dev_speed"] is None)

    await hub.set_mode(2)
    await wait_for(lambda: dev.mode == 2)
    check("modalità 2 applicata dal device", dev.mode == 2)

    # cr payload
    hub.set_payload("cr")
    await hub.set_speed(1)
    await wait_for(lambda: dev.speed == 1)
    check("payload cr = S1 + CR", tap.payloads[-1] == "S1\r", repr(tap.payloads[-1]))

    # bad values
    for bad, fn in ((0, hub.set_speed), (6, hub.set_speed), (4, hub.set_mode), ("x", hub.set_speed)):
        try:
            await fn(bad)
            check(f"rifiuta valore {bad!r}", False)
        except (ValueError, TypeError):
            check(f"rifiuta valore {bad!r}", True)
    try:
        hub.set_payload("boh")
        check("rifiuta formato sconosciuto", False)
    except ValueError:
        check("rifiuta formato sconosciuto", True)

    # local change on the unit -> broadcast -> confirmed state
    dev.speed = 3
    await dev._broadcast("S", 3)
    await wait_for(lambda: hub.dev_speed == 3)
    st = hub.state()
    check("cambio locale: velocità confermata dal device", st["speed"] == 3 and st["speed_source"] == "confirmed")

    # a newer command overrides an older confirmation, and vice versa
    await asyncio.sleep(0.02)
    await hub.set_speed(4)
    st = hub.state()
    check("comando dopo conferma torna 'assumed'", st["speed"] == 4 and st["speed_source"] == "assumed")

    # another node commanding: logged, not taken as device state
    other = socket.create_connection(("127.0.0.1", port))
    other.sendall(json.dumps({"type": 8, "dest": 0, "from": 0x13572468, "msg": "S2\\r"}).encode() + b"\x00")
    await asyncio.sleep(0.3)
    other.close()
    check("comando di un altro nodo applicato dal sim", dev.speed == 2)

    # device goes away
    srv.close()
    for w in list(dev.clients):
        w.close()
    await srv.wait_closed()
    went = await wait_for(lambda: not hub.connected, 8)
    check("rileva la caduta del device", went)
    try:
        await hub.set_speed(3)
        check("comando a device spento rifiutato", False)
    except ConnectionError:
        check("comando a device spento rifiutato", True)

    # device comes back on the same port -> auto reconnect
    srv2 = await asyncio.start_server(dev.handle, "127.0.0.1", port)
    back = await wait_for(lambda: hub.connected, 12)
    check("si riconnette da solo", back and hub.reconnects >= 1)

    task.cancel()
    srv2.close()


async def test_strict_device():
    """If the real device only honored CR, the verified literal form would fail.
    This shows the dashboard can tell the difference (state stays 'assumed')."""
    dev, srv, port = await start_sim(strict=True)
    hub, task, ok = await start_hub(port, "literal")
    await hub.set_speed(5)
    await asyncio.sleep(0.3)
    check("device rigido: literal ignorato", dev.speed == 3)
    hub.set_payload("cr")
    await hub.set_speed(5)
    await wait_for(lambda: dev.speed == 5)
    check("device rigido: cr applicato", dev.speed == 5)
    task.cancel()
    srv.close()


async def test_web():
    from aiohttp.test_utils import TestServer, TestClient
    dev, srv, port = await start_sim()
    hub = S.VorticeHub("127.0.0.1", port, 0x2468ACE0)
    app = S.build_app(hub)
    client = TestClient(TestServer(app))
    await client.start_server()
    try:
        await wait_for(lambda: hub.connected and hub.device_node_id)
        r = await client.get("/")
        check("GET / serve la pagina", r.status == 200 and "Recuperatore" in await r.text())
        r = await client.get("/api/reference")
        ref = await r.json()
        check("reference: 5 velocità, 4 modalità, sequenze",
              len(ref["speeds"]) == 5 and len(ref["modes"]) == 4 and len(ref["sequences"]) >= 7)
        r = await client.get("/api/camera")
        check("camera disattivata senza --rtsp", (await r.json())["enabled"] is False)
        r = await client.post("/api/command", json={"type": "set_speed", "value": 2})
        check("POST /api/command velocità", r.status == 200 and dev.speed == 2)
        r = await client.post("/api/command", json={"type": "set_speed", "value": 9})
        check("POST valore sbagliato -> 400", r.status == 400)
        ws = await client.ws_connect("/ws")
        first = await ws.receive_json(timeout=3)
        check("ws: stato iniziale", first["type"] == "state" and first["state"]["connected"])
        await ws.send_json({"type": "set_mode", "value": 1, "id": 7})
        ack = None
        for _ in range(10):
            m = await ws.receive_json(timeout=3)
            if m["type"] == "ack":
                ack = m
                break
        check("ws: ack del comando", ack and ack["id"] == 7 and ack["ok"])
        check("ws: modalità applicata", await wait_for(lambda: dev.mode == 1))
        await ws.send_json({"type": "set_speed", "value": 0, "id": 8})
        for _ in range(10):
            m = await ws.receive_json(timeout=3)
            if m["type"] == "ack":
                break
        check("ws: errore leggibile su valore sbagliato", m["ok"] is False and "1 a 5" in m["error"])
        await ws.close()
    finally:
        await client.close()
        srv.close()


async def test_automation():
    import tempfile, time as T
    from aiohttp.test_utils import TestServer, TestClient
    dev, srv, port = await start_sim()
    tmp = tempfile.mkdtemp(prefix="vortice_test_")
    hub = S.VorticeHub("127.0.0.1", port, 0x2468ACE0)
    app = S.build_app(hub, data_dir=tmp)
    auto = app["auto"]
    client = TestClient(TestServer(app))
    await client.start_server()

    async def cmd(body):
        r = await client.post("/api/command", json=body)
        return r.status, await r.json()
    try:
        await wait_for(lambda: hub.connected and hub.device_node_id)
        await cmd({"type": "set_speed", "value": 2})
        # boost: 0.02 min = 1.2 s, poi torna a 2
        st, j = await cmd({"type": "boost", "minutes": 0.02, "speed": 5})
        check("boost: parte a velocità 5", st == 200 and dev.speed == 5 and j["state"]["auto"]["boost"])
        await asyncio.sleep(1.4)
        await auto.tick()
        check("boost: finito torna alla velocità di prima", await wait_for(lambda: dev.speed == 2) and auto.boost is None)
        st, j = await cmd({"type": "boost", "minutes": 999})
        check("boost: durata assurda rifiutata con codice", st == 400 and j["code"] == "boost_minutes")
        # scene
        st, j = await cmd({"type": "apply_scene", "id": "purge"})
        check("scena 'Ricambio rapido' = S5 M2", st == 200 and await wait_for(lambda: dev.speed == 5 and dev.mode == 2))
        st, j = await cmd({"type": "save_scene", "scene": {"name": "Test", "speed": 3, "mode": 1}})
        sid = [x for x in j["state"]["auto"]["scenes"] if x["name"] == "Test"][0]["id"]
        await cmd({"type": "apply_scene", "id": sid})
        check("scena nuova salvata e applicata", await wait_for(lambda: dev.speed == 3 and dev.mode == 1))
        await cmd({"type": "delete_scene", "id": sid})
        check("scena cancellata", all(x["id"] != sid for x in auto.scenes))
        # programma: regola per il minuto attuale
        lt = T.localtime()
        rule = {"days": [lt.tm_wday], "time": T.strftime("%H:%M", lt), "speed": 4, "mode": 0}
        st, j = await cmd({"type": "save_schedule", "rule": rule})
        check("programma salvato", st == 200 and len(auto.schedules) == 1)
        await auto.tick()
        check("programma eseguito all'ora giusta", await wait_for(lambda: dev.speed == 4 and dev.mode == 0))
        dev.speed = 1
        await auto.tick()
        await asyncio.sleep(0.2)
        check("programma non ripetuto nello stesso minuto", dev.speed == 1)
        st, j = await cmd({"type": "save_schedule", "rule": {"days": [], "time": "07:00", "speed": 3}})
        check("programma senza giorni rifiutato", st == 400 and j["code"] == "schedule_days")
        st, j = await cmd({"type": "save_schedule", "rule": {"days": [1], "time": "25:00", "speed": 3}})
        check("orario sbagliato rifiutato", st == 400 and j["code"] == "schedule_time")
        await cmd({"type": "save_schedule", "rule": {"days": list(range(7)), "time": "03:30", "mode": 1}})
        check("prossima esecuzione calcolata", auto.next_run() is not None)
        # filtro
        st, j = await cmd({"type": "filter_reset", "interval_days": 90})
        f = j["state"]["auto"]["filter"]
        check("filtro azzerato, intervallo 90", f["interval_days"] == 90 and f["days_used"] < 0.01)
        st, j = await cmd({"type": "filter_interval", "interval_days": 7})
        check("intervallo filtro non valido rifiutato", st == 400)
        # storico e statistiche
        r = await client.get("/api/history?hours=1")
        h = (await r.json())["events"]
        check("storico registra comandi e origine", any(e["src"] == "boost" for e in h) and any(e["src"] == "scene" for e in h))
        # mezz'ora fittizia a velocità 5 (38 m³/h) prima di tutto il resto -> ~19 m³
        lt = T.localtime()
        midnight = T.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1))
        t0 = max(midnight + 1, T.time() - 1800)
        auto.history.insert(0, {"ts": t0, "what": "speed", "value": 5, "src": "user"})
        stats = auto.stats()
        expect = (T.time() - t0) / 3600 * 38
        check("statistiche: m³ di oggi calcolati", abs(stats["m3_today"] - expect) < 1.5, (stats, expect))
        # cambio locale finisce nello storico come 'device'
        await dev._broadcast("S", 3)
        check("cambio locale nello storico", await wait_for(lambda: auto.history[-1]["src"] == "device"))
        # frame monitor
        check("monitor frame: in e out", any(f["dir"] == "in" for f in hub.frames) and any(f["dir"] == "out" for f in hub.frames))
        # persistenza: nuovo hub/app sulla stessa cartella
        hub2 = S.VorticeHub("127.0.0.1", 1, 0x11111111)
        app2 = S.build_app(hub2, data_dir=tmp)
        st2 = S.full_state(app2)
        check("dopo riavvio: programmi e scene ricaricati", len(app2["auto"].schedules) == 2 and app2["auto"].scenes)
        check("dopo riavvio: ultimo stato salvato", st2["speed"] == 3 and st2["speed_source"] == "stored")
        # eventi con chiave per la traduzione
        check("eventi con chiave per la UI", any(e.get("key") == "ev_cmd_speed" for e in hub.events))
        st, j = await cmd({"type": "set_speed", "value": 9})
        check("errore velocità con codice", j["code"] == "speed_range")
    finally:
        await client.close()
        srv.close()


async def main():
    await test_protocol()
    await test_strict_device()
    await test_web()
    await test_automation()
    print(f"\n{'TUTTO OK' if not FAILS else str(len(FAILS)) + ' FALLITI: ' + ', '.join(FAILS)}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
