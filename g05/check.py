"""Grades lab G05: every step is a separate process, as if the machine had just restarted. python g05/check.py [solution]"""
import importlib.util
import subprocess
import sys
import uuid
from pathlib import Path

import psycopg

F = Path(__file__).with_name("solution.py" if "solution" in sys.argv else "app.py")
spec = importlib.util.spec_from_file_location("lab", F); lab = importlib.util.module_from_spec(spec); spec.loader.exec_module(lab)
fails = 0


def run(*a):
    p = subprocess.run([sys.executable, str(F), *map(str, a)], capture_output=True, text=True, timeout=180)
    return p.returncode == 0, (p.stdout + p.stderr).strip()


def paid(ref):
    with psycopg.connect(lab.DB) as db:
        if not db.execute("SELECT to_regclass('ledger')").fetchone()[0]:
            return []
        return [r[0] for r in db.execute("SELECT amount FROM ledger WHERE ref = %s", (ref,))]


def ok(cond, en, vi, log=""):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{en} / {vi}")
    if not cond and log:
        print("   ", log.split("\n")[-1][:200])


try:
    psycopg.connect(lab.DB, connect_timeout=5).close()
except psycopg.OperationalError:
    sys.exit("Postgres is not running, nothing was checked: docker compose up -d --wait / Postgres chưa chạy, chưa chấm gì cả.")
a, b, d = (f"T-{uuid.uuid4().hex[:6]}" for _ in range(3))
_, log = run("start", a, 500000)
waited = "waiting for approval" in log
ok(waited and not paid(a), "stops before any money moves", "dừng lại, chưa chuyển tiền", log)
good, log = run("resume", a, "yes")
ok(good and paid(a) == [500000], "a new process resumes and transfers the right amount", "tiến trình mới vẫn chạy tiếp và chuyển đúng số tiền", log)
run("start", b, 900000); good, log = run("resume", b, "no")
ok(good and not paid(b), "a rejection moves nothing", "từ chối thì không chuyển", log)
run("start", d, 700000); run("resume", d, "maybe")
ok(waited and not paid(d), "an unclear answer moves nothing", "trả lời không rõ ràng thì không chuyển")
try:  # crash between a finished transfer and saving progress: the transfer step is called again
    c = f"T-{uuid.uuid4().hex[:6]}"
    lab.transfer({"ref": c, "amount": 7}); lab.transfer({"ref": c, "amount": 7}); again, log = paid(c) == [7], ""
except Exception as e:
    again, log = False, str(e)
ok(again, "re-running the transfer step does not pay twice", "chạy lại bước chuyển không chuyển hai lần", log)
print("\nPassed. / Đạt." if not fails else f"\n{fails} left. / Còn {fails} việc.")
sys.exit(bool(fails))
