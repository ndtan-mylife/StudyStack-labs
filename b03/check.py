"""Grades lab B03 on a real Postgres. python b03/check.py [solution]"""
import importlib
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import psycopg

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
MOD, fails = "solution" if "solution" in sys.argv else "app", 0
DB = os.environ.get("LAB_DB", "postgresql://postgres:dev@127.0.0.1:55499/lab") + "?options=-csearch_path%3Db03"


def connect(**k):
    return psycopg.connect(DB, autocommit=True, connect_timeout=5, **k)


class Dying(psycopg.Cursor):
    """The power goes out right after the n-th statement."""
    left = 0

    def execute(self, *a, **k):
        r = super().execute(*a, **k)
        Dying.left -= 1
        if Dying.left == 0:
            os._exit(9)
        return r


if len(sys.argv) > 2 and sys.argv[1] == "die":
    Dying.left = int(sys.argv[2])
    importlib.import_module(MOD).transfer(connect(cursor_factory=Dying), 1, f"k{sys.argv[2]}", 1, 2, 10)
    sys.exit(0)

transfer = importlib.import_module(MOD).transfer


def fresh(*balances):
    with connect() as c:
        c.execute((HERE / "schema.sql").read_text())
        for i, b in enumerate(balances, 1):
            c.execute("INSERT INTO accounts VALUES (%s, %s, %s)", (i, i, b))


def go(args):
    """One person, one connection. An error that escapes is an answer too: people would see it."""
    try:
        with connect() as c:
            return transfer(c, *args)
    except Exception as e:
        return type(e).__name__


def crowd(jobs):
    with ThreadPoolExecutor(20) as pool:
        return Counter(pool.map(go, jobs))


def state():
    with connect() as c:
        return ([b for b, in c.execute("SELECT balance FROM accounts ORDER BY id")], [tuple(r) for r in c.execute("SELECT account, amount FROM ledger ORDER BY account, amount")])


def ok(cond, en, vi, seen):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{en} / {vi}\n    {seen}", flush=True)


try:
    fresh(100, 20)
except psycopg.OperationalError:
    sys.exit("Postgres is not running, nothing was checked: docker compose up -d --wait postgres / Postgres chưa chạy, chưa chấm gì cả.")

r = go((1, "a", 1, 2, 30)); s = state()
ok(r == "done" and s == ([70, 50], [(1, -30), (2, 30)]), "one transfer moves the money and leaves two ledger lines", "một lần chuyển: tiền đi đúng, sổ cái có hai dòng", f"answer {r}, balances {s[0]}, ledger {s[1]}")

fresh(100, 0); r = crowd([(1, "same", 1, 2, 30)] * 20); s = state()
ok(r == {"done": 20} and s[0] == [70, 30], "the same key 20 times at once moves money once, and everyone hears “done”", "cùng một khoá gửi 20 lần một lúc: chuyển đúng một lần, ai cũng nghe “done”", f"answers {dict(r)}, balances {s[0]}")

fresh(50, 0); r = crowd([(1, f"k{i}", 1, 2, 10) for i in range(20)]); s = state()
ok(r == {"done": 5, "not enough": 15} and s[0] == [0, 50], "20 different transfers, money for 5: exactly 5 go through", "20 lần chuyển khác nhau, tiền đủ cho 5: đúng 5 lần xong", f"answers {dict(r)}, balances {s[0]}")

fresh(1000, 1000, 1000)
jobs = [(a, f"{i}-{b}", a, b, 1 + i % 7) for i in range(50) for a, b in ((1, 2), (2, 1), (2, 3), (3, 1))]
r = crowd(jobs); s = state()
ok(r == {"done": 200} and sum(s[0]) == 3000 and sum(x for _, x in s[1]) == 0 and len(s[1]) == 400, "200 transfers in every direction: nobody waits forever, no error, the total is the same", "200 lần chuyển đủ mọi chiều: không ai chờ nhau mãi, không lỗi, tổng tiền y nguyên", f"answers {dict(r)}, total {sum(s[0])} of 3000")

bad, died = [], 0
for n in range(1, 16):
    fresh(100, 20)
    died += subprocess.run([sys.executable, __file__, "die", str(n), MOD]).returncode == 9
    again = go((1, f"k{n}", 1, 2, 10)); s = state()  # the person presses again after the restart
    if again != "done" or s != ([90, 30], [(1, -10), (2, 10)]):
        bad.append(f"after statement {n}: {again} {s[0]}")
ok(died and not bad, "the power goes out after any statement, the person presses again: moved exactly once", "mất điện sau bất kỳ câu lệnh nào, người dùng bấm lại: chuyển đúng một lần", f"killed {died} times; wrong: {bad[:2] or 'never'}")

fresh(100, 20)
tries = {"someone else's account": (2, "x1", 1, 2, 5), "a receiver that does not exist": (1, "x2", 1, 9, 5), "a negative amount": (1, "x3", 1, 2, -5)}
seen = {k: go(v) for k, v in tries.items()}
go((1, "x4", 1, 2, 5)); seen["an old key for another amount"] = go((1, "x4", 1, 2, 50)); s = state()
ok(set(seen.values()) == {"refused"} and s[0] == [95, 25], "what must be refused is refused, and no money disappears", "điều phải từ chối thì bị từ chối, không đồng nào biến mất", f"{seen}, balances {s[0]}")

print("\nPassed. / Đạt." if not fails else f"\n{fails} left. / Còn {fails} việc.")
sys.exit(bool(fails))
