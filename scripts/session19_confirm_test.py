#!/usr/bin/env python3
"""Session 19 confirmation test: S1-S5 and M0-M3 sent from software, both payload
variants, camera-decoded. Follow-up to analysis/37.

What it settles:
  1. Does the CR variant (S<n> + 0x0D, what the device itself sends and what
     hub.py could send) work, or only the verified literal backslash + "r"?
  2. Do M0-M3 sent from software change the mode?
  3. S2 and S4 (never tested with instruments).

Design:
  - The plan (order of commands and payload variants) is generated and written to
    plan.json BEFORE anything is sent; its SHA256 goes to progress.log. Nothing
    about the commands is printed while running.
  - Every S trial targets a speed different from the previous one, every M trial
    a mode different from the previous one, so the panel cannot just be showing
    the old state.
  - The S trials run first. Each speed is sent once per payload variant.
  - Decoding is automatic, with fixed thresholds: speed = number of lit LEDs in
    the speed column; mode = on/off pattern of the 3 mode LEDs. LED positions are
    found from the frames (the brightest S5 trial), so moving the camera between
    sessions does not break the decoder.

Usage (camera on RTSP and Realtek WiFi 2 on VORTICE_HRW, from the project root):
  python -I scripts/session19_confirm_test.py run      # plan + run all trials
  python -I scripts/session19_confirm_test.py analyze  # decode and write results.md
  python -I scripts/session19_confirm_test.py analyze --base <dir>
       (analyze works on any folder with plan.json + trialNN/frames/)

Runtime: 18 trials x ~2.3 min, plus waits for uplink windows.
"""
import argparse
import hashlib
import json
import os
import random
import sys
import time

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

DEFAULT_BASE = os.path.join(ROOT, "captures", "session19_confirm")
VARIANTS = {"literal": "\\r", "cr": "\r"}  # literal = verified in session 18
LIT_THRESHOLD = 60.0   # over plain-panel reference; run46: lit 95-155, off < 35
BLOB_THRESHOLD = 200   # absolute gray level for LED blob detection
RAD = 7


# ---------------------------------------------------------------- plan
def make_plan(seed=None):
    rng = random.Random(seed)
    s_trials = [(f"S{n}", v) for n in range(1, 6) for v in VARIANTS]
    m_trials = [(f"M{n}", v) for n in range(4) for v in VARIANTS]

    def order(trials):
        # shuffle until no two consecutive trials carry the same command
        for _ in range(10000):
            rng.shuffle(trials)
            if all(trials[i][0] != trials[i + 1][0] for i in range(len(trials) - 1)):
                return trials
        raise RuntimeError("could not order trials")

    s_trials = order(s_trials)
    m_trials = order(m_trials)
    # the first S must differ from the last speed known before the run (unknown),
    # so the first trial of each block is marked non-discriminating.
    plan = []
    for i, (cmd, var) in enumerate(s_trials + m_trials):
        first_of_block = i == 0 or i == len(s_trials)
        plan.append({"trial": i + 1, "cmd": cmd, "variant": var,
                     "discriminating": not first_of_block})
    return plan


# ---------------------------------------------------------------- run
def run(base):
    import session18_autorun as A  # capture + mesh helpers from session 18

    os.makedirs(base, exist_ok=True)
    A.BASE = base
    A.PROG = os.path.join(base, "progress.log")
    A.TRUTH = os.path.join(base, "truth.log")

    plan_path = os.path.join(base, "plan.json")
    if os.path.exists(plan_path):
        sys.exit("plan.json already exists: use a new --base folder")
    plan = make_plan()
    blob = json.dumps(plan, indent=1).encode()
    with open(plan_path, "wb") as f:
        f.write(blob)
    A.plog(f"=== session19 confirm start trials={len(plan)} "
           f"plan_sha256={hashlib.sha256(blob).hexdigest()} ===")

    for t in plan:
        stepdir = os.path.join(base, f"trial{t['trial']:02d}")
        for attempt in range(40):
            if run_trial(A, t, stepdir):
                break
            A.plog(f"trial{t['trial']:02d} blocked #{attempt + 1}")
            time.sleep(10)
        else:
            A.plog("too many blocked attempts, stopping")
            return
    A.plog("=== session19 confirm done ===")


def run_trial(A, t, stepdir):
    import shutil
    import subprocess

    if os.path.isdir(stepdir):
        shutil.rmtree(stepdir, ignore_errors=True)
    os.makedirs(stepdir)
    sock = A.wait_for_uplink(max_wait=14400, label=f"trial{t['trial']:02d}")
    if sock is None:
        return False
    node_id = random.randint(0x10000000, 0x7FFFFFFF)
    while node_id in (0x517B4D63, 0x12345678):
        node_id = random.randint(0x10000000, 0x7FFFFFFF)

    cap = A.start_capture(stepdir)
    t0 = time.time()
    ok = False
    try:
        if not A.drain(sock, 6, node_id):
            raise OSError("socket died during baseline")
        sock.sendall(A.frame({"nodeId": node_id, "type": 5, "dest": 0, "from": node_id}))
        if not A.drain(sock, 2, node_id):
            raise OSError("socket died after hello")
        sock.sendall(A.frame({"type": 4, "dest": 0x517B4D63, "from": node_id,
                              "msg": {"type": 0}}))
        if not A.drain(sock, 3, node_id):
            raise OSError("socket died after sync")
        msg = t["cmd"] + VARIANTS[t["variant"]]
        sock.sendall(A.frame({"type": 8, "dest": 0, "from": node_id, "msg": msg}))
        sent_epoch = time.time()
        A.drain(sock, 12, node_id)
        A.tlog(f"SENT trial={t['trial']} cmd={t['cmd']} variant={t['variant']} "
               f"sent_epoch={sent_epoch:.1f} nodeId=0x{node_id:08X}")
        A.plog(f"trial{t['trial']:02d} SENT (time-only marker)")
        ok = True
    except Exception as e:
        A.tlog(f"NOSEND trial={t['trial']} error={type(e).__name__}:{e}")
    finally:
        sock.close()

    try:
        cap.wait(timeout=A.CAPTURE_SECS + 30)
    except subprocess.TimeoutExpired:
        cap.kill()
    with open(os.path.join(stepdir, "obs.json"), "w", encoding="utf-8") as f:
        json.dump({"capture_start_epoch": t0,
                   "audio_rms_per_sec": A.audio_stats(os.path.join(stepdir, "audio.wav"))},
                  f, indent=1)
    return ok


# ---------------------------------------------------------------- analyze
def gray(path):
    return np.asarray(Image.open(path).convert("L"), dtype=np.float32)


def find_blobs(a):
    """Centres of bright blobs (simple flood fill, no extra deps)."""
    mask = a > BLOB_THRESHOLD
    seen = np.zeros_like(mask)
    blobs = []
    ys, xs = np.nonzero(mask)
    for y, x in zip(ys, xs):
        if seen[y, x]:
            continue
        stack, pts = [(y, x)], []
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            pts.append((cy, cx))
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < a.shape[0] and 0 <= nx < a.shape[1] \
                        and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        if 20 <= len(pts) <= 2000:
            p = np.array(pts)
            h = p[:, 0].max() - p[:, 0].min() + 1
            w = p[:, 1].max() - p[:, 1].min() + 1
            # LEDs are round and filled; OSD characters are thin or elongated
            if 0.6 <= w / h <= 1.6 and len(pts) / (w * h) >= 0.6 and min(w, h) >= 6:
                blobs.append((int(p[:, 1].mean()), int(p[:, 0].mean())))
    return blobs


def frames_of(base, trial):
    fdir = os.path.join(base, f"trial{trial:02d}", "frames")
    if not os.path.isdir(fdir):
        fdir = os.path.join(base, f"step{trial}", "frames")  # run46 layout
    if not os.path.isdir(fdir):
        return []
    return [os.path.join(fdir, f) for f in sorted(os.listdir(fdir)) if f.endswith(".jpg")]


def vertical_bar(blobs):
    """Find 5 blobs on a near-vertical line with even spacing (the speed bar).
    Camera OSD text is horizontal, so it never matches."""
    from itertools import combinations
    best = None
    for combo in combinations(sorted(blobs, key=lambda b: b[1]), 5):
        xs = [b[0] for b in combo]
        ys = [b[1] for b in combo]
        gaps = np.diff(ys)
        if max(xs) - min(xs) > 40 or gaps.min() < 25:
            continue
        spread = gaps.std() / gaps.mean()
        if spread < 0.25 and (best is None or spread < best[0]):
            best = (spread, combo)
    return list(best[1]) if best else None


def locate_leds(base, plan):
    """Speed LEDs = 5 vertically aligned blobs in a lit frame of an S5 trial.
    Mode LEDs = blobs left of the bar, within its height, from all trials."""
    bar = None
    for t in plan:
        if t["cmd"] != "S5":
            continue
        for p in frames_of(base, t["trial"])[10:40]:
            blobs = [b for b in find_blobs(gray(p))]
            if len(blobs) > 25:
                continue
            bar = vertical_bar(blobs)
            if bar:
                break
        if bar:
            break
    if not bar:
        raise RuntimeError("no S5 frame with a 5-LED vertical bar: check camera framing")
    bar.sort(key=lambda b: -b[1])  # bottom first
    pitch = (bar[0][1] - bar[-1][1]) / 4
    x_bar = min(x for x, _ in bar)
    y_top, y_bot = bar[-1][1] - pitch / 2, bar[0][1] + pitch / 2
    pts = []
    for t in plan:
        for p in frames_of(base, t["trial"])[12:70:10]:
            for x, y in find_blobs(gray(p)):
                if x_bar - 2.5 * pitch < x < x_bar - pitch / 4 and y_top < y < y_bot:
                    pts.append((x, y))
    # cluster mode blobs by y (tolerance: half a pitch)
    clusters = []
    for x, y in sorted(pts, key=lambda q: q[1]):
        if clusters and y - clusters[-1][-1][1] < pitch / 2:
            clusters[-1].append((x, y))
        else:
            clusters.append([(x, y)])
    mode_leds = [(int(np.mean([q[0] for q in c])), int(np.mean([q[1] for q in c])))
                 for c in clusters]
    return bar, mode_leds, x_bar


def decode_frame(a, speed_leds, mode_leds, cut):
    ref_x = int(max(x for x, _ in speed_leds) + 20)
    y0 = min(y for _, y in speed_leds)
    y1 = max(y for _, y in speed_leds)
    ref = a[y0:y1, ref_x:ref_x + 30].mean()

    def val(x, y):
        return a[y - RAD:y + RAD, x - RAD:x + RAD].mean() - ref

    speed = sum(1 for x, y in speed_leds if val(x, y) > LIT_THRESHOLD)
    mode = "".join("1" if val(x, y) > LIT_THRESHOLD else "0" for x, y in mode_leds)
    return speed, mode


def analyze(base):
    with open(os.path.join(base, "plan.json"), encoding="utf-8") as f:
        plan = json.load(f)
    speed_leds, mode_leds, cut = locate_leds(base, plan)
    rows = []
    for t in plan:
        frames = frames_of(base, t["trial"])
        decs = [decode_frame(gray(p), speed_leds, mode_leds, cut) for p in frames]
        lit = [d for d in decs if d[0] > 0]
        first = next((i + 1 for i, d in enumerate(decs) if d[0] > 0), None)
        speed = max(set(d[0] for d in lit), key=[d[0] for d in lit].count) if lit else None
        modes = [d[1] for d in lit]
        mode = max(set(modes), key=modes.count) if modes else None
        rows.append(dict(t, frames=len(frames), lit_frames=len(lit), first_lit=first,
                         speed=speed, mode_pattern=mode))

    lines = ["# Session 19 confirm test: results", "",
             f"Speed LEDs (bottom first): {speed_leds}", f"Mode LEDs: {mode_leds}", "",
             "| trial | cmd | variant | discr. | lit frames | first lit | speed | mode LEDs | S check |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        check = ""
        if r["cmd"].startswith("S"):
            check = "OK" if r["speed"] == int(r["cmd"][1]) else "FAIL"
        lines.append(f"| {r['trial']} | {r['cmd']} | {r['variant']} | {r['discriminating']} "
                     f"| {r['lit_frames']} | {r['first_lit']} | {r['speed']} "
                     f"| {r['mode_pattern']} | {check} |")

    lines += ["", "## Summary", ""]
    for var in VARIANTS:
        s = [r for r in rows if r["cmd"].startswith("S") and r["variant"] == var
             and r["discriminating"]]
        ok = sum(1 for r in s if r["speed"] == int(r["cmd"][1]))
        lines.append(f"- S, variant `{var}`: {ok}/{len(s)} discriminating trials correct")
    # M: a working mode command gives one stable LED pattern per mode value,
    # distinct between modes. Checked per variant, no mapping assumed.
    for var in VARIANTS:
        m = [r for r in rows if r["cmd"].startswith("M") and r["variant"] == var]
        by_cmd = {}
        for r in m:
            by_cmd.setdefault(r["cmd"], set()).add(r["mode_pattern"])
        lines.append(f"- M, variant `{var}`: patterns {dict((k, sorted(map(str, v))) for k, v in by_cmd.items())}")
    m_all = [r for r in rows if r["cmd"].startswith("M") and r["mode_pattern"]]
    mapping = {}
    for r in m_all:
        mapping.setdefault(r["cmd"], set()).add(r["mode_pattern"])
    consistent = all(len(v) == 1 for v in mapping.values()) and \
        len({next(iter(v)) for v in mapping.values()}) == len(mapping)
    if not mapping:
        consistent = "n/a (no decoded M trials)"
    lines.append(f"- M overall: one distinct pattern per mode across both variants = {consistent}")
    lines.append("  (if False, compare per variant: the variant that does not work will "
                 "show the previous mode's pattern)")

    out = os.path.join(base, "results.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nwritten {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["run", "analyze", "plan-preview-count"])
    ap.add_argument("--base", default=DEFAULT_BASE)
    a = ap.parse_args()
    if a.action == "run":
        run(a.base)
    elif a.action == "analyze":
        analyze(a.base)
    else:
        p = make_plan()
        print(f"{len(p)} trials (commands not shown)")


if __name__ == "__main__":
    main()
