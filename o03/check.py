"""Grades lab O03: starts the app, breaks Redis on purpose through Toxiproxy and measures. python o03/check.py [solution]"""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import redis

MOD, PORT, TOXI, fails = "solution" if "solution" in sys.argv else "app", 58000, "http://127.0.0.1:58474", 0


def toxi(method, path, body=None):
    # Toxiproxy blocks browser User-Agents, so set our own name
    r = urllib.request.Request(TOXI + path, method=method, data=json.dumps(body).encode() if body is not None else None, headers={"User-Agent": "lab"})
    try:
        return urllib.request.urlopen(r, timeout=5).status
    except urllib.error.HTTPError as e:
        return e.code


def hit(uid):
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/balance/{uid}", timeout=3) as r:
            good, src = json.load(r)["balance"] == uid * 1000, r.headers["x-source"]
    except Exception:
        good, src = False, "error"
    return good, time.perf_counter() - t, src


def load(n=40):
    with ThreadPoolExecutor(20) as ex:
        R = list(ex.map(hit, [1 + i % 10 for i in range(n)]))
    ms = sorted(r[1] * 1000 for r in R)
    return sum(not r[0] for r in R), ms[int(n * .95)], {r[2] for r in R}


def visits():
    """How many connections Redis has received so far. Counting is fair on a slow machine; milliseconds are not."""
    r = redis.Redis(host="127.0.0.1", port=56379, socket_timeout=10)
    try:
        return r.info("stats")["total_connections_received"]
    finally:
        r.close()


def ok(cond, en, vi, err, p95):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{en} / {vi}\n    p95 = {p95:.0f} ms, errors = {err}", flush=True)


def fresh():
    toxi("DELETE", "/proxies/redis")
    return toxi("POST", "/proxies", {"name": "redis", "listen": "0.0.0.0:56379", "upstream": "redis:6379"}) == 201


def healthy():  # a slow machine may open the circuit while it warms up: give it time to close, three tries
    for _ in range(3):
        load(); time.sleep(2.5); r = load()
        if r[0] == 0 and "cache" in r[2]:
            break
    return r


try:
    assert fresh()
except (OSError, AssertionError):
    sys.exit("Toxiproxy is not running, nothing was checked: docker compose up -d --wait / Dịch vụ chưa chạy, chưa chấm gì cả.")
srv = subprocess.Popen([sys.executable, "-m", "uvicorn", f"{MOD}:app", "--app-dir", str(Path(__file__).parent), "--port", str(PORT), "--log-level", "critical"])
try:
    until = time.time() + 90  # a slow machine can take ten seconds or more to open the app
    while not hit(1)[0]:
        if srv.poll() is not None or time.time() > until:
            sys.exit(f"The app did not start, nothing was checked. Try: uvicorn {MOD}:app --app-dir o03 --port 8000 / App chưa chạy được, chưa chấm gì cả.")
        time.sleep(0.2)
    e, p, s = healthy()
    ok(e == 0 and "cache" in s, "healthy: the cache is used", "bình thường: có dùng cache", e, p)
    toxi("POST", "/proxies/redis/toxics", {"name": "slow", "type": "latency", "attributes": {"latency": 2000}})
    e, p, _ = load()
    ok(e == 0 and p < 1000, "Redis 2 s slower: users do not wait for it", "Redis chậm thêm 2 giây: người dùng không phải chờ theo", e, p)
    toxi("DELETE", "/proxies/redis/toxics/slow"); toxi("POST", "/proxies/redis", {"enabled": False})
    load(); e, p, _ = load()
    ok(e == 0 and p < 1000, "Redis dead: balances are still right", "Redis chết: vẫn trả đúng số dư", e, p)
    # Redis hangs for long: with the circuit open most requests no longer go near it. A very short timeout alone does not pass
    toxi("POST", "/proxies/redis", {"enabled": True}); before = visits(); toxi("POST", "/proxies/redis/toxics", {"name": "hang", "type": "timeout", "attributes": {"timeout": 0}})
    time.sleep(2.2); e1, _, _ = load(); e, p, _ = load(); e += e1
    toxi("DELETE", "/proxies/redis/toxics/hang"); tried = visits() - before - 1
    ok(e == 0 and tried <= 50, f"Redis hangs: circuit open, 80 requests tried Redis {tried} times (at most 50)", f"Redis treo: đã ngắt mạch, 80 lượt chỉ thử Redis {tried} lần (tối đa 50)", e, p)
    time.sleep(2.5); e, p, s = healthy()
    ok(e == 0 and "cache" in s, "Redis back: the cache is used again", "Redis sống lại: tự dùng cache trở lại", e, p)
finally:
    srv.terminate()
    fresh()  # leave nothing broken behind for k6
print("\nPassed. / Đạt." if not fails else f"\n{fails} left. / Còn {fails} việc.")
sys.exit(bool(fails))
