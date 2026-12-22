#!/usr/bin/env python3
"""
vortice_grammar_fuzz.py - Phase 5: command grammar discovery beyond S/M.

Tests candidate command grammars via type 8 BROADCAST and type 9 SINGLE,
captures ALL responses, logs everything.

Grammar classes:
1. multi-character tokens (BOOST, NIGHT, AUTO, FILTER, ...)
2. key=value / key:value
3. comma/semicolon delimited
4. JSON strings inside msg
5. numeric-only payloads
6. single-character commands
7. CR/LF/CRLF variants
8. multi-command sequences
9. case variations
10. commands via SINGLE with device as dest

Usage:
  python vortice_grammar_fuzz.py --node-id 0x12345750 --log captures/grammar
"""

import argparse
import json
import os
import socket
import time
from datetime import datetime

HOST = "10.77.99.1"
PORT = 5555

TIME_DELAY = 3
TIME_SYNC = 4
NODE_SYNC_REQUEST = 5
NODE_SYNC_REPLY = 6
BROADCAST = 8
SINGLE = 9

TYPE_NAMES = {3: "TIME_DELAY", 4: "TIME_SYNC", 5: "NODE_SYNC_REQUEST",
              6: "NODE_SYNC_REPLY", 8: "BROADCAST", 9: "SINGLE"}


class GrammarFuzzer:
    def __init__(self, node_id, log_dir):
        self.node_id = node_id & 0xFFFFFFFF
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.logfile = open(os.path.join(log_dir, "fuzz.log"), "a", buffering=1)
        self.sock = None
        self.device_node_id = None
        self.running = True
        self.responses = []

    def log(self, msg):
        line = f"{datetime.now().strftime('%H:%M:%S.%f')[:-3]} {msg}"
        print(line, flush=True)
        self.logfile.write(line + "\n")

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(0.5)
        self.sock.connect((HOST, PORT))
        self.log(f"connected as node 0x{self.node_id:08X}")

    def send_json(self, obj):
        data = json.dumps(obj, separators=(",", ":")).encode() + b"\x00"
        self.sock.sendall(data)
        self.log(f"SEND: {data!r}")

    def send_cmd(self, payload, use_single=False):
        t = SINGLE if use_single else BROADCAST
        dest = self.device_node_id if use_single else 0
        obj = {"type": t, "dest": dest, "from": self.node_id, "msg": payload}
        self.send_json(obj)

    def drain(self, wait=1.5):
        """Collect all incoming frames for `wait` seconds."""
        end = time.time() + wait
        got = []
        buf = b""
        while time.time() < end:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    self.log("connection closed")
                    break
                buf += chunk
                while b"\x00" in buf:
                    frame, buf = buf.split(b"\x00", 1)
                    try:
                        obj = json.loads(frame.decode("utf-8", "replace"))
                    except Exception:
                        obj = {"raw": frame.decode("utf-8", "replace")}
                    got.append(obj)
                    self.log(f"RECV: {frame!r}")
                    self.handle(obj)
            except socket.timeout:
                continue
            except OSError as e:
                self.log(f"socket error: {e}")
                break
        return got

    def handle(self, obj):
        t = obj.get("type")
        if t == NODE_SYNC_REQUEST:
            self.send_json({"nodeId": self.node_id, "type": NODE_SYNC_REPLY,
                            "dest": obj.get("from", 0), "from": self.node_id})
        elif t == TIME_SYNC:
            msg = obj.get("msg", {})
            if isinstance(msg, dict) and msg.get("type") == 0:
                self.send_json({"type": TIME_SYNC, "dest": obj.get("from", 0),
                                "from": self.node_id,
                                "msg": {"type": 1, "t0": int(time.monotonic() * 1e6) & 0xFFFFFFFF}})

    def test(self, label, payload, use_single=False):
        self.log(f"=== TEST: {label} payload={payload!r} single={use_single} ===")
        self.send_cmd(payload, use_single)
        got = self.drain(1.5)
        interesting = [g for g in got if g.get("type") not in (NODE_SYNC_REQUEST, TIME_SYNC)]
        if interesting:
            self.log(f"  *** RESPONSE: {interesting}")
            self.responses.append((label, payload, use_single, interesting))
        else:
            self.log("  (no response)")

    def run(self):
        self.connect()
        # register: wait for first node sync
        self.log("waiting for registration...")
        self.drain(12)
        self.device_node_id = 1367035235

        # Class 1: multi-character tokens
        tokens = [
            "BOOST", "NIGHT", "AUTO", "AUTONIGHT", "AUTO_NIGHT", "AUTOHR", "AUTO_HR",
            "AUTOCOMFORT", "AUTO_COMFORT", "FILTER", "RESET", "POWER", "ON", "OFF",
            "STANDBY", "TIMED", "TIMEDBOOST", "TIMED_BOOST", "HUMIDITY", "HUM",
            "TEMP", "LIGHT", "LUX", "STATUS", "STATE", "INFO", "VERSION", "VER",
            "FIRMWARE", "UPTIME", "TIME", "SYNC", "MASTER", "SLAVE", "EVEN", "ODD",
            "PARI", "DISPARI", "RECUPERO", "IMMISSIONE", "ESTRAZIONE", "VENTILAZIONE",
            "VELOCITA", "MODALITA", "FUNZIONE", "SOGLIA", "UMIDITA", "FILTRO",
            "SPEED", "MODE", "GET", "SET", "READ", "WRITE", "CONFIG", "DEBUG",
            "TEST", "PING", "HELLO", "REBOOT", "RESTART", "FACTORY", "DEFAULT",
        ]
        for tok in tokens:
            self.test(f"token {tok}", tok + "\r")
            self.test(f"token {tok} noCR", tok)

        # Class 2/3: key=value, key:value, delimited
        kv = [
            "speed=3", "speed:3", "mode=1", "mode:1", "power=1", "power:1",
            "boost=1", "night=1", "auto=1", "hum=75", "humidity=75",
            "filter=reset", "speed=3,mode=1", "speed=3;mode=1",
            "S=3", "M=1", "P=1", "B=1", "N=1", "A=1", "H=75",
            "S:3", "M:1", "P:1", "B:1", "N:1", "A:1", "H:75",
            "3,1", "3;1", "5,0", "1,2,3",
        ]
        for kvv in kv:
            self.test(f"kv {kvv}", kvv + "\r")

        # Class 4: JSON strings inside msg
        json_msgs = [
            '{"cmd":"speed","v":3}',
            '{"cmd":"mode","v":1}',
            '{"speed":3}',
            '{"mode":1}',
            '{"power":1}',
            '{"boost":1}',
            '{"night":1}',
            '{"auto":1}',
            '{"hum":75}',
            '{"filter":"reset"}',
            '{"type":"status"}',
            '{"type":"get"}',
            '{"cmd":"status"}',
            '{"cmd":"info"}',
            '{"cmd":"version"}',
            '{"cmd":"telemetry"}',
            '{"cmd":"sensors"}',
            '{"cmd":"filter"}',
            '{"cmd":"reset"}',
            '{"cmd":"reboot"}',
            '{"S":3,"M":1}',
            '{"s":3,"m":1}',
        ]
        for jm in json_msgs:
            self.test(f"json {jm}", jm)

        # Class 5: numeric-only
        for num in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "75", "100", "255", "1234"]:
            self.test(f"num {num}", num + "\r")

        # Class 6: single-character
        for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789?#!*":
            self.test(f"char {ch}", ch + "\r")

        # Class 7: CR/LF variants for known commands
        for variant in ["S3\r", "S3\n", "S3\r\n", "S3", "S3 ", " S3", "S3\t", "S3\r\r", "S3\n\r"]:
            self.test(f"variant {variant!r}", variant)

        # Class 8: multi-command sequences
        for seq in ["S1\rS2\r", "S1\nS2\n", "S1\r\nS2\r\n", "S1S2", "S1;S2", "S1,S2", "M0\rM1\r", "S3\rM1\r"]:
            self.test(f"seq {seq!r}", seq)

        # Class 9: case variations
        for cv in ["s3\r", "S3\r", "m1\r", "M1\r", "s3\r\n", "S3\r\n"]:
            self.test(f"case {cv!r}", cv)

        # Class 10: SINGLE with device as dest
        for payload in ["S3\r", "M1\r", "BOOST\r", "STATUS\r", '{"cmd":"status"}', "P1\r", "N1\r", "B1\r", "A1\r", "H75\r", "F1\r"]:
            self.test(f"single {payload!r}", payload, use_single=True)

        self.log("=== FUZZ COMPLETE ===")
        self.log(f"Total interesting responses: {len(self.responses)}")
        for r in self.responses:
            self.log(f"  {r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--node-id", type=lambda x: int(x, 0), default=0x12345750)
    ap.add_argument("--log", default="captures/grammar")
    args = ap.parse_args()
    fz = GrammarFuzzer(args.node_id, args.log)
    fz.run()


if __name__ == "__main__":
    main()
