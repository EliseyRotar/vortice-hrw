/* Vortice HRW dashboard v3 */
"use strict";
(function () {
const $ = (id) => document.getElementById(id);
const FLOW = { 1: 6, 2: 10, 3: 15, 4: 21, 5: 38 };
const SPEED_NAMES = { 1: "Night", 2: "Quiet", 3: "Performance", 4: "High performance", 5: "Boost" };
const DEFAULT_SCENES = { night: "Notte", day: "Giorno", fresh: "Aria fresca", purge: "Ricambio rapido" };
const TYPE_NAMES = { 3: "TIME_DELAY", 4: "TIME_SYNC", 5: "NODE_SYNC_REQ", 6: "NODE_SYNC_REP", 8: "BROADCAST", 9: "SINGLE" };
const REDUCED = matchMedia("(prefers-reduced-motion: reduce)").matches;

let lang = localStorage.getItem("vx-lang") || "it";
if (!I18N[lang]) lang = "it";
let S = null;              // ultimo stato dal server
let REF = null;            // dati del manuale (sequenze)
let serverUp = null;       // null = primo collegamento in corso
let histHours = +(localStorage.getItem("vx-hist") || 24);
let conFilter = "all", conPaused = false;
let lastChangeAt = 0;      // per il pannello gemello

// ---------------------------------------------------------------- i18n
function t(key, ...args) {
  let s = (I18N[lang] && I18N[lang][key]);
  if (s === undefined) s = I18N.it[key];
  if (s === undefined) return key;
  if (typeof s !== "string") return s;
  return s.replace(/\{(\d)\}/g, (_, i) => (args[i] !== undefined ? args[i] : ""));
}
const locale = () => t("_locale");
function applyI18n() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  document.querySelectorAll("[data-i18n-ph]").forEach((el) => { el.placeholder = t(el.dataset.i18nPh); });
  document.querySelectorAll("[data-i18n-aria]").forEach((el) => { el.setAttribute("aria-label", t(el.dataset.i18nAria)); });
  document.querySelectorAll("[data-i18n-alt]").forEach((el) => { el.alt = t(el.dataset.i18nAlt); });
  document.querySelectorAll("#langSeg button").forEach((b) => {
    b.classList.toggle("on", b.dataset.lang === lang); b.setAttribute("aria-checked", b.dataset.lang === lang);
  });
  buildStatic();
  if (S) render(S);
  drawChart();
}
const modeName = (m) => (m === null || m === undefined ? "–" : t("mode" + m));
function sceneName(sc) {
  if (DEFAULT_SCENES[sc.id] === sc.name) return t("scene_" + sc.id);
  return sc.name;
}

// ---------------------------------------------------------------- formatting
function fmtClock(ts, withDay) {
  const o = { hour: "2-digit", minute: "2-digit" };
  if (withDay) { o.weekday = "short"; }
  return new Date(ts * 1000).toLocaleString(locale(), o);
}
function fmtRel(ts) {
  if (!ts) return "";
  const now = (S && S.server_time) || Date.now() / 1000;
  const d = Math.round(ts - now);
  const rtf = new Intl.RelativeTimeFormat(locale(), { numeric: "auto" });
  const a = Math.abs(d);
  if (a < 45) return rtf.format(d, "second");
  if (a < 2700) return rtf.format(Math.round(d / 60), "minute");
  if (a < 86400) return rtf.format(Math.round(d / 3600), "hour");
  return rtf.format(Math.round(d / 86400), "day");
}
function fmtDur(sec) {
  sec = Math.max(0, Math.round(sec));
  const d = Math.floor(sec / 86400), h = Math.floor(sec % 86400 / 3600), m = Math.floor(sec % 3600 / 60), s = sec % 60;
  if (d) return `${d} ${t("u_d")} ${h} ${t("u_h")}`;
  if (h) return `${h} ${t("u_h")} ${m} ${t("u_min")}`;
  if (m) return `${m} ${t("u_min")} ${String(s).padStart(2, "0")} ${t("u_s")}`;
  return `${s} ${t("u_s")}`;
}
const fmtNum = (n, dec = 1) => Number(n).toLocaleString(locale(), { maximumFractionDigits: dec, minimumFractionDigits: 0 });
function esc(s) { return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }

// ---------------------------------------------------------------- websocket
let ws = null, seq = 0;
const pending = new Map();
function connect() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  ws = new WebSocket(`${proto}://${location.host}/ws`);
  ws.onopen = () => { serverUp = true; };
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.type === "state") { render(m.state); }
    else if (m.type === "ack") {
      const p = pending.get(m.id); if (!p) return;
      pending.delete(m.id); clearTimeout(p.timer);
      m.ok ? p.res(m) : p.rej(m);
    }
  };
  ws.onclose = () => {
    serverUp = false;
    for (const p of pending.values()) { clearTimeout(p.timer); p.rej({ code: "server" }); }
    pending.clear();
    render(S);
    setTimeout(connect, 2000);
  };
}
function send(type, payload) {
  return new Promise((res, rej) => {
    if (!ws || ws.readyState !== 1) return rej({ code: "server" });
    const id = ++seq;
    const timer = setTimeout(() => { pending.delete(id); rej({ code: "timeout" }); }, 6000);
    pending.set(id, { res, rej, timer });
    ws.send(JSON.stringify(Object.assign({ type, id }, payload || {})));
  });
}
function errText(e) {
  const k = "e_" + (e && e.code || "error");
  const s = t(k);
  return s === k ? t("e_error", (e && e.error) || "?") : s;
}
async function act(type, payload, okMsg) {
  try { await send(type, payload); if (okMsg) toast(okMsg); return true; }
  catch (e) { toast(errText(e), true); return false; }
}

// ---------------------------------------------------------------- toasts / dialogs
function toast(text, err) {
  const el = document.createElement("div");
  el.className = "toast" + (err ? " err" : "");
  el.textContent = text;
  $("toasts").appendChild(el);
  setTimeout(() => el.remove(), err ? 6000 : 3200);
}
function confirmBox(text) {
  return new Promise((res) => {
    const d = $("confirmDlg");
    $("confirmText").textContent = text;
    d.returnValue = "";
    d.onclose = () => res(d.returnValue === "yes");
    d.showModal();
  });
}

// ---------------------------------------------------------------- static parts
function buildStatic() {
  // speed buttons
  $("speedBar").innerHTML = [1, 2, 3, 4, 5].map((s) => `
    <button class="spd" type="button" role="radio" data-s="${s}" aria-label="${t("speed")} ${s}, ${SPEED_NAMES[s]}">
      <span class="n">${s}</span><span class="nm">${SPEED_NAMES[s]}</span><span class="fl">${FLOW[s]} m³/h</span>
      <span class="bars">${[1, 2, 3, 4, 5].map((i) => `<i style="height:${4 + i * 2.8}px" class="${i <= s ? "f" : ""}"></i>`).join("")}</span>
    </button>`).join("");
  // modes
  const icons = {
    0: '<rect class="w" x="20" y="2" width="6" height="26" rx="1"/><path class="a in" d="M44 9H6m6-5-6 5 6 5"/><path class="a out" d="M2 21h38m-6-5 6 5-6 5"/>',
    1: '<rect class="w" x="20" y="2" width="6" height="26" rx="1"/><path class="a in" d="M44 15H6m7-6-7 6 7 6"/>',
    2: '<rect class="w" x="20" y="2" width="6" height="26" rx="1"/><path class="a out" d="M2 15h38m-7-6 7 6-7 6"/>',
    3: '<rect class="w" x="20" y="2" width="6" height="26" rx="1"/><path class="a in" d="M44 9H30" stroke-dasharray="3 4"/><path class="a out" d="M2 21h14" stroke-dasharray="3 4"/><path class="a in" d="M14 9H6m4-4-4 4 4 4"/><path class="a out" d="M32 21h8m-4-4 4 4-4 4"/>',
  };
  $("modes").innerHTML = [0, 1, 2, 3].map((m) => `
    <button class="mode" type="button" role="radio" data-m="${m}">
      <svg viewBox="0 0 46 30" aria-hidden="true">${icons[m]}</svg>
      <span><b>${t("mode" + m)}</b><span>${t("mode" + m + "_d")}</span></span>
    </button>`).join("");
  // selects
  const spOpts = (withNone) => (withNone ? `<option value="">${t("no_change")}</option>` : "") +
    [1, 2, 3, 4, 5].map((s) => `<option value="${s}">${s} · ${SPEED_NAMES[s]}</option>`).join("");
  const mdOpts = (withNone) => (withNone ? `<option value="">${t("no_change")}</option>` : "") +
    [0, 1, 2, 3].map((m) => `<option value="${m}">${t("mode" + m)}</option>`).join("");
  keepValue("sceneSpeed", () => spOpts(false), "3");
  keepValue("sceneMode", () => mdOpts(false), "0");
  keepValue("schedSpeed", () => spOpts(true), "");
  keepValue("schedMode", () => mdOpts(true), "");
  const checked = [...document.querySelectorAll("#schedDays input:checked")].map((i) => +i.value);
  $("schedDays").innerHTML = t("days_short").map((d, i) =>
    `<label title="${t("days_long")[i]}"><input type="checkbox" value="${i}" ${checked.length ? (checked.includes(i) ? "checked" : "") : (i < 5 ? "checked" : "")}><span>${d}</span></label>`).join("");
  // manual
  $("localOnly").innerHTML = t("lo").map(([n, h, d]) => `<li><b>${esc(n)}</b><span class="how">${esc(h)}</span><span>${esc(d)}</span></li>`).join("");
  $("params").innerHTML = t("pr").map(([n, o, d, x]) => `<li><b>${esc(n)}</b><span class="how">${esc(o)}${d ? " · " + esc(t("def", d)) : ""}</span>${x ? `<span>${esc(x)}</span>` : ""}</li>`).join("");
  if (REF) {
    const names = t("sq");
    $("seqs").innerHTML = REF.sequences.map((q, i) => `<li><span>${esc(names[i] || q.name)}</span><span class="keys">${q.keys.split(" ").map((k) => `<kbd>${k}</kbd>`).join("")}<span class="arrow">→</span><kbd class="final">${q.final}</kbd></span></li>`).join("");
  }
  buildGauge();
}
function keepValue(id, html, def) {
  const el = $(id); const v = el.value; el.innerHTML = html();
  el.value = v !== "" && [...el.options].some((o) => o.value === v) ? v : def;
}

// ---------------------------------------------------------------- gauge
const G = { cx: 110, cy: 112, r: 84, start: 150, sweep: 240, gap: 4 };
function arcPath(a0, a1) {
  const p = (a) => { const r = (a * Math.PI) / 180; return [G.cx + G.r * Math.cos(r), G.cy + G.r * Math.sin(r)]; };
  const [x0, y0] = p(a0), [x1, y1] = p(a1);
  return `M${x0.toFixed(2)} ${y0.toFixed(2)} A${G.r} ${G.r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1.toFixed(2)} ${y1.toFixed(2)}`;
}
function buildGauge() {
  const seg = G.sweep / 5;
  let h = "";
  for (let i = 0; i < 5; i++) {
    const a0 = G.start + i * seg + G.gap / 2, a1 = G.start + (i + 1) * seg - G.gap / 2;
    h += `<path class="seg-bg" d="${arcPath(a0, a1)}"/><path class="seg-on" data-i="${i + 1}" d="${arcPath(a0, a1)}" style="stroke-dasharray:none"/>`;
    const mid = ((a0 + a1) / 2) * Math.PI / 180;
    h += `<text class="tick" x="${(G.cx + (G.r + 16) * Math.cos(mid)).toFixed(1)}" y="${(G.cy + (G.r + 16) * Math.sin(mid) + 3).toFixed(1)}">${i + 1}</text>`;
  }
  $("gauge").innerHTML = h;
}

// ---------------------------------------------------------------- render
const cache = {};
let lastEventsKey = "", lastFramesKey = "", lastSpeed = null, lastMode = null, numAnim = null;
function render(st) {
  if (st) S = st;
  const s = S;
  const up = serverUp && s;
  const online = up && s.connected;

  // status pill
  const stEl = $("status");
  stEl.className = "status " + (serverUp === null ? "wait" : !serverUp ? "bad" : online ? "ok" : s ? "bad" : "wait");
  $("statusText").textContent = serverUp === null ? t("st_connecting") : !serverUp ? t("st_server") : !s ? t("st_connecting") : online ? t("st_ok") : t("st_offline");
  $("statusSub").textContent = online && s.last_seen ? t("st_seen", fmtRel(s.last_seen)) : "";

  const ban = $("banner");
  if (serverUp === false) { ban.hidden = false; ban.className = "banner bad"; ban.textContent = t("banner_server"); }
  else if (s && !s.connected) { ban.hidden = false; ban.className = "banner"; ban.textContent = t("banner_offline", s.host); }
  else ban.hidden = true;
  if (!s) return;

  // speed
  const sp = s.speed, src = !online && sp != null ? "offline" : s.speed_source;
  if (sp !== lastSpeed) { tweenNum(sp); if (lastSpeed !== null && sp !== null) lastChangeAt = Date.now(); lastSpeed = sp; }
  $("speedName").textContent = sp ? SPEED_NAMES[sp] : t("speed_unknown");
  $("speedFlow").textContent = sp ? `≈ ${FLOW[sp]} m³/h` : "\u00a0";
  document.querySelectorAll("#gauge .seg-on").forEach((p) => p.classList.toggle("lit", sp != null && +p.dataset.i <= sp));
  $("gauge").classList.toggle("assumed", src !== "confirmed");
  $("speedSrc").className = "src " + src;
  $("speedSrc").querySelector("span").textContent = t("pill_" + src);
  const when = src === "confirmed" ? s.dev_speed_at : src === "stored" ? (s.stored.speed || [])[1] : null;
  $("speedNote").textContent = src === "confirmed" ? t("src_confirmed", fmtRel(when))
    : src === "assumed" ? t("src_assumed", fmtRel(lastCmdTs("speed")))
    : src === "stored" ? t("src_stored", fmtRel(when))
    : src === "offline" ? t("src_offline") : t("src_unknown");
  document.querySelectorAll(".spd").forEach((b) => {
    const on = +b.dataset.s === sp; b.classList.toggle("on", on); b.setAttribute("aria-checked", on); b.disabled = !online;
  });

  // mode
  const md = s.mode;
  if (md !== lastMode) { if (lastMode !== null && md !== null) lastChangeAt = Date.now(); lastMode = md; }
  document.querySelectorAll(".mode").forEach((b) => {
    const on = +b.dataset.m === md; b.classList.toggle("on", on); b.setAttribute("aria-checked", on); b.disabled = !online;
  });
  $("modeNote").textContent = md == null ? t("mode_note_unknown") : t("mode_note", modeName(md), t("pill_" + (!online ? "offline" : s.mode_source)));
  Flow.set(sp, md, online);

  renderTwin();
  renderKpis(s, online);
  renderAuto(s.auto, online);
  renderLog(s.events);
  renderNetwork(s);
  renderConsole(s.frames);
  renderCamera(s.camera);
  scheduleHistory();
}
function lastCmdTs(what) {
  const k = what === "speed" ? "ev_cmd_speed" : "ev_cmd_mode";
  for (let i = S.events.length - 1; i >= 0; i--) if (S.events[i].key === k) return S.events[i].ts;
  return S.server_time;
}
function tweenNum(to) {
  const el = $("speedNum");
  cancelAnimationFrame(numAnim);
  if (to == null) { el.textContent = "–"; return; }
  const from = parseFloat(el.textContent) || 0;
  if (REDUCED || !from) { el.textContent = to; return; }
  const t0 = performance.now();
  const step = (now) => {
    const k = Math.min(1, (now - t0) / 450);
    el.textContent = Math.round(from + (to - from) * (1 - Math.pow(1 - k, 3)));
    if (k < 1) numAnim = requestAnimationFrame(step);
  };
  numAnim = requestAnimationFrame(step);
}

function renderTwin() {
  const s = S, sp = s.speed, md = s.mode;
  $("twinSpeeds").querySelectorAll("i").forEach((i, k) => i.classList.toggle("lit", sp != null && k < sp));
  // colonna sinistra dal basso: [basso, centro, alto]; M0 basso, M1 centro, M2 alto, M3 alto+centro (sessione 20)
  const map = { 0: [1, 0, 0], 1: [0, 1, 0], 2: [0, 0, 1], 3: [0, 1, 1] };
  const pat = map[md] || [0, 0, 0];
  $("twinModes").querySelectorAll("i").forEach((i, k) => i.classList.toggle("lit", !!pat[k]));
  const awake = lastChangeAt && Date.now() - lastChangeAt < 60000;
  $("twin").classList.toggle("asleep", !awake);
  $("twinTag").textContent = awake ? t("twin_on") : t("twin_off");
}

function renderKpis(s, online) {
  const a = s.auto;
  if (a) {
    $("kAir").textContent = `${fmtNum(a.stats.m3_today)} m³`;
    $("kFilter").textContent = `${fmtNum(a.filter.pct, 0)} %`;
    $("kFilterSub").textContent = t("kpi_filter_sub", fmtNum(a.filter.days_used, 0), a.filter.interval_days);
    $("kCmds").textContent = a.stats.commands_today;
    $("kCmdsSub").textContent = t("kpi_cmds_sub", a.stats.local_changes_today);
  }
  $("kLink").textContent = online && s.connected_since ? fmtDur(s.server_time - s.connected_since) : "–";
  $("kLinkSub").textContent = online ? t("kpi_link_sub", s.msg_count, s.reconnects) : t("kpi_offline");
}

function evText(e) {
  if (!e.key) return e.text;
  const a = (e.args || []).slice();
  if (e.key === "ev_cmd_speed" || e.key === "ev_cmd_mode") a[1] = t("src_" + (a[1] || "user"));
  if (e.key === "ev_cmd_mode" || e.key === "ev_dev_mode") a[0] = modeName(a[0]);
  return t(e.key, ...a);
}
function renderLog(events) {
  const key = (events.length ? events[events.length - 1].ts : 0) + lang;
  if (key === lastEventsKey) return;
  const fresh = lastEventsKey !== "";
  lastEventsKey = key;
  const list = events.slice(-30).reverse();
  $("log").innerHTML = list.length ? list.map((e, i) => `<li class="${fresh && i === 0 ? "fresh" : ""}"><time>${fmtClock(e.ts)}</time><i class="k ${e.kind}"></i><span>${esc(evText(e))}</span></li>`).join("")
    : `<li class="empty">${t("log_empty")}</li>`;
}

// ---------------------------------------------------------------- automations
function renderAuto(a, online) {
  if (!a) return;
  // boost
  const b = a.boost;
  $("boostIdle").hidden = !!b; $("boostActive").hidden = !b;
  document.querySelectorAll("#boostBtns .btn").forEach((x) => { x.disabled = !online; });
  if (b) {
    const total = b.until - b.started;
    const left = Math.max(0, b.until - S.server_time);
    $("boostLeft").textContent = fmtDur(left);
    $("boostText").textContent = b.restore ? t("boost_text", b.speed, b.restore) : t("boost_text_unknown", b.speed);
    $("boostRing").style.strokeDashoffset = 326.7 * (1 - left / total);
  }
  // filter
  const f = a.filter;
  $("filterPct").textContent = `${fmtNum(f.pct, 0)} %`;
  $("filterText").textContent = t("filter_text", fmtNum(f.days_used, 0), f.interval_days) + (f.pct >= 90 ? `, ${t("filter_due")}` : "");
  $("filterRing").style.strokeDashoffset = 326.7 * (1 - f.pct / 100);
  document.querySelector(".filter").className = "filter" + (f.pct >= 100 ? " over" : f.pct >= 90 ? " due" : "");
  if (document.activeElement !== $("filterInterval")) $("filterInterval").value = f.interval_days;
  // scenes (ridisegnate solo se cambiano, così click e focus non si perdono)
  const cur = (S.speed != null && S.mode != null) ? `${S.speed}-${S.mode}` : "";
  const sk = JSON.stringify([a.scenes, cur, online, lang]);
  if (sk !== cache.scenes) { cache.scenes = sk;
  $("scenes").innerHTML = a.scenes.length ? a.scenes.map((sc) => `
    <div class="scene ${cur === `${sc.speed}-${sc.mode}` ? "on" : ""}" role="button" tabindex="0" data-id="${esc(sc.id)}" ${online ? "" : 'aria-disabled="true"'}>
      <span class="sp">${sc.speed}</span><span><b>${esc(sceneName(sc))}</b><small>${modeName(sc.mode)}</small></span>
      <button class="x" type="button" data-del="${esc(sc.id)}" aria-label="${t("del")} ${esc(sceneName(sc))}">✕</button>
    </div>`).join("") : `<p class="note">${t("scenes_empty")}</p>`;
  }
  // schedules
  const ds = t("days_short");
  const kk = JSON.stringify([a.schedules, online, lang]);
  if (kk !== cache.sched) { cache.sched = kk;
  $("sched").innerHTML = a.schedules.length ? a.schedules.map((r) => `
    <li class="${r.enabled ? "" : "off"}">
      <label class="switch" title="${t("enabled")}"><input type="checkbox" data-tog="${esc(r.id)}" ${r.enabled ? "checked" : ""} aria-label="${t("enabled")} ${r.time}"><span></span></label>
      <span class="t">${r.time}</span>
      <span><span class="d">${ds.map((d, i) => `<i class="${r.days.includes(i) ? "y" : ""}">${d}</i>`).join("")}</span>
        <span class="what">${r.label ? `<b>${esc(r.label)}</b> · ` : ""}${r.speed != null ? `${t("speed")} <b>${r.speed}</b>` : ""}${r.speed != null && r.mode != null ? " · " : ""}${r.mode != null ? `<b>${modeName(r.mode)}</b>` : ""}</span></span>
      <span class="acts"><button class="btn ghost small" type="button" data-run="${esc(r.id)}" ${online ? "" : "disabled"}>${t("run_now")}</button><button class="btn danger small" type="button" data-sdel="${esc(r.id)}" data-time="${r.time}">${t("del")}</button></span>
    </li>`).join("") : `<li class="empty">${t("sched_empty")}</li>`;
  }
  const nr = a.next_run;
  $("nextRun").textContent = nr ? t("next_run", fmtClock(nr.ts, true)) : t("next_none");
}

// ---------------------------------------------------------------- network
function renderNetwork(s) {
  const kv = [
    [t("kv_device"), s.device_node_id || "–", true],
    [t("kv_me"), s.node_id, true],
    [t("kv_since"), s.connected && s.connected_since ? fmtDur(s.server_time - s.connected_since) : "–"],
    [t("kv_seen"), s.last_seen ? fmtRel(s.last_seen) : "–"],
    [t("kv_msgs"), s.msg_count],
    [t("kv_reconn"), s.reconnects],
    [t("kv_err"), s.last_error || t("none")],
    [t("kv_proto"), `painlessMesh 1.4.2 · TCP ${s.host}`, true],
  ];
  $("kv").innerHTML = kv.map(([k, v, m]) => `<dt>${k}</dt><dd class="${m ? "mono" : ""}">${esc(v)}</dd>`).join("");
  document.querySelectorAll('input[name="payload"]').forEach((r) => { r.checked = r.value === s.payload; });
  drawTopo(s);
}
let lastTopoKey = "", lastPing = 0;
function drawTopo(s) {
  const me = s.node_id, dev = s.device_node_id;
  const others = (s.topology || []).filter((n) => n !== me && n !== dev);
  const key = [me, dev, others.join(","), s.connected].join("|");
  if (key !== lastTopoKey) {
    lastTopoKey = key;
    const cx = 200, cy = 130;
    const nodes = [{ id: me, cls: "me", x: 70, y: 130, lbl: t("topo_me") }];
    others.forEach((n, i) => {
      const a = (-50 + (100 / Math.max(1, others.length - 1)) * i) * Math.PI / 180;
      nodes.push({ id: n, cls: "oth", x: cx + 140 * Math.cos(a), y: cy + 100 * Math.sin(a) * (others.length > 1 ? 1 : 0), lbl: "" });
    });
    let h = "";
    if (dev) nodes.forEach((n) => { h += `<line class="edge ${n.cls === "me" && s.connected ? "live" : ""}" x1="${cx}" y1="${cy}" x2="${n.x}" y2="${n.y}"/>`; });
    if (dev) h += `<g class="node dev"><circle class="ping" id="ping" cx="${cx}" cy="${cy}" r="26"/><circle cx="${cx}" cy="${cy}" r="26"/><text class="lbl" x="${cx}" y="${cy + 4}">HRW</text><text x="${cx}" y="${cy + 44}">${dev}</text></g>`;
    nodes.forEach((n) => { h += `<g class="node ${n.cls}"><circle cx="${n.x}" cy="${n.y}" r="${n.cls === "me" ? 20 : 14}"/>${n.lbl ? `<text class="lbl" x="${n.x}" y="${n.y + 38}">${esc(n.lbl)}</text>` : ""}<text x="${n.x}" y="${n.y + (n.cls === "me" ? 52 : 30)}">${n.id}</text></g>`; });
    $("topo").innerHTML = h;
  }
  if (s.last_seen && s.last_seen !== lastPing) {
    lastPing = s.last_seen;
    const p = $("ping"); if (p && !REDUCED) { p.classList.remove("go"); void p.getBoundingClientRect(); p.classList.add("go"); }
  }
}
function renderConsole(frames) {
  if (conPaused || !frames) return;
  const key = (frames.length ? frames[frames.length - 1].ts : 0) + conFilter;
  if (key === lastFramesKey) return;
  lastFramesKey = key;
  const list = frames.filter((f) => conFilter === "all" || f.type === 8 || f.type === 9).slice(-80).reverse();
  $("console").innerHTML = list.length ? list.map((f) => {
    const app = f.type === 8 || f.type === 9;
    return `<div class="fr ${app ? "app" : ""}"><span>${new Date(f.ts * 1000).toLocaleTimeString(locale())}</span><span class="${f.dir}">${f.dir === "in" ? "◀" : "▶"}</span><span class="ty">${TYPE_NAMES[f.type] || f.type}</span><span title="${esc(f.raw)}">${esc(f.raw)}</span></div>`;
  }).join("") : `<div class="fr"><span></span><span></span><span></span><span>${t("con_empty")}</span></div>`;
}

// ---------------------------------------------------------------- camera
let camOn = null;
function renderCamera(enabled) {
  if (enabled === camOn) return;
  camOn = enabled;
  const img = $("camImg");
  $("camTag").textContent = enabled ? t("st_connecting") : t("cam_none");
  $("camTag").className = "tag na";
  $("camOff").hidden = !!enabled; img.hidden = !enabled;
  $("camFull").disabled = $("camShot").disabled = !enabled;
  if (enabled) img.src = "/camera.mjpg?t=" + Date.now(); else img.removeAttribute("src");
}

// ---------------------------------------------------------------- history chart
let hist = [], histTimer = null, histFetchedAt = 0, histKey = "";
function scheduleHistory() {
  if (!S || !S.auto) return;
  const key = S.events.length ? S.events[S.events.length - 1].ts : 0;
  if (key === histKey && Date.now() - histFetchedAt < 60000) return;
  histKey = key;
  clearTimeout(histTimer);
  histTimer = setTimeout(loadHistory, 400);
}
async function loadHistory() {
  try {
    const r = await fetch(`/api/history?hours=${histHours}`);
    hist = (await r.json()).events; histFetchedAt = Date.now();
    drawChart(); renderHistList();
  } catch (e) { /* server giù: riprova al prossimo stato */ }
}
function cssVar(n) { return getComputedStyle(document.documentElement).getPropertyValue(n).trim(); }
const MODE_COLORS = () => [cssVar("--ok"), cssVar("--fresh"), cssVar("--stale"), cssVar("--warn")];
let chartGeo = null;
function drawChart() {
  const cv = $("chart"); if (!cv) return;
  const W = cv.clientWidth, H = cv.clientHeight, dpr = devicePixelRatio || 1;
  if (!W) return;
  cv.width = W * dpr; cv.height = H * dpr;
  const c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, H);
  const now = (S && S.server_time) || Date.now() / 1000, t0 = now - histHours * 3600;
  const L = 34, R = 10, T = 10, B = 44, bandH = 10;
  const x = (ts) => L + (ts - t0) / (now - t0) * (W - L - R);
  const y = (sp) => T + (5 - sp) / 4 * (H - T - B - bandH - 8);
  c.font = `11px ${cssVar("--f-mono") || "monospace"}`;
  c.fillStyle = cssVar("--ink-3"); c.strokeStyle = cssVar("--line");
  c.lineWidth = 1;
  for (let s = 1; s <= 5; s++) { c.beginPath(); c.moveTo(L, y(s) + .5); c.lineTo(W - R, y(s) + .5); c.stroke(); c.fillText(s, 12, y(s) + 4); }
  // x ticks
  const step = histHours <= 6 ? 3600 : histHours <= 24 ? 4 * 3600 : 86400;
  const first = Math.ceil(t0 / step) * step;
  c.textAlign = "center";
  for (let ts = first; ts <= now; ts += step) {
    const lbl = histHours > 24 ? new Date(ts * 1000).toLocaleDateString(locale(), { weekday: "short", day: "numeric" }) : fmtClock(ts);
    c.fillText(lbl, x(ts), H - 6);
  }
  c.textAlign = "left";
  // series
  const seg = (what) => {
    let cur = null; const out = [];
    for (const e of hist) if (e.what === what && e.ts <= t0) cur = e.value;
    let from = t0;
    for (const e of hist) { if (e.what !== what || e.ts <= t0) continue; if (cur != null) out.push([from, e.ts, cur]); from = e.ts; cur = e.value; }
    if (cur != null) out.push([from, now, cur]);
    return out;
  };
  const sp = seg("speed"), md = seg("mode");
  $("histEmpty").hidden = sp.length > 0 || md.length > 0;
  // mode band
  const mc = MODE_COLORS(), bandY = H - B + 8;
  md.forEach(([a, b, m]) => { c.fillStyle = mc[m] || cssVar("--ink-3"); c.globalAlpha = .75; c.fillRect(x(a), bandY, Math.max(1, x(b) - x(a)), bandH); });
  c.globalAlpha = 1;
  // speed area + line
  if (sp.length) {
    const fresh = cssVar("--fresh");
    const grad = c.createLinearGradient(0, T, 0, H - B);
    grad.addColorStop(0, fresh + "55"); grad.addColorStop(1, fresh + "00");
    c.beginPath(); c.moveTo(x(sp[0][0]), y(1) + 10);
    sp.forEach(([a, b, v]) => { c.lineTo(x(a), y(v)); c.lineTo(x(b), y(v)); });
    c.lineTo(x(sp[sp.length - 1][1]), y(1) + 10); c.closePath(); c.fillStyle = grad; c.fill();
    c.beginPath();
    sp.forEach(([a, b, v], i) => { if (i === 0) c.moveTo(x(a), y(v)); else c.lineTo(x(a), y(v)); c.lineTo(x(b), y(v)); });
    c.strokeStyle = fresh; c.lineWidth = 2.2; c.lineJoin = "round"; c.stroke();
  }
  // panel changes as dots
  c.fillStyle = cssVar("--ok");
  hist.forEach((e) => { if (e.src === "device" && e.what === "speed" && e.ts > t0) { c.beginPath(); c.arc(x(e.ts), y(e.value), 3.5, 0, 7); c.fill(); } });
  chartGeo = { x, y, t0, now, L, R, W, sp, md };
  // legend
  $("legend").innerHTML = `<span><i class="lg" style="background:${cssVar("--fresh")}"></i>${t("speed")}</span>` +
    [0, 1, 2, 3].map((m) => `<span><i class="lg" style="background:${mc[m]}"></i>${modeName(m)}</span>`).join("") +
    `<span><i class="lg" style="background:${cssVar("--ok")};border-radius:50%"></i>${t("src_device")}</span>`;
}
function renderHistList() {
  const list = hist.slice(-60).reverse();
  $("histList").innerHTML = list.length ? list.map((e) => `<li><time>${fmtClock(e.ts, histHours > 24)}</time><i class="k ${e.src === "device" ? "state" : e.src === "user" ? "cmd" : "auto"}"></i><span>${e.what === "speed" ? `${t("speed")} ${e.value}` : modeName(e.value)} <span class="dim">· ${t("src_" + e.src)}</span></span></li>`).join("")
    : `<li class="empty">${t("hist_empty")}</li>`;
}
function chartHover(ev) {
  const g = chartGeo, tip = $("chartTip");
  if (!g || !g.sp.length) { tip.hidden = true; return; }
  const r = $("chart").getBoundingClientRect(), px = ev.clientX - r.left;
  if (px < g.L || px > g.W - g.R) { tip.hidden = true; return; }
  const ts = g.t0 + (px - g.L) / (g.W - g.L - g.R) * (g.now - g.t0);
  const s = g.sp.find(([a, b]) => ts >= a && ts <= b), m = g.md.find(([a, b]) => ts >= a && ts <= b);
  if (!s && !m) { tip.hidden = true; return; }
  tip.hidden = false;
  tip.textContent = t("hist_tip", fmtClock(ts, histHours > 24), s ? s[2] : "–") + (m ? ` · ${modeName(m[2])}` : "");
  tip.style.left = Math.min(px + 12, r.width - tip.offsetWidth - 4) + "px";
  tip.style.top = (s ? g.y(s[2]) - 34 : 10) + "px";
}

// ---------------------------------------------------------------- airflow canvas
const Flow = (function () {
  const cv = $("flow"), ctx = cv.getContext("2d");
  let W = 0, H = 0, dpr = 1, speed = null, mode = null, online = false;
  let fanA = 0, phase = 0, dirNow = 1, parts = [], last = 0, running = false;
  const CYCLE = 9; // s, accelerato
  function resize() {
    dpr = devicePixelRatio || 1; W = cv.clientWidth; H = cv.clientHeight;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    seed(); if (!running) draw(0);
  }
  function seed() {
    const n = speed ? 36 + speed * 22 : 0;
    parts = Array.from({ length: n }, () => ({ p: Math.random(), o: Math.random() * 2 - 1, v: .75 + Math.random() * .5, lane: Math.random() < .5 ? 0 : 1 }));
  }
  function set(sp, md, on) {
    const changed = sp !== speed || md !== mode || on !== online;
    const reseed = sp !== speed;
    speed = sp; mode = md; online = on;
    if (reseed) seed();
    if (changed) caption();
    if (REDUCED) draw(0); else if (!running) { running = true; last = performance.now(); requestAnimationFrame(loop); }
  }
  function caption() {
    if (!online) { $("flowTitle").textContent = t("flow_offline"); $("flowText").textContent = ""; return; }
    if (speed == null || mode == null) { $("flowTitle").textContent = t("flow_wait"); $("flowText").textContent = t("flow_wait_t"); return; }
    $("flowTitle").textContent = `${modeName(mode)} · ${speed}`;
    $("flowText").textContent = mode === 0 ? `${dirNow < 0 ? t("flow_in") : t("flow_out")}. ${t("flow_m0_t")}` : mode === 3 ? t("flow_m3_t") : t("mode" + mode + "_d");
  }
  function loop(now) {
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    step(dt); draw(dt);
    if (document.hidden) { running = false; return; }
    requestAnimationFrame(loop);
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden && !running && !REDUCED) { running = true; last = performance.now(); requestAnimationFrame(loop); } });
  // dir: +1 = stanza -> esterno (uscita), -1 = esterno -> stanza (entrata)
  function baseDir() { return mode === 1 ? -1 : mode === 2 ? 1 : 0; }
  function step(dt) {
    let k = 1;
    if (mode === 0) {
      phase += dt;
      const ph = phase % (CYCLE * 2), d = ph < CYCLE ? -1 : 1;
      if (d !== dirNow) { dirNow = d; caption(); }
      const into = ph % CYCLE; k = Math.min(1, into / 1.2, (CYCLE - into) / 1.2); // rallenta all'inversione
    }
    const v = online && speed ? [0, .05, .075, .1, .14, .22][speed] : 0;
    fanA += dt * v * 60 * (mode === 0 ? dirNow : baseDir() || 1) * k;
    parts.forEach((q) => {
      let d = mode === 0 ? dirNow : mode === 3 ? (q.lane ? 1 : -1) : baseDir();
      q.p += d * v * q.v * k * dt * (mode === 3 ? .6 : 1);
      if (q.p > 1) { q.p -= 1; q.o = Math.random() * 2 - 1; }
      if (q.p < 0) { q.p += 1; q.o = Math.random() * 2 - 1; }
    });
  }
  function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect ? ctx.roundRect(x, y, w, h, r) : ctx.rect(x, y, w, h); }
  function draw() {
    if (!W) return;
    const c = ctx, ink3 = cssVar("--ink-3"), line = cssVar("--line-2"), card = cssVar("--card-2");
    const fresh = cssVar("--fresh"), stale = cssVar("--stale");
    c.clearRect(0, 0, W, H);
    c.globalAlpha = online ? 1 : .45;
    const cy = H * .42, uh = Math.min(96, H * .28);
    const wallX = W * .52, wallW = Math.max(36, W * .09);
    const ux0 = W * .26, ux1 = W * .74;
    // muro tratteggiato
    c.save(); c.beginPath(); c.rect(wallX - wallW / 2, 0, wallW, H); c.clip();
    c.fillStyle = card; c.fillRect(wallX - wallW / 2, 0, wallW, H);
    c.strokeStyle = line; c.lineWidth = 1;
    for (let i = -H; i < W; i += 9) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + H, H); c.stroke(); }
    c.restore();
    // particelle
    const sp = speed || 0;
    parts.forEach((q) => {
      const x = q.p * W;
      let spread = uh * .32;
      if (x < ux0) spread = uh * .32 + (ux0 - x) / ux0 * H * .3;
      if (x > ux1) spread = uh * .32 + (x - ux1) / (W - ux1) * H * .3;
      let laneOff = 0;
      if (mode === 3) laneOff = (q.lane ? -1 : 1) * uh * .18;
      const y = cy + laneOff + q.o * spread * (mode === 3 ? .5 : 1);
      const d = mode === 0 ? dirNow : mode === 3 ? (q.lane ? 1 : -1) : baseDir();
      c.fillStyle = d < 0 ? fresh : stale;
      const edge = Math.min(q.p, 1 - q.p) * 8;
      c.globalAlpha = (online ? 1 : .45) * Math.min(1, edge) * (.55 + .45 * q.v - .2);
      const len = 3 + sp * 1.6;
      c.fillRect(d < 0 ? x : x - len, y - 1, len, 2);
    });
    c.globalAlpha = online ? 1 : .45;
    // corpo unità
    rr(ux0, cy - uh / 2, ux1 - ux0, uh, 14);
    c.fillStyle = cssVar("--card"); c.fill(); c.strokeStyle = line; c.lineWidth = 1.5; c.stroke();
    // griglia lato stanza e lato esterno
    c.fillStyle = cssVar("--card-3");
    rr(ux0 - 8, cy - uh / 2 - 10, 10, uh + 20, 4); c.fill();
    rr(ux1 - 2, cy - uh / 2 - 6, 10, uh + 12, 4); c.fill();
    // nucleo ceramico a nido d'ape
    const cw = (ux1 - ux0) * .26, cx0 = wallX - cw / 2 + (ux1 - ux0) * .06;
    const heat = mode === 0 ? (dirNow > 0 ? stale : fresh) : mode === 1 ? fresh : mode === 2 ? stale : ink3;
    c.save(); rr(cx0, cy - uh * .36, cw, uh * .72, 6); c.clip();
    c.fillStyle = heat; c.globalAlpha = (online && speed ? .16 : .05); c.fillRect(cx0, cy - uh, cw, uh * 2);
    c.globalAlpha = online ? .9 : .4; c.strokeStyle = line; c.lineWidth = 1;
    for (let gx = cx0; gx < cx0 + cw; gx += 7) { c.beginPath(); c.moveTo(gx, cy - uh); c.lineTo(gx, cy + uh); c.stroke(); }
    for (let gy = cy - uh * .36; gy < cy + uh * .36; gy += 7) { c.beginPath(); c.moveTo(cx0, gy); c.lineTo(cx0 + cw, gy); c.stroke(); }
    c.restore();
    c.globalAlpha = online ? 1 : .45;
    // ventola
    const fx = ux0 + (ux1 - ux0) * .17, fr = uh * .32;
    c.beginPath(); c.arc(fx, cy, fr + 5, 0, 7); c.strokeStyle = line; c.lineWidth = 1.5; c.stroke();
    c.save(); c.translate(fx, cy); c.rotate(fanA);
    c.fillStyle = cssVar("--ink-2");
    for (let i = 0; i < 5; i++) {
      c.rotate((Math.PI * 2) / 5);
      c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(fr * .9, -fr * .25, fr, fr * .18); c.quadraticCurveTo(fr * .5, fr * .2, 0, 0); c.fill();
    }
    c.beginPath(); c.arc(0, 0, fr * .2, 0, 7); c.fillStyle = cssVar("--card-3"); c.fill();
    c.restore();
    // frecce statiche con reduced motion
    if (REDUCED && online && speed && mode != null) {
      const arrow = (x0, x1, y, col) => {
        c.strokeStyle = col; c.fillStyle = col; c.lineWidth = 2.5;
        c.beginPath(); c.moveTo(x0, y); c.lineTo(x1, y); c.stroke();
        const s = Math.sign(x1 - x0); c.beginPath(); c.moveTo(x1, y); c.lineTo(x1 - s * 10, y - 6); c.lineTo(x1 - s * 10, y + 6); c.fill();
      };
      if (mode === 1 || mode === 0 || mode === 3) arrow(W * .96, W * .78, cy - uh * .8, fresh);
      if (mode === 2 || mode === 0 || mode === 3) arrow(W * .04, W * .22, cy + uh * .8, stale);
    }
    c.globalAlpha = 1;
  }
  new ResizeObserver(resize).observe(cv);
  return { set, redraw: () => { caption(); draw(0); } };
})();

// ---------------------------------------------------------------- palette
function paletteItems() {
  const it = [];
  [1, 2, 3, 4, 5].forEach((s) => it.push({ label: t("pal_speed", s), hint: SPEED_NAMES[s], run: () => setSpeed(s) }));
  [0, 1, 2, 3].forEach((m) => it.push({ label: t("pal_mode", t("mode" + m)), run: () => setMode(m) }));
  [10, 15, 30, 60].forEach((n) => it.push({ label: t("pal_boost", n), run: () => act("boost", { minutes: n, speed: +$("boostSpeed").value }, t("t_boost")) }));
  if (S && S.auto && S.auto.boost) it.push({ label: t("pal_boost_stop"), run: () => act("cancel_boost", {}, t("t_boost_stop")) });
  if (S && S.auto) S.auto.scenes.forEach((sc) => it.push({ label: t("pal_scene", sceneName(sc)), hint: `${sc.speed} · ${modeName(sc.mode)}`, run: () => applyScene(sc) }));
  it.push({ label: t("pal_theme"), run: toggleTheme });
  Object.keys(I18N).forEach((l) => it.push({ label: t("pal_lang", I18N[l]._name), run: () => setLang(l) }));
  ["overview", "auto", "history", "camera", "network", "manual"].forEach((sec) => it.push({ label: t("pal_go", t("nav_" + sec)), run: () => { location.hash = sec; } }));
  return it;
}
let palSel = 0, palList = [];
function openPalette() {
  const d = $("palette"); $("palInput").value = ""; filterPalette(); d.showModal(); $("palInput").focus();
}
function filterPalette() {
  const q = $("palInput").value.trim().toLowerCase();
  palList = paletteItems().filter((i) => !q || (i.label + " " + (i.hint || "")).toLowerCase().includes(q));
  palSel = 0; drawPalette();
}
function drawPalette() {
  $("palList").innerHTML = palList.length ? palList.map((i, k) => `<li role="option" data-k="${k}" class="${k === palSel ? "sel" : ""}" aria-selected="${k === palSel}"><span>${esc(i.label)}</span>${i.hint ? `<small>${esc(i.hint)}</small>` : ""}</li>`).join("")
    : `<li>${t("pal_none")}</li>`;
  const sel = $("palList").querySelector(".sel"); if (sel) sel.scrollIntoView({ block: "nearest" });
}
function runPalette(k) { const i = palList[k]; if (!i) return; $("palette").close(); i.run(); }

// ---------------------------------------------------------------- actions
async function setSpeed(s) {
  const b = document.querySelector(`.spd[data-s="${s}"]`); if (b) b.classList.add("pending");
  await act("set_speed", { value: s }, t("t_speed", s));
  if (b) b.classList.remove("pending");
}
const setMode = (m) => act("set_mode", { value: m }, t("t_mode", t("mode" + m)));
async function applyScene(sc) { await act("apply_scene", { id: sc.id }, t("t_scene", sceneName(sc))); }
function setLang(l) { lang = l; localStorage.setItem("vx-lang", l); applyI18n(); Flow.redraw(); }
function toggleTheme() {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next; localStorage.setItem("vx-theme", next);
  Flow.redraw(); drawChart(); lastTopoKey = "";
}

function wire() {
  $("speedBar").addEventListener("click", (e) => { const b = e.target.closest(".spd"); if (b && !b.disabled) setSpeed(+b.dataset.s); });
  $("modes").addEventListener("click", (e) => { const b = e.target.closest(".mode"); if (b && !b.disabled) setMode(+b.dataset.m); });
  $("langSeg").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) setLang(b.dataset.lang); });
  $("themeBtn").addEventListener("click", toggleTheme);
  $("openPalette").addEventListener("click", openPalette);
  $("palInput").addEventListener("input", filterPalette);
  $("palInput").addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") { palSel = Math.min(palList.length - 1, palSel + 1); drawPalette(); e.preventDefault(); }
    else if (e.key === "ArrowUp") { palSel = Math.max(0, palSel - 1); drawPalette(); e.preventDefault(); }
    else if (e.key === "Enter") { runPalette(palSel); e.preventDefault(); }
  });
  $("palList").addEventListener("click", (e) => { const li = e.target.closest("li[data-k]"); if (li) runPalette(+li.dataset.k); });
  $("palette").addEventListener("click", (e) => { if (e.target === $("palette")) $("palette").close(); });
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); openPalette(); return; }
    const tag = (e.target.tagName || "").toLowerCase();
    if (tag === "input" || tag === "select" || tag === "textarea" || document.querySelector("dialog[open]") || e.ctrlKey || e.metaKey || e.altKey) return;
    if (/^[1-5]$/.test(e.key) && S && S.connected) setSpeed(+e.key);
    if (e.key === "/") { e.preventDefault(); openPalette(); }
  });
  // boost
  $("boostBtns").addEventListener("click", (e) => { const b = e.target.closest("[data-min]"); if (b && !b.disabled) act("boost", { minutes: +b.dataset.min, speed: +$("boostSpeed").value }, t("t_boost")); });
  $("boostCancel").addEventListener("click", () => act("cancel_boost", {}, t("t_boost_stop")));
  // filter
  $("filterReset").addEventListener("click", async () => { if (await confirmBox(t("c_filter"))) act("filter_reset", { interval_days: +$("filterInterval").value }, t("t_filter")); });
  $("filterInterval").addEventListener("change", (e) => act("filter_interval", { interval_days: +e.target.value }, t("t_saved")));
  // scenes
  $("scenes").addEventListener("click", async (e) => {
    const del = e.target.closest("[data-del]");
    if (del) {
      e.stopPropagation();
      const sc = S.auto.scenes.find((x) => x.id === del.dataset.del);
      if (sc && await confirmBox(t("c_del_scene", sceneName(sc)))) act("delete_scene", { id: sc.id }, t("t_deleted"));
      return;
    }
    const card = e.target.closest(".scene");
    if (card && card.getAttribute("aria-disabled") !== "true") { const sc = S.auto.scenes.find((x) => x.id === card.dataset.id); if (sc) applyScene(sc); }
  });
  $("scenes").addEventListener("keydown", (e) => { if ((e.key === "Enter" || e.key === " ") && e.target.classList.contains("scene")) { e.preventDefault(); e.target.click(); } });
  $("sceneForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const ok = await act("save_scene", { scene: { name: $("sceneName").value, speed: +$("sceneSpeed").value, mode: +$("sceneMode").value } }, t("t_saved"));
    if (ok) $("sceneName").value = "";
  });
  // schedules
  $("schedForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const days = [...document.querySelectorAll("#schedDays input:checked")].map((i) => +i.value);
    const ok = await act("save_schedule", { rule: { time: $("schedTime").value, days, speed: $("schedSpeed").value, mode: $("schedMode").value, label: $("schedLabel").value, enabled: true } }, t("t_saved"));
    if (ok) $("schedLabel").value = "";
  });
  $("sched").addEventListener("click", async (e) => {
    const run = e.target.closest("[data-run]"), del = e.target.closest("[data-sdel]");
    if (run) act("run_schedule", { id: run.dataset.run }, t("t_ran"));
    if (del && await confirmBox(t("c_del_sched", del.dataset.time))) act("delete_schedule", { id: del.dataset.sdel }, t("t_deleted"));
  });
  $("sched").addEventListener("change", (e) => {
    const tog = e.target.closest("[data-tog]"); if (!tog) return;
    const r = S.auto.schedules.find((x) => x.id === tog.dataset.tog);
    if (r) act("save_schedule", { rule: Object.assign({}, r, { enabled: tog.checked }) });
  });
  // history
  $("histSeg").addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    histHours = +b.dataset.h; localStorage.setItem("vx-hist", histHours); markSeg("histSeg", "h", histHours); loadHistory();
  });
  markSeg("histSeg", "h", histHours);
  $("chart").addEventListener("mousemove", chartHover);
  $("chart").addEventListener("mouseleave", () => { $("chartTip").hidden = true; });
  new ResizeObserver(() => drawChart()).observe($("chart"));
  // network
  document.querySelectorAll('input[name="payload"]').forEach((r) => r.addEventListener("change", async () => {
    if (r.value === "cr" && !(await confirmBox(t("c_payload_cr")))) { render(S); return; }
    act("set_payload", { value: r.value }, r.value === "cr" ? t("t_payload_cr") : t("t_payload_lit"));
  }));
  $("conSeg").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; conFilter = b.dataset.f; markSeg("conSeg", "f", conFilter); lastFramesKey = ""; renderConsole(S && S.frames); });
  markSeg("conSeg", "f", conFilter);
  $("conPause").addEventListener("click", () => {
    conPaused = !conPaused; $("conPause").dataset.i18n = conPaused ? "resume" : "pause"; $("conPause").textContent = t($("conPause").dataset.i18n);
    if (!conPaused) { lastFramesKey = ""; renderConsole(S && S.frames); }
  });
  // camera
  $("camImg").addEventListener("load", () => { if (camOn) { $("camTag").textContent = t("cam_live"); $("camTag").className = "tag live"; } });
  $("camImg").addEventListener("error", () => {
    if (!camOn) return;
    $("camTag").textContent = t("cam_err"); $("camTag").className = "tag warn";
    setTimeout(() => { if (camOn) $("camImg").src = "/camera.mjpg?t=" + Date.now(); }, 4000);
  });
  $("camFull").addEventListener("click", () => { const c = $("cam"); (c.requestFullscreen || c.webkitRequestFullscreen).call(c); });
  $("camShot").addEventListener("click", () => {
    const img = $("camImg"); if (!img.naturalWidth) return;
    const cv = document.createElement("canvas"); cv.width = img.naturalWidth; cv.height = img.naturalHeight;
    cv.getContext("2d").drawImage(img, 0, 0);
    cv.toBlob((b) => {
      const a = document.createElement("a"); a.href = URL.createObjectURL(b);
      a.download = `vortice-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}.jpg`; a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 2000); toast(t("t_shot"));
    }, "image/jpeg", .92);
  });
  // nav highlight
  const links = document.querySelectorAll("[data-sec]");
  const io = new IntersectionObserver((ents) => {
    ents.forEach((en) => { if (en.isIntersecting) links.forEach((a) => a.classList.toggle("on", a.dataset.sec === en.target.id)); });
  }, { rootMargin: "-40% 0px -55% 0px" });
  document.querySelectorAll(".sec").forEach((s) => io.observe(s));
}
function markSeg(id, attr, val) { document.querySelectorAll(`#${id} button`).forEach((b) => { const on = String(b.dataset[attr]) === String(val); b.classList.toggle("on", on); b.setAttribute("aria-checked", on); }); }

// tick: tempi relativi, countdown boost, pannello che si spegne
setInterval(() => { if (S) { S.server_time += 1; render(); } }, 1000);
matchMedia("(prefers-color-scheme: light)").addEventListener("change", () => {
  if (!localStorage.getItem("vx-theme")) { document.documentElement.dataset.theme = matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"; Flow.redraw(); drawChart(); }
});

fetch("/api/reference").then((r) => r.json()).then((r) => { REF = r; buildStatic(); if (S) render(S); }).catch(() => {});
applyI18n();
wire();
connect();
})();
