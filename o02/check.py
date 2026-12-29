"""Grades lab O02: runs your app, then reads the traces back from Jaeger. python o02/check.py [solution]"""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

HERE, API, fails = Path(__file__).parent, "http://127.0.0.1:56686/api/v3", 0
SOL = "solution" in sys.argv
service = f"check-{uuid.uuid4().hex[:8]}"  # a name of its own, so old runs do not mix in


def get(path, **query):
    q = "?" + urllib.parse.urlencode({f"query.{k}": v for k, v in query.items()}) if query else ""
    with urllib.request.urlopen(API + path + q, timeout=5) as r:
        return json.load(r)


def spans():
    """Every span our app sent, as Jaeger stored them."""
    day = lambda d: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + d * 86400))
    try:
        found = get("/traces", service_name=service, start_time_min=day(-1), start_time_max=day(1), num_traces=50)
    except urllib.error.HTTPError as e:
        if e.code == 404:  # nothing stored yet
            return []
        raise
    return [s for r in found["result"]["resourceSpans"] for g in r["scopeSpans"] for s in g["spans"]]


def plain(v):
    """{"stringValue": "a"} → "a"; whole numbers arrive as text, lists one level deeper."""
    kind, x = next(iter(v.items()))
    return [plain(i) for i in x.get("values", [])] if kind == "arrayValue" else int(x) if kind == "intValue" else x


def ok(cond, en, vi, seen):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{en} / {vi}\n    {seen}", flush=True)


try:
    get("/services")
except OSError:
    sys.exit("Jaeger is not running, nothing was checked: docker compose up -d --wait / Jaeger chưa chạy, chưa chấm gì cả.")
p = subprocess.run([sys.executable, "-c", f"import {'solution' if SOL else 'app'} as a; a.main({service!r})"], cwd=HERE, capture_output=True, text=True, timeout=60)
if p.returncode:
    sys.exit("The app stopped with an error, nothing was checked. / App báo lỗi, chưa chấm gì cả.\n" + p.stderr[-800:])

found = []
for _ in range(40):  # Jaeger needs a moment to store them
    found = spans()
    if sum(s["name"] == "answer" for s in found) >= 4:
        break
    time.sleep(0.5)
T, tags = {}, lambda s: {x["key"]: plain(x["value"]) for x in s.get("attributes", [])}
for root in (s for s in found if s["name"] == "answer"):
    inside = {s["name"]: tags(s) | {"failed": s.get("status", {}).get("code") == 2} for s in found if s.get("parentSpanId") == root["spanId"]}
    T[tags(root).get("question.id")] = (tags(root), inside)

good = [q for q, (_, k) in T.items() if {"search", "rerank", "generate"} <= k.keys()]
ok(len(T) == 4 and len(good) == 4, "every question is one trace with three steps inside", "mỗi câu hỏi là một trace, bên trong có ba bước", f"{len(good)} of 4 questions show all three steps")
docs = lambda q, n: str(T.get(q, ({}, {}))[1].get(n, {}).get("docs", ""))
use = T.get("q1", ({}, {}))[1].get("generate", {})
ok("leave-2023" in docs("q1", "rerank") and docs("q1", "search").count("leave") == 2 and use.get("gen_ai.usage.input_tokens") == 200 and use.get("gen_ai.usage.output_tokens") == 12,
   "each step says what it gave back, and what it cost", "mỗi bước ghi nó trả ra gì và tốn bao nhiêu", f"q1: search gave {docs('q1', 'search') or 'nothing'}, rerank kept {docs('q1', 'rerank') or 'nothing'}, tokens {use.get('gen_ai.usage.input_tokens')}")
failed = [q for q, (_, k) in T.items() if k.get("generate", {}).get("failed")]
ok(failed == ["q4"], "only the failed model call is marked as failed", "chỉ lần model lỗi bị đánh dấu lỗi", f"marked: {failed or 'none'}")
raw = json.dumps(found)
ok("@example.com" not in raw and len(T) == 4, "no e-mail address in the traces", "không có địa chỉ email nào trong trace", "found an address" if "@example.com" in raw else "clean")
lines = [l.rsplit("=", 1) for l in (HERE / ("findings-solution.txt" if SOL else "findings.txt")).read_text(encoding="utf-8").splitlines() if l[:1] == "q"]
said = {l[0][:2]: l[1].strip().lower() for l in lines}
right = sum(said.get(q) == a for q, a in {"q1": "rerank", "q3": "rerank", "q4": "search"}.items())
ok(right == 3, "you found the faulty step from the traces", "bạn tìm ra bước gây lỗi từ trace", f"{right} of 3 right in findings.txt")
print("\nPassed. / Đạt." if not fails else f"\n{fails} left. / Còn {fails} việc.")
sys.exit(bool(fails))
