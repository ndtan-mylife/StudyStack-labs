"""Chấm lab O03: bật app, cố ý làm hỏng Redis qua Toxiproxy rồi đo. python o03/check.py [solution]"""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MOD, PORT, TOXI, fails = "solution" if "solution" in sys.argv else "app", 58000, "http://127.0.0.1:58474", 0


def toxi(method, path, body=None):
    # Toxiproxy chặn User-Agent của trình duyệt, nên đặt tên riêng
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
        good, src = False, "lỗi"
    return good, time.perf_counter() - t, src


def load(n=40):
    with ThreadPoolExecutor(20) as ex:
        R = list(ex.map(hit, [1 + i % 10 for i in range(n)]))
    ms = sorted(r[1] * 1000 for r in R)
    return sum(not r[0] for r in R), ms[int(n * .95)], {r[2] for r in R}


def ok(cond, vi, en, err, p95):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{vi} / {en}\n    p95 = {p95:.0f} ms, lỗi/errors = {err}", flush=True)


toxi("DELETE", "/proxies/redis")
assert toxi("POST", "/proxies", {"name": "redis", "listen": "0.0.0.0:56379", "upstream": "redis:6379"}) == 201, "Toxiproxy chưa chạy: docker compose up -d --wait"
srv = subprocess.Popen([sys.executable, "-m", "uvicorn", f"{MOD}:app", "--app-dir", str(Path(__file__).parent), "--port", str(PORT), "--log-level", "critical"])
try:
    until = time.time() + 90  # máy chậm có thể mất cả chục giây mới mở xong app
    while not hit(1)[0]:
        if srv.poll() is not None or time.time() > until:
            sys.exit(f"App chưa chạy được, chưa chấm gì cả. Thử: uvicorn {MOD}:app --app-dir o03 --port 8000 / The app did not start, nothing was checked.")
        time.sleep(0.2)
    load(); e, p, s = load()
    ok(e == 0 and "cache" in s, "bình thường: có dùng cache", "healthy: the cache is used", e, p)
    toxi("POST", "/proxies/redis/toxics", {"name": "slow", "type": "latency", "attributes": {"latency": 2000}})
    e, p, _ = load()
    ok(e == 0 and p < 500, "Redis chậm thêm 2 giây: người dùng không phải chờ theo", "Redis 2 s slower: users do not wait for it", e, p)
    toxi("DELETE", "/proxies/redis/toxics/slow"); toxi("POST", "/proxies/redis", {"enabled": False})
    load(); e, p, _ = load()
    ok(e == 0 and p < 300, "Redis chết: vẫn trả đúng số dư", "Redis dead: balances are still right", e, p)
    # Redis treo lâu: đã ngắt mạch thì phần lớn request không phải chờ timeout nữa
    toxi("POST", "/proxies/redis", {"enabled": True}); toxi("POST", "/proxies/redis/toxics", {"name": "hang", "type": "timeout", "attributes": {"timeout": 0}})
    time.sleep(2.2); load(); e, p, _ = load()
    ok(e == 0 and p < 90, "Redis treo: đã ngắt mạch, không chờ timeout mỗi lần", "Redis hangs: circuit open, no timeout wait per request", e, p)
    toxi("DELETE", "/proxies/redis/toxics/hang"); time.sleep(2.5); load(); e, p, s = load()
    ok(e == 0 and "cache" in s, "Redis sống lại: tự dùng cache trở lại", "Redis back: the cache is used again", e, p)
finally:
    srv.terminate()
    toxi("POST", "/proxies/redis", {"enabled": True})
print("\nĐạt. / Passed." if not fails else f"\nCòn {fails} việc. / {fails} left.")
sys.exit(bool(fails))
