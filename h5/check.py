"""Grades lab H5 on a real, small Kubernetes: kills a copy, ships a broken version, asks for too much memory. python h5/check.py [solution]"""
import json
import subprocess
import sys
import time
from pathlib import Path

HERE, fails = Path(__file__).parent, 0
YAML = (HERE / ("solution.yaml" if "solution" in sys.argv else "app.yaml")).read_text(encoding="utf-8")


def dc(*a, stdin=None):
    return subprocess.run(["docker", "compose", *a], cwd=HERE.parent, capture_output=True, text=True, input=stdin)


def k(*a, stdin=None):
    return dc("exec", "-T", "k3s", "kubectl", *a, stdin=stdin)


def ok(cond, en, vi, seen):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{en} / {vi}\n    {seen}", flush=True)


def ship(version):
    p = k("apply", "-f", "-", stdin=YAML.replace("__VERSION__", version))
    if p.returncode:
        sys.exit("Kubernetes refuses your file, nothing was checked. / Kubernetes không nhận file này, chưa chấm gì cả.\n" + p.stderr[-800:])


def pods():
    return [p for p in json.loads(k("get", "pods", "-l", "app=web", "-o", "json").stdout)["items"] if not p["metadata"].get("deletionTimestamp")]


def visit(seconds):
    """Someone inside the cluster asks every 0.2 s. Returns (good answers, all answers)."""
    n = seconds * 5
    out = k("exec", "visitor", "--", "sh", "-c", f'for i in $(seq {n}); do wget -q -T 1 -O- http://web 2>/dev/null | grep -q v1 && echo ok || echo bad; sleep 0.2; done').stdout.split()
    return out.count("ok"), len(out)


def settle(seconds=90):
    """Wait until two rounds in a row are clean."""
    end, clean = time.time() + seconds, 0
    while time.time() < end and clean < 2:
        good, n = visit(1); clean = clean + 1 if n and good == n else 0
    return clean == 2


print("Starting a small Kubernetes. The first time takes a minute or two. / Đang bật một Kubernetes nhỏ, lần đầu mất một hai phút.", flush=True)
dc("--profile", "k8s", "rm", "-sf", "-v", "k3s")  # a leftover from a run that was cut short
up = dc("--profile", "k8s", "up", "-d", "--wait", "k3s")
if up.returncode:
    sys.exit("Kubernetes did not start, nothing was checked. / Kubernetes chưa chạy, chưa chấm gì cả.\n" + up.stderr[-600:])
try:
    k("delete", "deploy,svc", "web", "--ignore-not-found", "--wait"); k("delete", "configmap", "web-code", "--ignore-not-found")
    k("create", "configmap", "web-code", "--from-file=/lab/web.py")
    k("wait", "--for=create", "serviceaccount/default", "--timeout=60s")  # "ready" comes a moment before pods are allowed
    k("run", "visitor", "--image=python:3.12-alpine", "--restart=Never", "--", "sleep", "86400")
    here = k("wait", "--for=condition=Ready", "pod/visitor", "--timeout=180s")
    if here.returncode:
        sys.exit("The test visitor did not start, nothing was checked. / Khách thử chưa chạy, chưa chấm gì cả.\n" + here.stderr[-600:])
    ship("v1")
    if not settle():
        sys.exit("The app never answered, nothing was checked. / App không trả lời, chưa chấm gì cả.\n" + k("get", "pods").stdout)

    names = [p["metadata"]["name"] for p in pods()]
    k("delete", "pod", names[0], "--grace-period=0", "--force"); good, n = visit(6)
    ok(len(names) >= 2 and good >= n - 2, "one copy dies: visitors keep getting answers", "một bản chết: người dùng vẫn được trả lời", f"{good} of {n} visits answered, {len(names)} copies")  # a visit already on the dying copy may be lost

    settle(); ship("v2"); good, n = visit(12)
    ok(good >= n - 2, "a broken new version never reaches visitors", "bản mới bị lỗi không tới được người dùng", f"{good} of {n} visits answered while v2 was going out")
    back = k("rollout", "undo", "deploy/web").returncode == 0 and settle()
    ok(back, "one command goes back to the old version", "một lệnh là về lại bản cũ", "kubectl rollout undo")

    box = pods()[0]["spec"]["containers"][0].get("resources", {}); need = box.get("requests", {})
    ok({"cpu", "memory"} <= need.keys() and "memory" in box.get("limits", {}), "the file says how much it needs", "file nói rõ cần bao nhiêu tài nguyên", json.dumps(box) if box else "nothing written: the scheduler has to guess")

    big = json.loads(k("create", "deploy", "greedy", "--image=python:3.12-alpine", "--dry-run=client", "-o", "json").stdout)
    big["spec"]["template"]["spec"]["containers"][0]["resources"] = {"requests": {"memory": "4000Gi"}}
    k("apply", "-f", "-", stdin=json.dumps(big)); why = ""
    for _ in range(20):
        why = k("get", "pods", "-l", "app=greedy", "-o", "jsonpath={.items[0].status.conditions[0].message}").stdout
        if "Insufficient" in why:
            break
        time.sleep(1)
    print(f"i To see for yourself: a job that asks for 4000 GB just waits. Kubernetes says: {why[:90]}\n  / Tự xem: việc đòi 4000 GB thì cứ đứng chờ, không báo lỗi cho ai.")
finally:
    dc("--profile", "k8s", "rm", "-sf", "-v", "k3s")  # it uses memory even when idle
print("\nPassed. / Đạt." if not fails else f"\n{fails} left. / Còn {fails} việc.")
sys.exit(bool(fails))
