"""Grades lab O01: loads your nginx.conf into a real Nginx, streams through it, then kills one copy of the app. python o01/check.py [solution]"""
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

CONF, URL, fails = "solution.conf" if "solution" in sys.argv else "nginx.conf", "http://127.0.0.1:58080", 0


def dc(*a):
    return subprocess.run(["docker", "compose", *a], cwd=Path(__file__).parents[1], capture_output=True, text=True)


def who(**headers):
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(urllib.request.Request(URL + "/who", headers=headers), timeout=10) as r:
            return json.load(r), time.perf_counter() - t
    except Exception:
        return {}, time.perf_counter() - t


def ok(cond, en, vi, seen):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{en} / {vi}\n    {seen}", flush=True)


up = dc("up", "-d", "--wait", "api1", "api2", "nginx")
if up.returncode:
    sys.exit("The services are not running, nothing was checked. / Dịch vụ chưa chạy, chưa chấm gì cả.\n" + up.stderr[-400:])
test = dc("exec", "-T", "nginx", "nginx", "-t", "-c", f"/lab/{CONF}")
if test.returncode:
    sys.exit(f"Nginx refuses {CONF}, nothing was checked. / Nginx không nhận file này, chưa chấm gì cả.\n" + test.stderr)
# restart, not reload: old workers would keep answering with the old file for a moment
dc("exec", "-T", "nginx", "cp", f"/lab/{CONF}", "/etc/nginx/nginx.conf"); dc("restart", "nginx")
until = time.time() + 30
while not who()[0]:
    if time.time() > until:
        sys.exit("Nginx does not pass /who on to the app, nothing else was checked. / Nginx chưa chuyển /who tới app.")
    time.sleep(0.3)
try:
    t, first = time.perf_counter(), None
    with urllib.request.urlopen(URL + "/stream", timeout=20) as r:
        for line in r:
            first = first or time.perf_counter() - t
    whole = time.perf_counter() - t
    ok(whole - first > 1, "the stream arrives piece by piece", "chữ chảy ra từng mảnh", f"first piece {first:.1f} s, last {whole:.1f} s")
    copies = {who()[0].get("copy") for _ in range(20)}
    ok(copies == {"api1", "api2"}, "both copies share the work", "hai bản cùng chia việc", f"answered by: {', '.join(sorted(map(str, copies)))}")
    seen = who(**{"X-Real-IP": "6.6.6.6"})[0].get("client")
    ok(seen not in (None, "6.6.6.6"), "the app sees the real visitor, a made-up address is replaced", "app thấy đúng người gọi, địa chỉ bịa bị thay", f"visitor claimed 6.6.6.6, the app saw {seen}")
    dc("kill", "api1")
    R = [who() for _ in range(20)]
    bad, slow = sum(not r[0] for r in R), max(r[1] for r in R)
    ok(not bad and slow < 3, "one copy dies: visitors do not notice", "một bản chết: người dùng không biết", f"errors = {bad} of 20, slowest = {slow:.1f} s")
finally:
    dc("up", "-d", "--wait", "api1")
print("\nPassed. / Đạt." if not fails else f"\n{fails} left. / Còn {fails} việc.")
sys.exit(bool(fails))
