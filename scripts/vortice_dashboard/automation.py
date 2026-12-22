"""Funzioni extra fatte nel software, sopra i soli comandi S/M del device.

Il device sa fare solo due cose via rete: velocità 1-5 e modalità 0-3. Tutto
quello che segue lo fa il server, salvato su disco così sopravvive ai riavvii:
  - boost a tempo: velocità alta per N minuti, poi torna a quella di prima
  - programmi settimanali: a un'ora e in certi giorni manda velocità e/o modalità
  - scene: combinazioni velocità + modalità con un nome
  - storico: ogni cambio (comando o cambio locale) con l'origine
  - statistiche stimate: m³ ricambiati oggi, ore per velocità
  - filtro: giorni dalla sostituzione, contati dal server (il contatore del
    device non è leggibile via rete)
"""

import asyncio
import json
import pathlib
import time
import uuid

FLOW = {1: 6, 2: 10, 3: 15, 4: 21, 5: 38}   # m³/h dal libretto
HISTORY_MAX_DAYS = 31
DEFAULT_SCENES = [
    {"id": "night", "name": "Notte", "speed": 1, "mode": 0},
    {"id": "day", "name": "Giorno", "speed": 3, "mode": 0},
    {"id": "fresh", "name": "Aria fresca", "speed": 4, "mode": 1},
    {"id": "purge", "name": "Ricambio rapido", "speed": 5, "mode": 2},
]


class AutoError(ValueError):
    def __init__(self, code, text):
        super().__init__(text)
        self.code = code


class Automation:
    def __init__(self, hub, data_dir):
        self.hub = hub
        self.dir = pathlib.Path(data_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.file = self.dir / "automation.json"
        self.hist_file = self.dir / "history.jsonl"
        self.schedules = []
        self.scenes = [dict(s) for s in DEFAULT_SCENES]
        self.boost = None          # {"until", "speed", "restore", "started"}
        self.filter = {"since": time.time(), "interval_days": 180}
        self.last_known = {}       # {"speed": [v, ts], "mode": [v, ts]}
        self.fired = {}            # rule id -> "YYYY-MM-DD HH:MM"
        self.history = []          # [{"ts","what","value","src"}]
        self._load()
        hub.recorder = self.record
        hub.stored = self.last_known

    # ------------------------------------------------------------ persistence
    def _load(self):
        if self.file.exists():
            try:
                d = json.loads(self.file.read_text(encoding="utf-8"))
                self.schedules = d.get("schedules", [])
                self.scenes = d.get("scenes", self.scenes)
                self.boost = d.get("boost")
                self.filter = d.get("filter", self.filter)
                self.last_known = d.get("last_known", {})
                self.fired = d.get("fired", {})
            except Exception:
                pass
        if self.hist_file.exists():
            cut = time.time() - HISTORY_MAX_DAYS * 86400
            for line in self.hist_file.read_text(encoding="utf-8").splitlines():
                try:
                    e = json.loads(line)
                    if e["ts"] >= cut:
                        self.history.append(e)
                except Exception:
                    pass

    def save(self):
        d = {"schedules": self.schedules, "scenes": self.scenes, "boost": self.boost,
             "filter": self.filter, "last_known": self.last_known, "fired": self.fired}
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.file)

    # ------------------------------------------------------------ history
    def record(self, what, value, src):
        """Chiamato dall'hub a ogni comando inviato o cambio locale ricevuto."""
        now = time.time()
        e = {"ts": now, "what": what, "value": value, "src": src}
        self.history.append(e)
        self.last_known[what] = [value, now]
        with self.hist_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(e) + "\n")
        self.save()

    def history_since(self, seconds):
        cut = time.time() - seconds
        return [e for e in self.history if e["ts"] >= cut]

    def _speed_timeline(self, start, end):
        """Segmenti (t0, t1, speed) fra start ed end, dalla cronologia."""
        speed = None
        for e in self.history:
            if e["what"] == "speed" and e["ts"] <= start:
                speed = e["value"]
        segs, t = [], start
        for e in self.history:
            if e["what"] != "speed" or e["ts"] <= start or e["ts"] > end:
                continue
            if speed is not None:
                segs.append((t, e["ts"], speed))
            t, speed = e["ts"], e["value"]
        if speed is not None:
            segs.append((t, end, speed))
        return segs

    def stats(self):
        now = time.time()
        lt = time.localtime(now)
        midnight = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1))
        hours = {str(s): 0.0 for s in FLOW}
        m3 = 0.0
        for t0, t1, s in self._speed_timeline(midnight, now):
            h = (t1 - t0) / 3600
            hours[str(s)] += h
            m3 += h * FLOW.get(s, 0)
        known = sum(hours.values())
        return {"m3_today": round(m3, 1), "hours_today": {k: round(v, 2) for k, v in hours.items()},
                "tracked_hours_today": round(known, 2),
                "commands_today": sum(1 for e in self.history if e["ts"] >= midnight and e["src"] != "device"),
                "local_changes_today": sum(1 for e in self.history if e["ts"] >= midnight and e["src"] == "device")}

    # ------------------------------------------------------------ boost
    async def start_boost(self, minutes, speed=5):
        minutes, speed = float(minutes), int(speed)
        if not 0 < minutes <= 240:
            raise AutoError("boost_minutes", "Il boost dura da 1 a 240 minuti")
        cur = self.hub.state()["speed"]
        restore = self.boost["restore"] if self.boost else cur
        await self.hub.set_speed(speed, src="boost")
        self.boost = {"started": time.time(), "until": time.time() + minutes * 60,
                      "speed": speed, "restore": restore}
        self.save()
        self.hub._event("auto", f"Boost velocità {speed} per {minutes:g} min",
                        key="ev_boost_on", args=[speed, round(minutes, 2)])

    async def cancel_boost(self, restore=True):
        b, self.boost = self.boost, None
        self.save()
        if b and restore and b.get("restore"):
            await self.hub.set_speed(b["restore"], src="boost")
        self.hub._event("auto", "Boost finito", key="ev_boost_off", args=[])

    # ------------------------------------------------------------ schedules
    def save_schedule(self, rule):
        days = sorted({int(d) for d in rule.get("days", []) if 0 <= int(d) <= 6})
        hh, mm = str(rule.get("time", "")).split(":")
        hh, mm = int(hh), int(mm)
        if not (0 <= hh < 24 and 0 <= mm < 60):
            raise AutoError("schedule_time", "Orario non valido")
        speed = rule.get("speed")
        mode = rule.get("mode")
        speed = None if speed in (None, "") else int(speed)
        mode = None if mode in (None, "") else int(mode)
        if speed is None and mode is None:
            raise AutoError("schedule_empty", "Scegli almeno velocità o modalità")
        if speed is not None and speed not in FLOW:
            raise AutoError("speed_range", "La velocità va da 1 a 5")
        if mode is not None and mode not in (0, 1, 2, 3):
            raise AutoError("mode_range", "La modalità va da 0 a 3")
        if not days:
            raise AutoError("schedule_days", "Scegli almeno un giorno")
        r = {"id": rule.get("id") or uuid.uuid4().hex[:8], "enabled": bool(rule.get("enabled", True)),
             "days": days, "time": f"{hh:02d}:{mm:02d}", "speed": speed, "mode": mode,
             "label": str(rule.get("label", ""))[:40]}
        self.schedules = [x for x in self.schedules if x["id"] != r["id"]] + [r]
        self.schedules.sort(key=lambda x: x["time"])
        self.save()
        return r

    def delete_schedule(self, rid):
        self.schedules = [x for x in self.schedules if x["id"] != rid]
        self.save()

    def next_run(self, now=None):
        now = now or time.time()
        best = None
        for r in self.schedules:
            if not r["enabled"]:
                continue
            hh, mm = map(int, r["time"].split(":"))
            for add in range(0, 8):
                lt = time.localtime(now + add * 86400)
                if lt.tm_wday not in r["days"]:
                    continue
                t = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, hh, mm, 0, 0, 0, -1))
                if t > now:
                    if best is None or t < best[0]:
                        best = (t, r)
                    break
        return {"ts": best[0], "rule": best[1]} if best else None

    async def _run_rule(self, r, src="schedule"):
        if r.get("speed") is not None:
            await self.hub.set_speed(r["speed"], src=src)
        if r.get("mode") is not None:
            await self.hub.set_mode(r["mode"], src=src)

    # ------------------------------------------------------------ scenes
    def save_scene(self, sc):
        name = str(sc.get("name", "")).strip()[:30]
        if not name:
            raise AutoError("scene_name", "La scena ha bisogno di un nome")
        speed, mode = int(sc["speed"]), int(sc["mode"])
        if speed not in FLOW or mode not in (0, 1, 2, 3):
            raise AutoError("scene_values", "Valori della scena non validi")
        s = {"id": sc.get("id") or uuid.uuid4().hex[:8], "name": name, "speed": speed, "mode": mode}
        self.scenes = [x for x in self.scenes if x["id"] != s["id"]] + [s]
        self.save()
        return s

    def delete_scene(self, sid):
        self.scenes = [x for x in self.scenes if x["id"] != sid]
        self.save()

    async def apply_scene(self, sid):
        sc = next((x for x in self.scenes if x["id"] == sid), None)
        if not sc:
            raise AutoError("scene_missing", "Scena non trovata")
        await self.hub.set_speed(sc["speed"], src="scene")
        await self.hub.set_mode(sc["mode"], src="scene")
        self.hub._event("auto", f"Scena {sc['name']}", key="ev_scene", args=[sc["name"]])

    # ------------------------------------------------------------ filter
    def filter_reset(self, interval_days=None):
        if interval_days is not None:
            if int(interval_days) not in (90, 180, 365):
                raise AutoError("filter_interval", "Intervallo filtro: 90, 180 o 365 giorni")
            self.filter["interval_days"] = int(interval_days)
        self.filter["since"] = time.time()
        self.save()

    def filter_set_interval(self, interval_days):
        if int(interval_days) not in (90, 180, 365):
            raise AutoError("filter_interval", "Intervallo filtro: 90, 180 o 365 giorni")
        self.filter["interval_days"] = int(interval_days)
        self.save()

    # ------------------------------------------------------------ loop
    async def run(self, tick=5.0):
        while True:
            try:
                await self.tick()
            except asyncio.CancelledError:
                raise
            except Exception as e:  # un comando fallito non ferma il ciclo
                self.hub._event("error", f"Automazione: {e}", key="ev_auto_error", args=[str(e)])
            await asyncio.sleep(tick)

    async def tick(self, now=None):
        now = now or time.time()
        if self.boost and now >= self.boost["until"] and self.hub.connected:
            await self.cancel_boost(restore=True)
        lt = time.localtime(now)
        stamp = time.strftime("%Y-%m-%d %H:%M", lt)
        hm = time.strftime("%H:%M", lt)
        for r in self.schedules:
            if not r["enabled"] or r["time"] != hm or lt.tm_wday not in r["days"]:
                continue
            if self.fired.get(r["id"]) == stamp or not self.hub.connected:
                continue
            self.fired[r["id"]] = stamp
            self.save()
            await self._run_rule(r)
            self.hub._event("auto", f"Programma {r['time']}", key="ev_schedule", args=[r["time"], r.get("label", "")])

    def state(self):
        now = time.time()
        f = self.filter
        used = (now - f["since"]) / 86400
        return {
            "boost": dict(self.boost, remaining=max(0, self.boost["until"] - now)) if self.boost else None,
            "schedules": self.schedules,
            "next_run": self.next_run(now),
            "scenes": self.scenes,
            "filter": {"since": f["since"], "interval_days": f["interval_days"],
                       "days_used": round(used, 1),
                       "pct": round(min(100, used / f["interval_days"] * 100), 1)},
            "stats": self.stats(),
        }

    # ------------------------------------------------------------ requests
    async def handle(self, kind, data):
        """Richieste extra da WebSocket o REST. Ritorna True se gestita."""
        if kind == "boost":
            await self.start_boost(data.get("minutes", 15), data.get("speed", 5))
        elif kind == "cancel_boost":
            await self.cancel_boost(restore=True)
        elif kind == "save_schedule":
            self.save_schedule(data["rule"])
        elif kind == "delete_schedule":
            self.delete_schedule(data["id"])
        elif kind == "run_schedule":
            r = next((x for x in self.schedules if x["id"] == data["id"]), None)
            if not r:
                raise AutoError("schedule_missing", "Programma non trovato")
            await self._run_rule(r, src="schedule")
        elif kind == "save_scene":
            self.save_scene(data["scene"])
        elif kind == "delete_scene":
            self.delete_scene(data["id"])
        elif kind == "apply_scene":
            await self.apply_scene(data["id"])
        elif kind == "filter_reset":
            self.filter_reset(data.get("interval_days"))
        elif kind == "filter_interval":
            self.filter_set_interval(data["interval_days"])
        else:
            return False
        self.hub._notify()
        return True
