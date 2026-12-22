#!/usr/bin/env python3
"""Autonomous blind-step runner for session18 steps 4-6.

Catches the next working TCP window, sends ONE random S/M command per step
(silent by contract: never prints the command), captures camera frames+audio
for the observation window, records truth ONLY to truth.log and observations
ONLY to run46/stepN/. Runs in background; progress -> run46/progress.log.
"""
import socket, time, json, random, sys, os, subprocess, shutil, wave, math

HOST, PORT = '10.77.99.1', 5555
TRUTH = r"<PROJECT_DIR>\captures\session18_blind\truth.log"
BASE = r"<PROJECT_DIR>\captures\session18_blind\run46"
PROG = os.path.join(BASE, "progress.log")
POOL = ['S1', 'S2', 'S3', 'S4', 'S5', 'M0', 'M1', 'M2', 'M3']
STEPS_TOTAL = 3
CAPTURE_SECS = 80
RTSP = "rtsp://admin:123456@192.168.1.64:8554/stream1"
NODE_FIXED = 0x12345678


def tlog(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(TRUTH, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")


def plog(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(PROG, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")


def frame(obj):
    return json.dumps(obj, separators=(',', ':')).encode() + b'\x00'


def local_sources():
    srcs = []
    try:
        import subprocess
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command",
             "Get-NetIPAddress -AddressFamily IPv4 | "
             "Where-Object { $_.IPAddress -like '10.77.99.*' } | "
             "ForEach-Object { $_.IPAddress }"],
            text=True, timeout=15)
        srcs = [x.strip() for x in out.splitlines() if x.strip().startswith("10.77.99.")]
    except Exception:
        pass
    return srcs


def wait_for_uplink(max_wait=14400, label=""):
    """Probe TCP until a live socket is obtained. Returns socket or None."""
    t0 = time.time()
    last = 0
    while time.time() - t0 < max_wait:
        attempts = [None] + local_sources()
        for src in attempts:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                if src:
                    s.bind((src, 0))
                s.connect((HOST, PORT))
                elapsed = int(time.time() - t0)
                plog(f"UPLINK ok after {elapsed}s {label} src={src or 'default'}")
                return s
            except Exception:
                s.close()
        if time.time() - last > 60:
            last = time.time()
            plog(f"wait uplink {int(time.time()-t0)}s {label} srcs={local_sources()}")
        time.sleep(5)
    plog(f"UPLINK timeout {max_wait}s {label}")
    return None


def drain(s, seconds, node_id):
    end = time.time() + seconds
    s.settimeout(0.5)
    while time.time() < end:
        try:
            data = s.recv(8192)
            if not data:
                return False
            for f in data.split(b'\x00'):
                if not f.strip():
                    continue
                try:
                    j = json.loads(f)
                except Exception:
                    continue
                t = j.get('type')
                if t == 4 and isinstance(j.get('msg'), dict) and j['msg'].get('type') == 0:
                    s.sendall(frame({'type': 4, 'dest': j['from'], 'from': node_id,
                                     'msg': {'type': 1, 't0': int(time.monotonic() * 1_000_000) & 0xFFFFFFFF}}))
                elif t == 5:
                    s.sendall(frame({'nodeId': node_id, 'type': 6, 'dest': j['from'], 'from': node_id}))
        except socket.timeout:
            pass
        except OSError:
            return False
    return True


def start_capture(stepdir):
    frames = os.path.join(stepdir, "frames")
    os.makedirs(frames, exist_ok=True)
    wav = os.path.join(stepdir, "audio.wav")
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-rtsp_transport", "tcp",
           "-i", RTSP, "-t", str(CAPTURE_SECS),
           "-map", "0:v", "-vf", "fps=1", "-f", "image2",
           os.path.join(frames, "%04d.jpg"),
           "-map", "0:a", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1", wav]
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def audio_stats(wavpath):
    try:
        w = wave.open(wavpath, "rb")
        n = w.getnframes()
        sr = w.getframerate()
        data = w.readframes(n)
        w.close()
        import array
        a = array.array('h', data)
        win = sr
        out = []
        for i in range(0, len(a) - win, win):
            seg = a[i:i + win]
            rms = math.sqrt(sum(x * x for x in seg) / len(seg))
            out.append(round(rms, 1))
        return out
    except Exception as e:
        return [f"err:{e}"]


def run_step(step_no):
    stepdir = os.path.join(BASE, f"step{step_no}")
    if os.path.isdir(stepdir):
        shutil.rmtree(stepdir, ignore_errors=True)
    os.makedirs(stepdir, exist_ok=True)

    sock = wait_for_uplink(max_wait=14400, label=f"step{step_no}")
    if sock is None:
        return False

    cmd = random.choice(POOL)
    node_id = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
    while node_id in (0x517B4D63, 0x12345678):
        node_id = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF

    cap = start_capture(stepdir)
    t0 = time.time()
    plog(f"step{step_no} capture started")

    try:
        if not drain(sock, 6, node_id):
            raise OSError("socket died during baseline")
        sock.sendall(frame({'nodeId': node_id, 'type': 5, 'dest': 0, 'from': node_id}))
        if not drain(sock, 2, node_id):
            raise OSError("socket died after hello")
        sock.sendall(frame({'type': 4, 'dest': 0x517B4D63, 'from': node_id, 'msg': {'type': 0}}))
        if not drain(sock, 3, node_id):
            raise OSError("socket died after sync")
        sock.sendall(frame({'type': 8, 'dest': 0, 'from': node_id, 'msg': f'{cmd}\\r'}))
        sent_at = time.strftime("%H:%M:%S")
        drain(sock, 12, node_id)
        tlog(f"SENT cmd={cmd} sent_at={sent_at} nodeId=0x{node_id:08X} result=ok step={step_no}")
        plog(f"step{step_no} SENT (time-only marker)")
        sent_ok = True
    except Exception as e:
        tlog(f"NOSEND cmd={cmd} nodeId=0x{node_id:08X} error={type(e).__name__}:{e} step={step_no}")
        plog(f"step{step_no} NOSEND {type(e).__name__}")
        sent_ok = False
    finally:
        try:
            sock.close()
        except Exception:
            pass

    try:
        cap.wait(timeout=CAPTURE_SECS + 30)
    except subprocess.TimeoutExpired:
        cap.kill()
    err = cap.stderr.read().decode(errors='replace') if cap.stderr else ""
    if err.strip():
        with open(os.path.join(stepdir, "ffmpeg.log"), "a", encoding="utf-8") as f:
            f.write(err)

    nframes = len([x for x in os.listdir(os.path.join(stepdir, "frames")) if x.endswith(".jpg")])
    rms = audio_stats(os.path.join(stepdir, "audio.wav"))
    with open(os.path.join(stepdir, "obs.json"), "w", encoding="utf-8") as f:
        json.dump({"capture_start": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)),
                   "frames": nframes, "audio_rms_per_sec": rms}, f, indent=1)
    plog(f"step{step_no} capture done frames={nframes} rms_n={len(rms)} elapsed={int(time.time()-t0)}s")
    return sent_ok


def main():
    os.makedirs(BASE, exist_ok=True)
    plog(f"=== autorun start steps={STEPS_TOTAL} ===")
    done = 0
    blocked = 0
    while done < STEPS_TOTAL:
        step_no = 4 + done
        ok = run_step(step_no)
        if ok:
            done += 1
            plog(f"progress {done}/{STEPS_TOTAL}")
        else:
            blocked += 1
            plog(f"attempt blocked (#{blocked})")
            if blocked >= 40:
                plog("too many blocked attempts, exiting")
                break
            time.sleep(10)
    plog(f"=== autorun done sent={done} blocked={blocked} ===")


if __name__ == "__main__":
    main()
