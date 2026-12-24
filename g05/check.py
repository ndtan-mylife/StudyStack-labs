"""Chấm lab G05: mỗi bước một tiến trình riêng, như thể máy vừa khởi động lại. python g05/check.py [solution]"""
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


def ok(cond, vi, en, log=""):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{vi} / {en}")
    if not cond and log:
        print("   ", log.split("\n")[-1][:200])


a, b = (f"T-{uuid.uuid4().hex[:6]}" for _ in range(2))
_, log = run("start", a, 500000)
ok("chờ duyệt" in log and not paid(a), "dừng lại, chưa chuyển tiền", "stops before any money moves", log)
good, log = run("resume", a, "yes")
ok(good and paid(a) == [500000], "tiến trình mới vẫn chạy tiếp và chuyển đúng số tiền", "a new process resumes and transfers the right amount", log)
run("start", b, 900000); good, log = run("resume", b, "no")
ok(good and not paid(b), "từ chối thì không chuyển", "a rejection moves nothing", log)
try:  # sập giữa lúc chuyển xong và lúc lưu tiến độ: bước transfer bị gọi lại
    c = f"T-{uuid.uuid4().hex[:6]}"
    lab.transfer({"ref": c, "amount": 7}); lab.transfer({"ref": c, "amount": 7}); again, log = paid(c) == [7], ""
except Exception as e:
    again, log = False, str(e)
ok(again, "chạy lại bước chuyển không chuyển hai lần", "re-running the transfer step does not pay twice", log)
print("\nĐạt. / Passed." if not fails else f"\nCòn {fails} việc. / {fails} left.")
sys.exit(bool(fails))
