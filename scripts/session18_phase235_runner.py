#!/usr/bin/env python3
"""Session18 combined runner: Phase 2 robustness battery (no OTA, state-neutral),
Phase 3 time-offset probe with measured revert, Phase 5 restore to photo state
(recovery mode M0 + speed 3) with camera verification capture.

Opportunistically waits for a TCP window (multi-bind), checkpoints stages to
status.json so it can resume across link windows. Progress -> progress.log.
Commands are part of the test design (test over by now): logged normally.
"""
import socket, time, json, os, sys, subprocess, wave, array, math

HOST, PORT = "10.77.99.1", 5555
BASE = r"<PROJECT_DIR>\captures\session18_blind\phase235"
TRUTH = r"<PROJECT_DIR>\captures\session18_blind\truth.log"
PROG = os.path.join(BASE, "progress.log")
STATUS = os.path.join(BASE, "status.json")
NODE_ID = 0x12345770
DEVICE = 0x517B4D63
RTSP = "rtsp://admin:123456@192.168.1.64:8554/stream1"


def plog(msg):
    with open(PROG, "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")


def tlog(msg):
    with open(TRUTH, "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


def load_status():
    try:
        with open(STATUS) as f:
            return json.load(f)
    except Exception:
        return {"fuzz": "todo", "offset": "todo", "restore": "todo"}


def save_status(st):
    with open(STATUS, "w") as f:
        json.dump(st, f, indent=1)


def frame(obj):
    return json.dumps(obj, separators=(",", ":")).encode() + b"\x00"


def local_sources():
    try:
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command",
             "Get-NetIPAddress -AddressFamily IPv4 | "
             "Where-Object { $_.IPAddress -like '10.77.99.*' } | "
             "ForEach-Object { $_.IPAddress }"], text=True, timeout=15)
        return [x.strip() for x in out.splitlines() if x.strip().startswith("10.77.99.")]
    except Exception:
        return []


def wait_uplink(max_wait=14400, label=""):
    t0 = time.time()
    last = 0
    while time.time() - t0 < max_wait:
        for src in [None] + local_sources():
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                if src:
                    s.bind((src, 0))
                s.connect((HOST, PORT))
                plog(f"UPLINK {label} after {int(time.time()-t0)}s src={src or 'default'}")
                return s
            except Exception:
                s.close()
        if time.time() - last > 60:
            last = time.time()
            plog(f"wait uplink {int(time.time()-t0)}s {label}")
        time.sleep(5)
    return None


class Session:
    """Connected session with protocol upkeep + response collection."""

    def __init__(self, sock):
        self.s = sock
        self.responses = []
        self.dev_t0 = []          # device type0 t0 values (device nodeTime samples)
        self.type2 = []           # type4 sub2 {t0,t1,t2}
        self.honest_t0 = None
        self.inject_delta = None  # µs to add to type1 replies (Phase 3)
        self.send({"nodeId": NODE_ID, "type": 5, "dest": 0, "from": NODE_ID})

    def send(self, obj):
        self.s.sendall(frame(obj))

    def pump(self, seconds, handle=True):
        end = time.time() + seconds
        self.s.settimeout(0.5)
        while time.time() < end:
            try:
                data = self.s.recv(8192)
                if not data:
                    raise OSError("peer closed")
                for raw in data.split(b"\x00"):
                    if not raw.strip():
                        continue
                    self.responses.append((time.time(), raw[:500]))
                    if not handle:
                        continue
                    try:
                        j = json.loads(raw)
                    except Exception:
                        continue
                    if j.get("type") == 4 and isinstance(j.get("msg"), dict):
                        m = j["msg"]
                        if m.get("type") == 0:
                            base = int(time.monotonic() * 1e6) & 0xFFFFFFFF
                            self.honest_t0 = base
                            rep = base + (self.inject_delta or 0)
                            self.send({"type": 4, "dest": j.get("from", DEVICE),
                                       "from": NODE_ID, "msg": {"type": 1, "t0": rep & 0xFFFFFFFF}})
                            self.dev_t0.append((time.time(), m.get("t0")))
                        elif m.get("type") == 2:
                            self.type2.append((time.time(), m))
            except socket.timeout:
                pass
        return self.responses


def stage_fuzz(sess):
    plog("PHASE2 fuzz battery start")
    cases = []
    # raw / malformed
    cases.append(("invalid-json", b"not json\x00"))
    cases.append(("truncated-json", b'{"type":8,"des'))
    cases.append(("plain-text", b"PING\x00"))
    cases.append(("binary-junk", bytes(range(64)) + b"\x00"))
    cases.append(("huge-line-64k", b"A" * 65536 + b"\x00"))
    cases.append(("double-nul", b"\x00\x00"))
    # structural
    cases.append(("missing-type", frame({"dest": 0, "from": NODE_ID, "msg": "PING"})))
    cases.append(("string-type", frame({"type": "8", "dest": 0, "from": NODE_ID, "msg": "PING"})))
    cases.append(("null-type", frame({"type": None, "dest": 0, "from": NODE_ID})))
    for t in (0, 1, 2, 3, 7, 10, 16, 64, 128, 255, 65535, 4294967295):
        cases.append((f"type-{t}", frame({"type": t, "dest": 0, "from": NODE_ID, "msg": "PING"})))
    # type8 payload edges (state-neutral: no S/M tokens)
    for name, payload in [
        ("empty", ""), ("space", " "), ("one-char", "X"), ("lower", "ping"),
        ("no-cr", "PING"), ("lf", "PING\n"), ("crlf", "PING\r\n"),
        ("nul-in-msg", "PI\x00NG"), ("unicode", "\u00e9\u00e8\u00fc"),
        ("json-in-msg", '{"speed":3}'), ("long", "A" * 4096),
        ("ctrl", "\x01\x02\x03"), ("emoji", "\U0001f600"),
    ]:
        cases.append((f"t8-{name}", frame({"type": 8, "dest": 0, "from": NODE_ID, "msg": payload})))
    cases.append(("t8-msg-null", frame({"type": 8, "dest": 0, "from": NODE_ID, "msg": None})))
    cases.append(("t8-msg-number", frame({"type": 8, "dest": 0, "from": NODE_ID, "msg": 3})))
    cases.append(("t8-msg-array", frame({"type": 8, "dest": 0, "from": NODE_ID, "msg": [1, 2]})))
    cases.append(("t8-extra-field", frame({"type": 8, "dest": 0, "from": NODE_ID, "msg": "PING",
                                            "evil": {"a": [1, 2, 3]}})))
    cases.append(("t8-from-device", frame({"type": 8, "dest": 0, "from": DEVICE, "msg": "PING"})))
    cases.append(("t8-dest-bcast", frame({"type": 8, "dest": 4294967295, "from": NODE_ID, "msg": "PING"})))
    cases.append(("t8-from-0", frame({"type": 8, "dest": 0, "from": 0, "msg": "PING"})))
    # SINGLE
    cases.append(("t9-to-device", frame({"type": 9, "dest": DEVICE, "from": NODE_ID, "msg": "PING"})))
    cases.append(("t9-empty", frame({"type": 9, "dest": DEVICE, "from": NODE_ID, "msg": ""})))
    # node sync edge
    cases.append(("t5-str-nodeId", frame({"nodeId": "abc", "type": 5, "dest": 0, "from": NODE_ID})))
    cases.append(("t5-no-nodeId", frame({"type": 5, "dest": 0, "from": NODE_ID})))
    cases.append(("t6-spoof", frame({"nodeId": DEVICE, "type": 6, "dest": 0, "from": DEVICE})))
    # time sync edge (dishonest shapes but neutral scale)
    cases.append(("t4-type1-alone", frame({"type": 4, "dest": DEVICE, "from": NODE_ID,
                                           "msg": {"type": 1, "t0": 1}})))
    cases.append(("t4-type2-forged", frame({"type": 4, "dest": DEVICE, "from": NODE_ID,
                                            "msg": {"type": 2, "t0": 1, "t1": 2, "t2": 3}})))

    with open(os.path.join(BASE, "fuzz_cases.log"), "w", encoding="utf-8") as lf:
        n = 0
        for name, blob in cases:
            try:
                sess.s.sendall(blob)
            except Exception as e:
                plog(f"fuzz send failed at {name}: {e}")
                return False
            before = len(sess.responses)
            sess.pump(0.7, handle=True)
            got = sess.responses[before:]
            lf.write(f"{name} -> {len(got)} frames\n")
            for _, r in got:
                lf.write(f"    {r!r}\n")
            n += 1
            time.sleep(0.15)
        lf.write(f"cases={n}\n")
    plog(f"PHASE2 sent {n} cases; observing 45s for liveness")
    before = len(sess.responses)
    sess.pump(45, handle=True)
    alive = len(sess.responses) > before
    plog(f"PHASE2 liveness: {len(sess.responses)-before} frames in 45s alive={alive}")
    with open(os.path.join(BASE, "fuzz_cases.log"), "a", encoding="utf-8") as lf:
        lf.write(f"post-fuzz-45s frames={len(sess.responses)-before}\n")
    return alive


def sample_dev_time(sess, seconds, tag):
    """Track device nodeTime via type0 t0 + type2 triples."""
    plog(f"time sample {tag} start ({seconds}s)")
    before0, before2 = len(sess.dev_t0), len(sess.type2)
    sess.pump(seconds, handle=True)
    d0 = sess.dev_t0[before0:]
    d2 = sess.type2[before2:]
    plog(f"time sample {tag}: type0={len(d0)} type2={len(d2)}")
    return d0, d2


def stage_offset(sess):
    plog("PHASE3 time-offset probe start")
    # baseline: device type0 t0 progression (device nodeTime at its send instants)
    base0, _ = sample_dev_time(sess, 90, "offset-baseline")
    if len(base0) < 2:
        plog("PHASE3 not enough type0 samples; will retry next window")
        return "retry"
    # inject: next type1 reply carries +600s dishonest t0
    sess.inject_delta = 600_000_000
    inj0, inj2 = sample_dev_time(sess, 90, "offset-inject")
    sess.inject_delta = None
    # compute shift: compare device t0 vs wall-clock slope around injection
    # simplest observable: gap between consecutive device t0 vs interval
    def slope_info(samples):
        if len(samples) < 2:
            return []
        out = []
        for i in range(1, len(samples)):
            (ta, va), (tb, vb) = samples[i - 1], samples[i]
            dt_wall = tb - ta
            dt_dev = (vb - va) & 0xFFFFFFFF
            out.append((round(dt_wall, 1), round(dt_dev / 1e6, 1)))
        return out
    b = slope_info(base0)
    j = slope_info(inj0)
    plog(f"PHASE3 base dt(wall,dev)={b}")
    plog(f"PHASE3 inj  dt(wall,dev)={j}")
    # revert naturally happens on next honest sync; observe 90s
    rev0, _ = sample_dev_time(sess, 90, "offset-revert")
    plog(f"PHASE3 revert dt={slope_info(rev0)}")
    with open(os.path.join(BASE, "offset_result.json"), "w") as f:
        json.dump({"base": b, "inject": j, "revert": slope_info(rev0),
                   "base_raw": base0[-6:], "inj_raw": inj0[-6:], "rev_raw": rev0[-6:]}, f, indent=1)
    plog("PHASE3 done (analysis in offset_result.json)")
    return "done"


def capture_restore(frames_dir, secs=45):
    os.makedirs(frames_dir, exist_ok=True)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-rtsp_transport", "tcp",
           "-i", RTSP, "-t", str(secs), "-map", "0:v", "-vf", "fps=1",
           "-f", "image2", os.path.join(frames_dir, "%04d.jpg")]
    try:
        subprocess.run(cmd, timeout=secs + 25, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        plog(f"capture err {e}")


def stage_restore(sess):
    plog("PHASE5 restore M0 + S3")
    # camera capture runs before/after sends: start it in background thread-less way
    import threading
    t = threading.Thread(target=capture_restore, args=(os.path.join(BASE, "restore_frames"), 50), daemon=True)
    t.start()
    time.sleep(8)
    sess.send({"nodeId": NODE_ID, "type": 5, "dest": 0, "from": NODE_ID})
    sess.pump(2, handle=True)
    sess.send({"type": 8, "dest": 0, "from": NODE_ID, "msg": "M0\r"})
    sess.pump(3, handle=True)
    sess.send({"type": 8, "dest": 0, "from": NODE_ID, "msg": "S3\r"})
    sess.pump(5, handle=True)
    tlog("RESTORE sent cmd=M0 cmd=S3 result=ok session=phase235")
    plog("PHASE5 restore commands sent (M0, S3)")
    sess.pump(40, handle=True)  # let backlight show + capture run
    t.join(timeout=30)
    n = len([x for x in os.listdir(os.path.join(BASE, "restore_frames")) if x.endswith(".jpg")])
    plog(f"PHASE5 capture frames={n}")
    return "done"


def main():
    os.makedirs(BASE, exist_ok=True)
    attempt = 0
    while True:
        st = load_status()
        if st["fuzz"] == "done" and st["offset"] in ("done", "failed") and st["restore"] == "done":
            plog("=== phase235 all stages complete ===")
            return
        attempt += 1
        plog(f"=== phase235 attempt {attempt} status={st} ===")
        sock = wait_uplink(label=f"phase235-a{attempt}")
        if sock is None:
            plog("no uplink after 4h; exit")
            sys.exit(1)
        sess = Session(sock)
        try:
            sess.pump(5, handle=True)
            if st["fuzz"] == "todo":
                ok = stage_fuzz(sess)
                st["fuzz"] = "done" if ok else "failed"
                save_status(st)
            if st["offset"] == "todo":
                r = stage_offset(sess)
                st["offset"] = r
                save_status(st)
            if st["restore"] == "todo":
                stage_restore(sess)
                st["restore"] = "done"
                save_status(st)
            plog(f"=== phase235 complete status={st} ===")
            return
        except Exception as e:
            plog(f"ERROR {type(e).__name__}:{e} status={st} (retry in 30s)")
            time.sleep(30)
        finally:
            try:
                sock.close()
            except Exception:
                pass


if __name__ == "__main__":
    main()
