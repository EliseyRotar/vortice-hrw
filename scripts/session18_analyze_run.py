#!/usr/bin/env python3
"""Session18 run46 frame+audio analyzer.

Temporal bright-blob detection over captured frames (no pre-calibration needed):
pixels that swing between dark and bright across the observation window = LED
candidates (backlight stays on ~60s after a press). OSD burn-in regions excluded.
Outputs analysis per step: clusters + per-cluster on/off timeline + audio RMS.

Usage: python session18_analyze_run.py [stepdir ...]   (default: all steps in run46)
"""
import os, sys, json, math, wave, array
import numpy as np
from PIL import Image

BASE = r"<PROJECT_DIR>\captures\session18_blind\run46"
EXCLUDE = [(0, 0, 480, 95), (830, 615, 1280, 720)]  # OSD text burn-in


def load_frames(fdir):
    frames = sorted(f for f in os.listdir(fdir) if f.endswith(".jpg"))
    arrs = []
    for f in frames:
        try:
            im = Image.open(os.path.join(fdir, f)).convert("L")
            a = np.asarray(im, dtype=np.uint8)
            if a.shape != (720, 1280):
                a = np.array(Image.fromarray(a).resize((1280, 720)))
            arrs.append(a)
        except Exception:
            continue
    if not arrs:
        return None, []
    stack = np.stack(arrs)
    med = np.median(stack.reshape(stack.shape[0], -1), axis=1)[:, None, None]
    good = np.abs(stack.reshape(stack.shape[0], -1).mean(axis=1) - med.reshape(-1)) < 40
    return stack[good], frames


def clusters(mask, cell=16, min_px=6):
    H, W = mask.shape
    gh, gw = H // cell, W // cell
    grid = mask[:gh * cell, :gw * cell].reshape(gh, cell, gw, cell).sum(axis=(1, 3))
    occ = grid >= 1
    seen = np.zeros_like(occ, dtype=bool)
    out = []
    for i in range(gh):
        for j in range(gw):
            if occ[i, j] and not seen[i, j]:
                stack = [(i, j)]
                seen[i, j] = True
                comp = []
                while stack:
                    y, x = stack.pop()
                    comp.append((y, x))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < gh and 0 <= nx < gw and occ[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
                px = int(grid[[c[0] for c in comp], [c[1] for c in comp]].sum())
                if px < min_px:
                    continue
                ys = [c[0] * cell + cell // 2 for c in comp]
                xs = [c[1] * cell + cell // 2 for c in comp]
                out.append({"cx": int(sum(xs) / len(xs)), "cy": int(sum(ys) / len(ys)),
                            "cells": len(comp), "px": px})
    out.sort(key=lambda c: -c["px"])
    return out


def timeline(stack, cl, rad=14):
    if not cl:
        return []
    out = []
    for c in cl[:8]:
        y0, y1 = max(0, c["cy"] - rad), min(stack.shape[1], c["cy"] + rad)
        x0, x1 = max(0, c["cx"] - rad), min(stack.shape[2], c["cx"] + rad)
        roi = stack[:, y0:y1, x0:x1]
        profile = []
        for fr in roi:
            v = fr.astype(np.int16)
            profile.append(int((v > 200).sum()))
        out.append({"cx": c["cx"], "cy": c["cy"], "px": c["px"],
                    "bright_per_frame": profile})
    return out


def rms_curve(wavpath):
    try:
        w = wave.open(wavpath, "rb")
        sr, n = w.getframerate(), w.getnframes()
        a = array.array("h", w.readframes(n))
        w.close()
        return [round(math.sqrt(sum(x * x for x in a[i:i + sr]) / sr), 1)
                for i in range(0, len(a) - sr, sr)]
    except Exception as e:
        return [f"err:{e}"]


def analyze(stepdir):
    fdir = os.path.join(stepdir, "frames")
    stack, names = load_frames(fdir)
    res = {"dir": stepdir, "frames_kept": 0 if stack is None else int(stack.shape[0]),
           "clusters": [], "timeline": [], "audio_rms": rms_curve(os.path.join(stepdir, "audio.wav"))}
    if stack is None:
        return res
    mx = stack.max(axis=0)
    mn = stack.min(axis=0)
    delta = mx.astype(np.int16) - mn.astype(np.int16)
    mask = (delta > 55) & (mx > 175)
    for x0, y0, x1, y1 in EXCLUDE:
        mask[y0:y1, x0:x1] = False
    cl = clusters(mask)
    res["frames_kept"] = int(stack.shape[0])
    res["clusters"] = cl
    res["timeline"] = timeline(stack, cl)
    Image.fromarray((mask * 255).astype(np.uint8)).save(os.path.join(stepdir, "mask.png"))
    return res


def main():
    dirs = sys.argv[1:]
    if not dirs:
        dirs = [os.path.join(BASE, f"step{n}") for n in (4, 5, 6)]
    all_res = []
    for d in dirs:
        if not os.path.isdir(d):
            continue
        r = analyze(d)
        all_res.append(r)
        with open(os.path.join(d, "analysis.json"), "w", encoding="utf-8") as f:
            json.dump(r, f, indent=1)
        print(f"{os.path.basename(d)}: frames={r['frames_kept']} clusters={len(r['clusters'])} "
              f"top={[(c['cx'], c['cy'], c['px']) for c in r['clusters'][:6]]}")
    with open(os.path.join(BASE, "analysis_all.json"), "w", encoding="utf-8") as f:
        json.dump(all_res, f, indent=1)


if __name__ == "__main__":
    main()
