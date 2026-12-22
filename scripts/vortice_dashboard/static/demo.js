/* Modalità demo: sostituisce il server con un recuperatore simulato nel browser.
 *
 * Va caricato PRIMA di app.js. Finge un WebSocket e due endpoint REST con gli stessi
 * messaggi del vero server.py, così l'interfaccia è identica a quella collegata al
 * dispositivo. Nessun dato esce dalla pagina; i programmi e lo storico restano in
 * localStorage. Le automazioni sono una traduzione di automation.py.
 */
"use strict";
(function () {
const KEY = "vx-demo-v1";
const FLOW = { 1: 6, 2: 10, 3: 15, 4: 21, 5: 38 };
const ME = 0x1a2b3c4d, DEV = 0x5a1c0de1;
const hex = (n) => "0x" + n.toString(16).toUpperCase().padStart(8, "0");
const now = () => Date.now() / 1000;

class CmdErr extends Error { constructor(code, text) { super(text); this.code = code; } }

// ------------------------------------------------------------------ dati salvati
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function at(dayOffset, h, m, jitter, r) {
  const d = new Date(); d.setDate(d.getDate() - dayOffset); d.setHours(h, m, 0, 0);
  return d.getTime() / 1000 + (jitter ? Math.round((r() - .5) * jitter * 60) : 0);
}
function seed() {
  const h = [], r = rng(7), t0 = now();
  const add = (ts, what, value, src) => { if (ts < t0 - 20) h.push({ ts, what, value, src }); };
  for (let d = 8; d >= 0; d--) {
    const T = (hh, mm, j) => at(d, hh, mm, j, r);
    add(T(7, 0, 0), "speed", 3, "schedule"); add(T(7, 0, 0) + 1, "mode", 0, "schedule");
    const cook = T(12, 20, 30);
    add(cook, "speed", 4, "user"); add(cook + 1500 + r() * 900, "speed", 3, "user");
    if (r() < .6) { const w = T(15, 40, 40); add(w, "speed", 2, "device"); add(w + 1200, "speed", 3, "user"); }
    const b = T(18, 30, 40);
    add(b, "speed", 5, "boost"); add(b + 900, "speed", 3, "boost");
    if (d % 3 === 0) { const s = T(21, 0, 20); add(s, "speed", 4, "scene"); add(s + 1, "mode", 1, "scene"); add(s + 5400, "speed", 3, "scene"); add(s + 5401, "mode", 0, "scene"); }
    add(T(23, 0, 0), "speed", 1, "schedule");
  }
  h.sort((a, b) => a.ts - b.ts);
  const lk = {};
  h.forEach((e) => { lk[e.what] = [e.value, e.ts]; });
  return {
    history: h, last_known: lk, fired: {}, boost: null,
    filter: { since: t0 - 74 * 86400, interval_days: 180 },
    scenes: [
      { id: "night", name: "Notte", speed: 1, mode: 0 }, { id: "day", name: "Giorno", speed: 3, mode: 0 },
      { id: "fresh", name: "Aria fresca", speed: 4, mode: 1 }, { id: "purge", name: "Ricambio rapido", speed: 5, mode: 2 },
    ],
    schedules: [
      { id: "s1", enabled: true, days: [0, 1, 2, 3, 4, 5, 6], time: "23:00", speed: 1, mode: 0, label: "Notte" },
      { id: "s2", enabled: true, days: [0, 1, 2, 3, 4], time: "07:00", speed: 3, mode: 0, label: "Giorno" },
    ],
  };
}
let D;
try { D = JSON.parse(localStorage.getItem(KEY)); } catch (e) { D = null; }
if (!D || !D.history) D = seed();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(D)); } catch (e) { /* quota */ } };

// ------------------------------------------------------------------ stato del finto hub
const V = { cmd_speed: null, cmd_mode: null, cmd_speed_at: null, cmd_mode_at: null,
  dev_speed: null, dev_mode: null, dev_speed_at: null, dev_mode_at: null,
  events: [], frames: [], msg_count: 0, reconnects: 0, last_seen: now(), since: now() };
const sockets = new Set();
let payload = "literal";

function event(kind, text, key, args) {
  V.events.push({ ts: now(), kind, text, key, args: args || [] });
  if (V.events.length > 100) V.events.shift();
}
function frame(dir, obj) {
  V.frames.push({ ts: now(), dir, type: obj.type, raw: JSON.stringify(obj).slice(0, 300) });
  if (V.frames.length > 120) V.frames.shift();
  if (dir === "in") { V.msg_count++; V.last_seen = now(); }
}
function merge(what) {
  const c = V["cmd_" + what], ca = V["cmd_" + what + "_at"], d = V["dev_" + what], da = V["dev_" + what + "_at"];
  if (c == null && d == null) { const st = D.last_known[what]; return st ? [st[0], "stored"] : [null, "unknown"]; }
  if (d != null && (c == null || (da || 0) >= (ca || 0))) return [d, "confirmed"];
  return [c, "assumed"];
}
function record(what, value, src) {
  const ts = now();
  D.history.push({ ts, what, value, src }); D.last_known[what] = [value, ts];
  const cut = ts - 31 * 86400; while (D.history.length && D.history[0].ts < cut) D.history.shift();
  save();
}
function hubState() {
  const [speed, ss] = merge("speed"), [mode, ms] = merge("mode");
  return {
    connected: true, host: "10.77.99.1:5555", node_id: hex(ME), device_node_id: hex(DEV),
    topology: [hex(ME), hex(DEV)], payload,
    speed, speed_source: ss, mode, mode_source: ms,
    cmd_speed: V.cmd_speed, cmd_mode: V.cmd_mode, dev_speed: V.dev_speed, dev_mode: V.dev_mode,
    dev_speed_at: V.dev_speed_at, dev_mode_at: V.dev_mode_at,
    last_seen: V.last_seen, connected_since: V.since, msg_count: V.msg_count, reconnects: V.reconnects,
    last_error: null, server_time: now(),
    stored: D.last_known, events: V.events.slice(-60), frames: V.frames.slice(-60),
  };
}

// ------------------------------------------------------------------ comandi
function sendCmd(letter, value, src, evKey) {
  frame("out", { type: 8, dest: 0, from: ME, msg: `${letter}${value}\\r` });
  const t = now();
  if (letter === "S") { V.cmd_speed = value; V.cmd_speed_at = t; } else { V.cmd_mode = value; V.cmd_mode_at = t; }
  event("cmd", letter === "S" ? `Inviata velocità ${value}` : `Inviata modalità ${value}`, evKey, [value, src]);
  record(letter === "S" ? "speed" : "mode", value, src);
}
function setSpeed(v, src = "user") {
  v = Number(v);
  if (![1, 2, 3, 4, 5].includes(v)) throw new CmdErr("speed_range", "La velocità va da 1 a 5");
  sendCmd("S", v, src, "ev_cmd_speed");
}
function setMode(v, src = "user") {
  v = Number(v);
  if (![0, 1, 2, 3].includes(v)) throw new CmdErr("mode_range", "La modalità va da 0 a 3");
  sendCmd("M", v, src, "ev_cmd_mode");
}
function panelPress() {
  const cur = merge("speed")[0] || 3, opts = [1, 2, 3, 4, 5].filter((s) => s !== cur);
  const v = opts[Math.floor(Math.random() * opts.length)], t = now();
  V.dev_speed = v; V.dev_speed_at = t;
  frame("in", { type: 8, dest: 0, from: DEV, msg: `S${v}` });
  event("state", `Dal pannello: velocità ${v}`, "ev_dev_speed", [v]);
  record("speed", v, "device"); broadcast();
}

// ------------------------------------------------------------------ automazioni (da automation.py)
function timeline(start, end) {
  let speed = null;
  for (const e of D.history) if (e.what === "speed" && e.ts <= start) speed = e.value;
  const segs = []; let t = start;
  for (const e of D.history) {
    if (e.what !== "speed" || e.ts <= start || e.ts > end) continue;
    if (speed != null) segs.push([t, e.ts, speed]);
    t = e.ts; speed = e.value;
  }
  if (speed != null) segs.push([t, end, speed]);
  return segs;
}
function stats() {
  const n = now(), mid = new Date(); mid.setHours(0, 0, 0, 0);
  const m0 = mid.getTime() / 1000, hours = { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0 };
  let m3 = 0;
  for (const [a, b, s] of timeline(m0, n)) { const h = (b - a) / 3600; hours[s] += h; m3 += h * FLOW[s]; }
  const r2 = (x) => Math.round(x * 100) / 100;
  return {
    m3_today: Math.round(m3 * 10) / 10,
    hours_today: Object.fromEntries(Object.entries(hours).map(([k, v]) => [k, r2(v)])),
    tracked_hours_today: r2(Object.values(hours).reduce((a, b) => a + b, 0)),
    commands_today: D.history.filter((e) => e.ts >= m0 && e.src !== "device").length,
    local_changes_today: D.history.filter((e) => e.ts >= m0 && e.src === "device").length,
  };
}
function nextRun() {
  const n = now(); let best = null;
  for (const r of D.schedules) {
    if (!r.enabled) continue;
    const [hh, mm] = r.time.split(":").map(Number);
    for (let add = 0; add < 8; add++) {
      const d = new Date(n * 1000 + add * 864e5), wd = (d.getDay() + 6) % 7;
      if (!r.days.includes(wd)) continue;
      d.setHours(hh, mm, 0, 0);
      const t = d.getTime() / 1000;
      if (t > n) { if (!best || t < best.ts) best = { ts: t, rule: r }; break; }
    }
  }
  return best;
}
function autoState() {
  const n = now(), f = D.filter, used = (n - f.since) / 86400;
  return {
    boost: D.boost ? Object.assign({}, D.boost, { remaining: Math.max(0, D.boost.until - n) }) : null,
    schedules: D.schedules, next_run: nextRun(), scenes: D.scenes,
    filter: { since: f.since, interval_days: f.interval_days, days_used: Math.round(used * 10) / 10,
      pct: Math.round(Math.min(100, used / f.interval_days * 100) * 10) / 10 },
    stats: stats(),
  };
}
const uid = () => Math.random().toString(16).slice(2, 10);
function startBoost(minutes, speed) {
  minutes = Number(minutes); speed = Number(speed);
  if (!(minutes > 0 && minutes <= 240)) throw new CmdErr("boost_minutes", "Il boost dura da 1 a 240 minuti");
  const restore = D.boost ? D.boost.restore : merge("speed")[0];
  setSpeed(speed, "boost");
  D.boost = { started: now(), until: now() + minutes * 60, speed, restore }; save();
  event("auto", `Boost velocità ${speed} per ${minutes} min`, "ev_boost_on", [speed, Math.round(minutes * 100) / 100]);
}
function cancelBoost() {
  const b = D.boost; D.boost = null; save();
  if (b && b.restore) setSpeed(b.restore, "boost");
  event("auto", "Boost finito", "ev_boost_off", []);
}
function saveSchedule(rule) {
  const days = [...new Set((rule.days || []).map(Number).filter((d) => d >= 0 && d <= 6))].sort();
  const m = /^(\d{1,2}):(\d{2})$/.exec(String(rule.time || ""));
  if (!m || +m[1] > 23 || +m[2] > 59) throw new CmdErr("schedule_time", "Orario non valido");
  const speed = rule.speed === "" || rule.speed == null ? null : Number(rule.speed);
  const mode = rule.mode === "" || rule.mode == null ? null : Number(rule.mode);
  if (speed === null && mode === null) throw new CmdErr("schedule_empty", "Scegli almeno velocità o modalità");
  if (speed !== null && !FLOW[speed]) throw new CmdErr("speed_range", "La velocità va da 1 a 5");
  if (mode !== null && ![0, 1, 2, 3].includes(mode)) throw new CmdErr("mode_range", "La modalità va da 0 a 3");
  if (!days.length) throw new CmdErr("schedule_days", "Scegli almeno un giorno");
  const r = { id: rule.id || uid(), enabled: rule.enabled !== false, days, time: `${m[1].padStart(2, "0")}:${m[2]}`, speed, mode, label: String(rule.label || "").slice(0, 40) };
  D.schedules = D.schedules.filter((x) => x.id !== r.id).concat([r]).sort((a, b) => a.time.localeCompare(b.time)); save();
}
function runRule(r, src) { if (r.speed != null) setSpeed(r.speed, src); if (r.mode != null) setMode(r.mode, src); }
function saveScene(sc) {
  const name = String(sc.name || "").trim().slice(0, 30);
  if (!name) throw new CmdErr("scene_name", "La scena ha bisogno di un nome");
  const speed = Number(sc.speed), mode = Number(sc.mode);
  if (!FLOW[speed] || ![0, 1, 2, 3].includes(mode)) throw new CmdErr("scene_values", "Valori della scena non validi");
  const s = { id: sc.id || uid(), name, speed, mode };
  D.scenes = D.scenes.filter((x) => x.id !== s.id).concat([s]); save();
}
function setInterval_(v) {
  v = Number(v);
  if (![90, 180, 365].includes(v)) throw new CmdErr("filter_interval", "Intervallo filtro: 90, 180 o 365 giorni");
  D.filter.interval_days = v;
}
function dispatch(d) {
  switch (d.type) {
    case "set_speed": return setSpeed(d.value);
    case "set_mode": return setMode(d.value);
    case "set_payload":
      if (!["literal", "cr"].includes(d.value)) throw new CmdErr("payload", "Formato non valido");
      payload = d.value; return event("info", `Formato comando: ${d.value}`, "ev_payload", [d.value]);
    case "ping": return;
    case "boost": return startBoost(d.minutes ?? 15, d.speed ?? 5);
    case "cancel_boost": return cancelBoost();
    case "save_schedule": return saveSchedule(d.rule);
    case "delete_schedule": D.schedules = D.schedules.filter((x) => x.id !== d.id); return save();
    case "run_schedule": {
      const r = D.schedules.find((x) => x.id === d.id);
      if (!r) throw new CmdErr("schedule_missing", "Programma non trovato");
      return runRule(r, "schedule");
    }
    case "save_scene": return saveScene(d.scene);
    case "delete_scene": D.scenes = D.scenes.filter((x) => x.id !== d.id); return save();
    case "apply_scene": {
      const sc = D.scenes.find((x) => x.id === d.id);
      if (!sc) throw new CmdErr("scene_missing", "Scena non trovata");
      setSpeed(sc.speed, "scene"); setMode(sc.mode, "scene");
      return event("auto", `Scena ${sc.name}`, "ev_scene", [sc.name]);
    }
    case "filter_reset":
      if (d.interval_days != null) setInterval_(d.interval_days);
      D.filter.since = now(); return save();
    case "filter_interval": setInterval_(d.interval_days); return save();
    default: throw new CmdErr("unknown", "Richiesta sconosciuta: " + d.type);
  }
}

function tick() {
  const n = now();
  if (D.boost && n >= D.boost.until) { cancelBoost(); }
  const d = new Date(), hm = `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
  const stamp = `${d.toDateString()} ${hm}`, wd = (d.getDay() + 6) % 7;
  for (const r of D.schedules) {
    if (!r.enabled || r.time !== hm || !r.days.includes(wd) || D.fired[r.id] === stamp) continue;
    D.fired[r.id] = stamp; save(); runRule(r, "schedule");
    event("auto", `Programma ${r.time}`, "ev_schedule", [r.time, r.label || ""]);
  }
}
// traffico di mantenimento della mesh, come il vero nodo
function keepalive() {
  frame("out", { nodeId: ME, type: 5, dest: DEV, from: ME, subs: [] });
  setTimeout(() => { frame("in", { nodeId: DEV, type: 6, dest: ME, from: DEV, subs: [] }); broadcast(); }, 90);
}

// ------------------------------------------------------------------ finto WebSocket
const fullState = () => Object.assign(hubState(), { auto: autoState(), camera: false });
let pending = false;
function broadcast() {
  if (pending) return; pending = true;
  setTimeout(() => {
    pending = false;
    const msg = JSON.stringify({ type: "state", state: fullState() });
    sockets.forEach((s) => s.readyState === 1 && s.onmessage && s.onmessage({ data: msg }));
  }, 40);
}
class FakeWebSocket {
  constructor() {
    this.readyState = 0; this.onopen = this.onmessage = this.onclose = this.onerror = null;
    sockets.add(this);
    setTimeout(() => {
      this.readyState = 1; this.onopen && this.onopen({});
      this.onmessage && this.onmessage({ data: JSON.stringify({ type: "state", state: fullState() }) });
    }, 120);
  }
  send(raw) {
    const m = JSON.parse(raw);
    setTimeout(() => {
      let ack;
      try { dispatch(m); ack = { type: "ack", id: m.id, ok: true }; }
      catch (e) { ack = { type: "ack", id: m.id, ok: false, error: e.message, code: e.code || "error" }; }
      this.onmessage && this.onmessage({ data: JSON.stringify(ack) });
      broadcast();
    }, 60 + Math.random() * 90);
  }
  close() { this.readyState = 3; sockets.delete(this); }
}
window.WebSocket = FakeWebSocket;

// ------------------------------------------------------------------ finto REST
const REFERENCE = { sequences: [
  { name: "Imposta MASTER", keys: "M M V V F F", final: "M" },
  { name: "Imposta SLAVE (default)", keys: "M M V V F F", final: "V" },
  { name: "Unità PARI", keys: "V V F F M M", final: "V" },
  { name: "Unità DISPARI", keys: "V V F F M M", final: "F" },
  { name: "SSID univoco (dal MASTER)", keys: "M M V V M M", final: "V" },
  { name: "Reset SSID globale", keys: "M V F M V F", final: "M" },
  { name: "Reset contatore filtro", keys: "M M V V M M", final: "F" },
] };
const realFetch = window.fetch.bind(window);
const json = (o) => Promise.resolve(new Response(JSON.stringify(o), { headers: { "Content-Type": "application/json" } }));
window.fetch = function (url, opts) {
  const u = String(url);
  if (u.includes("api/history")) {
    const h = Math.min(744, Math.max(1, parseFloat((u.split("hours=")[1] || "24")) || 24));
    const cut = now() - h * 3600;
    return json({ hours: h, events: D.history.filter((e) => e.ts >= cut) });
  }
  if (u.includes("api/reference")) return json(REFERENCE);
  return realFetch(url, opts);
};

// ------------------------------------------------------------------ avvio e barra demo
event("info", "Collegato a 10.77.99.1:5555", "ev_connected", ["10.77.99.1:5555"]);
event("info", `Recuperatore trovato: ${hex(DEV)}`, "ev_device", [hex(DEV)]);
frame("out", { nodeId: ME, type: 5, dest: 0, from: ME, subs: [] });
frame("in", { nodeId: DEV, type: 6, dest: ME, from: DEV, subs: [] });
setInterval(tick, 1000);
setInterval(keepalive, 6000);

const TXT = {
  it: { tag: "Demo", note: "Recuperatore simulato nel browser. Nessun comando esce da questa pagina.", press: "Simula tasto sul pannello", reset: "Azzera demo", repo: "Codice" },
  en: { tag: "Demo", note: "Simulated unit running in your browser. No command leaves this page.", press: "Simulate a panel press", reset: "Reset demo", repo: "Source" },
  ru: { tag: "Демо", note: "Имитация установки прямо в браузере. Ни одна команда не покидает страницу.", press: "Имитировать кнопку на панели", reset: "Сбросить демо", repo: "Код" },
};
function bar() {
  const css = document.createElement("style");
  css.textContent = `.demo-bar{position:fixed;right:14px;bottom:14px;z-index:60;max-width:min(430px,calc(100vw - 28px));display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;padding:10px 12px;border:1px solid var(--line-2);border-radius:14px;background:color-mix(in srgb,var(--card) 92%,transparent);backdrop-filter:blur(10px);box-shadow:0 10px 30px rgba(0,0,0,.35);font-size:.78rem;color:var(--ink-2)}
.demo-bar b{font-family:"Unbounded",sans-serif;font-size:.66rem;letter-spacing:.06em;padding:3px 8px;border-radius:99px;background:var(--stale);color:#1a0d04}
.demo-bar p{margin:0;flex:1 1 180px;line-height:1.35}.demo-bar button,.demo-bar a{font:inherit;font-weight:600;color:var(--ink);background:var(--card-3);border:1px solid var(--line-2);border-radius:9px;padding:5px 10px;cursor:pointer;text-decoration:none}
.demo-bar button:hover,.demo-bar a:hover{border-color:var(--fresh)}.demo-bar b{cursor:pointer}
.demo-bar.min{padding:5px;gap:0;border-radius:99px;left:auto}.demo-bar.min>:not(b){display:none}@media(max-width:720px){.demo-bar{bottom:74px;right:8px;left:8px;max-width:none}}`;
  document.head.appendChild(css);
  const el = document.createElement("div"); el.className = "demo-bar"; el.setAttribute("role", "note");
  el.innerHTML = '<b></b><p></p><button type="button" data-a="press"></button><button type="button" data-a="reset"></button><a href="https://github.com/EliseyRotar/vortice-hrw" target="_blank" rel="noopener"></a>';
  document.body.appendChild(el);
  const fill = () => {
    const l = TXT[localStorage.getItem("vx-lang")] || TXT[document.documentElement.lang] || TXT.it;
    el.querySelector("b").textContent = l.tag; el.querySelector("p").textContent = l.note;
    el.querySelector('[data-a="press"]').textContent = l.press; el.querySelector('[data-a="reset"]').textContent = l.reset;
    el.querySelector("a").textContent = l.repo;
  };
  fill();
  new MutationObserver(fill).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
  const collapse = () => el.classList.add("min");
  const auto = setTimeout(collapse, 7000);
  el.querySelector("b").title = "Demo";
  el.addEventListener("click", (e) => {
    if (e.target.closest("b")) { clearTimeout(auto); el.classList.toggle("min"); return; }
    const a = e.target.closest("button")?.dataset.a;
    if (a === "press") panelPress();
    if (a === "reset") { localStorage.removeItem(KEY); location.reload(); }
  });
}
if (document.body) bar(); else document.addEventListener("DOMContentLoaded", bar);
})();
