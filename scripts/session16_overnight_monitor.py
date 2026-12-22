#!/usr/bin/env python3
"""Session 16 overnight PASSIVE mesh monitor.

Rules: NEVER sends type 8/9 (no S/M actuator strings), never type 7/10/11/12.
Auto-replies only at session layer (NODE_SYNC type5->type6, TIME_SYNC type1/2)
— these do not alter fan/mode state. Reconnects forever on any drop.
Every frame (in/out) is appended to overnight_monitor.log with timestamps.
"""
import socket, time, json, random, os, sys, traceback

HOST, PORT = '10.77.99.1', 5555
LOG = r"<PROJECT_DIR>\captures\session16-baseline\overnight_monitor.log"
os.makedirs(os.path.dirname(LOG), exist_ok=True)
STATS = {'rx_frame': 0, 'rx_app': 0, 'rx_ts': 0, 'rx_ns': 0, 'other': 0,
         'tx_ns': 0, 'tx_ts': 0, 'reconns': 0, 'closes': 0}
t_start = time.time()

def log(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S.")
    line = f"[{ts}{int(time.time()*1000)%1000:03d}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def frame(obj):
    return json.dumps(obj, separators=(',', ':')).encode() + b'\x00'

def new_node():
    n = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
    while n in (0x517B4D63, 0x12345678):
        n = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
    return n

NODE_ID = new_node()
last_summary = time.time()

def summary(force=False):
    global last_summary
    if force or time.time() - last_summary >= 300:
        up = time.time() - t_start
        log(f"STATS up={up/60:.0f}m reconns={STATS['reconns']} closes={STATS['closes']} "
            f"rx={STATS['rx_frame']} (app={STATS['rx_app']} ts={STATS['rx_ts']} ns={STATS['rx_ns']} "
            f"other={STATS['other']}) tx_ns={STATS['tx_ns']} tx_ts={STATS['tx_ts']}")
        last_summary = time.time()

log(f"=== OVERNIGHT PASSIVE MONITOR start nodeId=0x{NODE_ID:08X} (no actuator sends) ===")

def try_connect():
    cands = [None]
    try:
        import subprocess
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command",
             "Get-NetIPAddress -AddressFamily IPv4 | "
             "Where-Object { $_.IPAddress -like '10.77.99.*' } | "
             "ForEach-Object { $_.IPAddress }"],
            text=True, timeout=15)
        cands += [x.strip() for x in out.splitlines() if x.strip().startswith("10.77.99.")]
    except Exception:
        pass
    last = None
    for src in cands:
        c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        c.settimeout(10)
        try:
            if src:
                c.bind((src, 0))
            c.connect((HOST, PORT))
            log(f"CONNECT via {src or 'default'}")
            return c
        except Exception as e:
            last = e
            c.close()
    raise OSError(f"all connect candidates failed: {last}")

while True:
    s = None
    try:
        s = try_connect()
        STATS['reconns'] += 1
        log(f"CONNECTED nodeId=0x{NODE_ID:08X} (reconn #{STATS['reconns']})")
        s.sendall(frame({'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}))
        STATS['tx_ns'] += 1
        s.settimeout(1.0)
        idle_log = time.time()
        while True:
            try:
                data = s.recv(8192)
                if not data:
                    STATS['closes'] += 1
                    log("CONN CLOSED by peer/stack")
                    break
                for f in data.split(b'\x00'):
                    if not f.strip():
                        continue
                    STATS['rx_frame'] += 1
                    try:
                        j = json.loads(f)
                    except Exception:
                        log(f"NON-JSON: {f[:300]!r}")
                        continue
                    t = j.get('type')
                    if t == 4:
                        STATS['rx_ts'] += 1
                        m = j.get('msg', {})
                        mt = m.get('type')
                        if mt == 0:
                            s.sendall(frame({'type': 4, 'dest': j['from'], 'from': NODE_ID,
                                             'msg': {'type': 1, 't0': int(time.monotonic()*1_000_000) & 0xFFFFFFFF}}))
                            STATS['tx_ts'] += 1
                            log(f"RX ts0 from={hex(j.get('from',0))} -> replied t1")
                        elif mt == 1:
                            s.sendall(frame({'type': 4, 'dest': j['from'], 'from': NODE_ID,
                                             'msg': {'type': 2, 't0': m.get('t0', 0),
                                                     't1': int(time.monotonic()*1_000_000) & 0xFFFFFFFF,
                                                     't2': int(time.monotonic()*1_000_000) & 0xFFFFFFFF}}))
                            STATS['tx_ts'] += 1
                            log(f"RX ts1 from={hex(j.get('from',0))} -> replied t2")
                        else:
                            log(f"RX type4 sub={mt}: {j}")
                    elif t == 5:
                        STATS['rx_ns'] += 1
                        s.sendall(frame({'nodeId': NODE_ID, 'type': 6, 'dest': j['from'], 'from': NODE_ID}))
                        STATS['tx_ns'] += 1
                        log(f"RX NS from={hex(j.get('from',0))} subs={j.get('subs')} -> replied")
                    elif t == 6:
                        STATS['rx_ns'] += 1
                        log(f"RX NSR from={hex(j.get('from',0))} subs={j.get('subs')} dest={hex(j.get('dest',0))}")
                    elif t in (8, 9):
                        STATS['rx_app'] += 1
                        log(f"*** APP FRAME: {j}")
                    else:
                        STATS['other'] += 1
                        log(f"RX type={t}: {j}")
            except socket.timeout:
                pass
            if time.time() - idle_log >= 600:
                summary()
                idle_log = time.time()
    except Exception as e:
        STATS['closes'] += 1
        log(f"CONN ERROR: {e}")
        traceback.print_exc(file=sys.stdout)
    finally:
        if s:
            try:
                s.close()
            except Exception:
                pass
    summary(force=True)
    NODE_ID = new_node()
    log("reconnect in 20s with fresh nodeId")
    time.sleep(20)
